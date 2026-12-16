import os
import json
from pathlib import Path
from uuid import UUID, uuid4
from datetime import datetime, timezone
from typing import Literal
import pandas as pd
import joblib
from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, Field
from sqlalchemy import select
from app.api.v1.endpoints.auth import DatabaseSession
from app.core.dependencies import CurrentUser
from app.api.v1.endpoints.datasets import authorized_dataset
from app.repositories.dataset_repository import DatasetRepository
from app.services.dataset_storage import resolve_storage_path
from app.services.dataset_reader import read_dataset
from app.services.dataset_permissions import require_dataset_access
from app.models.machine_learning import Experiment, MLModel, ModelVersion
from app.models.prediction import Prediction
from app.models.forecast import Forecast, ForecastPoint
from app.analytics.engine import clean, analyze, train, forecast

router=APIRouter(prefix='/intelligence',tags=['Intelligence'])
ROOT=Path(__file__).resolve().parents[4]/'storage'/'models'

def load(id,user,db,write=False):
    ds=authorized_dataset(id,user,db,write=write); v=DatasetRepository(db).latest_version(ds.id)
    if not v: raise HTTPException(404,'No dataset version')
    return ds,v,read_dataset(resolve_storage_path(v.storage_path))

class CleanRequest(BaseModel):
    strategy:Literal['median','mode','drop']='median'
    duplicates:bool=True

@router.get('/{id}/analysis')
def analysis(id:UUID,user:CurrentUser,db:DatabaseSession):
    return analyze(load(id,user,db)[2])

@router.post('/{id}/clean')
def cleaning(id:UUID,data:CleanRequest,user:CurrentUser,db:DatabaseSession):
    frame=clean(load(id,user,db,True)[2],data.strategy,data.duplicates)
    # Download only; source remains immutable. Escape spreadsheet formulas.
    for c in frame.select_dtypes(exclude='number'):
        frame[c]=frame[c].map(lambda v: "'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v)
    return Response(frame.to_csv(index=False),media_type='text/csv',headers={'Content-Disposition':'attachment; filename=cleaned.csv'})

class Training(BaseModel):
    target:str
    features:list[str]=Field(min_length=1,max_length=50)
    task:Literal['CLASSIFICATION','REGRESSION']
    algorithm:Literal['linear','forest','xgboost']='forest'

@router.post('/{id}/train')
def training(id:UUID,data:Training,user:CurrentUser,db:DatabaseSession):
    ds,v,frame=load(id,user,db,True)
    if data.target in data.features or len(set(data.features))!=len(data.features) or not set([data.target,*data.features])<=set(frame.columns): raise HTTPException(422,'Invalid target or features')
    try: model,schema,metrics=train(frame,data.target,data.features,data.task,data.algorithm)
    except ValueError as exc: raise HTTPException(422,str(exc)) from exc
    key=uuid4().hex; ROOT.mkdir(parents=True,exist_ok=True); path=ROOT/(key+'.joblib')
    run_id=None
    if os.getenv('MLFLOW_TRACKING_URI'):
        import mlflow
        mlflow.set_tracking_uri(os.environ['MLFLOW_TRACKING_URI'])
        with mlflow.start_run() as run:
            mlflow.log_params({'algorithm':data.algorithm,'task':data.task}); mlflow.log_metrics(metrics); run_id=run.info.run_id
    joblib.dump(model,path)
    try:
        e=Experiment(dataset_version_id=v.id,created_by=user.id,name=key,algorithm=data.algorithm,task_type=data.task,target_column=data.target,status='COMPLETED',parameters=data.model_dump(),metrics=metrics,completed_at=datetime.now(timezone.utc)); db.add(e); db.flush()
        m=MLModel(workspace_id=ds.workspace_id,name=f'{data.algorithm}-{key[:8]}',task_type=data.task); db.add(m); db.flush()
        mv=ModelVersion(model_id=m.id,experiment_id=e.id,version_number=1,artifact_path=path.name,status='REGISTERED',metrics=metrics,input_schema=schema,mlflow_run_id=run_id); db.add(mv); db.commit()
    except Exception:
        db.rollback(); path.unlink(missing_ok=True); raise
    return {'id':str(mv.id),'metrics':metrics,'schema':schema}

@router.get('/registry/{workspace_id}')
def registry(workspace_id:UUID,user:CurrentUser,db:DatabaseSession):
    require_dataset_access(db,user,workspace_id)
    rows=db.execute(select(ModelVersion,MLModel).join(MLModel,ModelVersion.model_id==MLModel.id).where(MLModel.workspace_id==workspace_id,ModelVersion.status!='ARCHIVED')).all()
    return [{'id':str(v.id),'name':m.name,'metrics':v.metrics,'schema':v.input_schema,'task':m.task_type} for v,m in rows]

@router.post('/predict/{version_id}')
def predict(version_id:UUID,data:dict,user:CurrentUser,db:DatabaseSession):
    v=db.get(ModelVersion,version_id)
    if not v or v.status=='ARCHIVED': raise HTTPException(404,'Model not found')
    m=db.get(MLModel,v.model_id); require_dataset_access(db,user,m.workspace_id,write=True)
    schema=v.input_schema
    if set(data)!=set(schema['features']): raise HTTPException(422,'Provide exactly the model features')
    try:
        row={c:float(data[c]) if c in schema['numeric'] else str(data[c]) for c in schema['features']}
        path=(ROOT/v.artifact_path).resolve()
        if not path.is_relative_to(ROOT.resolve()): raise ValueError('Invalid model path')
        model=joblib.load(path); result=model.predict(pd.DataFrame([row]))[0]; labels=schema['labels']; output={'prediction':labels[int(result)] if labels else float(result)}
    except (ValueError,TypeError) as exc: raise HTTPException(422,'Invalid prediction input') from exc
    db.add(Prediction(model_version_id=v.id,requested_by=user.id,input_data=row,output_data=output,status='COMPLETED')); db.commit(); return output

class ForecastRequest(BaseModel):
    date:str
    target:str
    horizon:int=Field(default=14,ge=1,le=90)

@router.post('/{id}/forecast')
def forecasting(id:UUID,data:ForecastRequest,user:CurrentUser,db:DatabaseSession):
    ds,v,frame=load(id,user,db,True)
    if not {data.date,data.target}<=set(frame.columns): raise HTTPException(422,'Unknown column')
    try: result=forecast(frame,data.date,data.target,data.horizon)
    except ValueError as exc: raise HTTPException(422,str(exc)) from exc
    f=Forecast(dataset_version_id=v.id,created_by=user.id,name='Daily trend',algorithm='linear_trend',date_column=data.date,target_column=data.target,horizon=data.horizon,frequency='D',status='COMPLETED',metrics={'mae':result['mae']}); db.add(f); db.flush()
    for p in result['points']: db.add(ForecastPoint(forecast_id=f.id,forecast_date=datetime.fromisoformat(p['date']),predicted_value=p['value']))
    db.commit(); return result

class Question(BaseModel):
    question:str=Field(min_length=1,max_length=1000)
    share_summary:bool=False

@router.post('/{id}/ask')
def ask(id: UUID, data: Question, user: CurrentUser, db: DatabaseSession):
    from app.services.llm_service import generate_answer

    summary = analyze(load(id, user, db)[2])
    summary.pop('categories', None)

    return generate_answer(
        question=data.question,
        summary=summary,
        share_summary=data.share_summary,
    )
