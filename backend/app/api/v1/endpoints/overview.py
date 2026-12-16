from fastapi import APIRouter
from sqlalchemy import select, func, or_
from app.api.v1.endpoints.auth import DatabaseSession
from app.core.dependencies import CurrentUser
from app.models import Workspace, WorkspaceMember
from app.models.dataset import Dataset, DatasetVersion
from app.models.machine_learning import MLModel, ModelVersion, Experiment
from app.models.prediction import Prediction

router = APIRouter(prefix='/overview', tags=['Overview'])

@router.get('')
def overview(user: CurrentUser, db: DatabaseSession):
    ids = select(Workspace.id).where(or_(Workspace.owner_id == user.id, Workspace.id.in_(select(WorkspaceMember.workspace_id).where(WorkspaceMember.user_id == user.id))))
    datasets = select(Dataset.id).where(Dataset.workspace_id.in_(ids), Dataset.status != 'ARCHIVED')
    models = select(MLModel.id).where(MLModel.workspace_id.in_(ids))
    versions = select(ModelVersion.id).where(ModelVersion.model_id.in_(models))
    dataset_versions = select(DatasetVersion.id).where(DatasetVersion.dataset_id.in_(datasets))
    def count(stmt):
        return db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    return {'datasets':count(datasets),'models':count(models),'predictions':count(select(Prediction.id).where(Prediction.model_version_id.in_(versions))), 'experiments':count(select(Experiment.id).where(Experiment.dataset_version_id.in_(dataset_versions))), 'workspaces':[{'name':w.name,'datasets':db.scalar(select(func.count()).select_from(Dataset).where(Dataset.workspace_id==w.id,Dataset.status!='ARCHIVED')) or 0} for w in db.scalars(select(Workspace).where(Workspace.id.in_(ids))).all()]}
