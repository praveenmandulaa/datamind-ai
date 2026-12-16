import json
import numpy as np
import pandas as pd


def clean(frame, strategy='median', duplicates=True):
    frame = frame.copy().replace([np.inf, -np.inf], np.nan)
    if duplicates:
        frame = frame.drop_duplicates()
    if strategy == 'drop':
        return frame.dropna()
    for col in frame:
        s = frame[col]
        if s.isna().any():
            mode = s.mode()
            value = s.median() if strategy == 'median' and pd.api.types.is_numeric_dtype(s) else (mode.iloc[0] if len(mode) else None)
            if value is not None and pd.notna(value):
                frame[col] = s.fillna(value)
    return frame


def analyze(frame):
    numeric = frame.select_dtypes(include='number').replace([np.inf,-np.inf],np.nan)
    return {'rows':len(frame),'columns':len(frame.columns),'missing':int(frame.isna().sum().sum()),'duplicates':int(frame.duplicated().sum()),'missing_by_column':{str(c):int(frame[c].isna().sum()) for c in frame.columns},'statistics':json.loads(numeric.describe().to_json()) if len(numeric.columns) else {},'correlation':json.loads(numeric.corr().to_json()),'categories':{c:frame[c].astype(str).value_counts().head(10).to_dict() for c in frame.select_dtypes(exclude='number').columns}}


def train(frame, target, features, task, algorithm):
    from sklearn.compose import ColumnTransformer
    from sklearn.pipeline import Pipeline
    from sklearn.impute import SimpleImputer
    from sklearn.preprocessing import OneHotEncoder
    from sklearn.model_selection import train_test_split
    from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
    from sklearn.linear_model import LogisticRegression, Ridge
    from sklearn.metrics import accuracy_score, f1_score, mean_absolute_error, r2_score
    frame = frame.dropna(subset=[target]); x = frame[features].copy(); y = frame[target]
    if len(frame)<20: raise ValueError('At least 20 labeled rows required')
    classification = task == 'CLASSIFICATION'
    if classification:
        y = y.astype(str); labels = sorted(y.unique()); y = y.map({v:i for i,v in enumerate(labels)})
        if len(labels)<2 or len(labels)>50 or y.value_counts().min()<2: raise ValueError('Need 2–50 classes with at least two samples each')
    else:
        labels=[]; y=pd.to_numeric(y,errors='raise')
    nums=list(x.select_dtypes(include='number').columns); cats=[c for c in features if c not in nums]
    for c in cats: x[c]=x[c].map(lambda v: str(v) if pd.notna(v) else np.nan)
    if any(x[c].nunique()>500 for c in cats): raise ValueError('Remove high-cardinality identifiers')
    pre=ColumnTransformer([('num',SimpleImputer(strategy='median'),nums),('cat',Pipeline([('fill',SimpleImputer(strategy='most_frequent')),('encode',OneHotEncoder(handle_unknown='ignore'))]),cats)])
    if algorithm=='xgboost':
        from xgboost import XGBClassifier, XGBRegressor
        estimator=(XGBClassifier if classification else XGBRegressor)(n_estimators=80,max_depth=4,n_jobs=1,random_state=42)
    elif algorithm=='linear': estimator=LogisticRegression(max_iter=500) if classification else Ridge()
    else: estimator=(RandomForestClassifier if classification else RandomForestRegressor)(n_estimators=80,max_depth=12,n_jobs=1,random_state=42)
    a,b,c,d=train_test_split(x,y,test_size=max(.25,len(labels)/len(y)) if classification else .25,random_state=42,stratify=y if classification else None)
    model=Pipeline([('pre',pre),('model',estimator)]); model.fit(a,c); p=model.predict(b)
    metrics={'accuracy':float(accuracy_score(d,p)),'f1':float(f1_score(d,p,average='weighted'))} if classification else {'mae':float(mean_absolute_error(d,p)),'r2':float(r2_score(d,p))}
    return model, {'features':features,'numeric':nums,'labels':labels},metrics


def forecast(frame,date,target,horizon):
    from sklearn.linear_model import LinearRegression
    if date == target or pd.api.types.is_numeric_dtype(frame[date]):
        raise ValueError('Select a date column and a different numeric target')
    dates = pd.to_datetime(frame[date], errors='coerce', utc=True, format='mixed')
    values = pd.to_numeric(frame[target], errors='coerce').replace([np.inf,-np.inf],np.nan)
    valid = pd.DataFrame({'date': dates, 'value': values}).dropna()
    if valid.empty:
        raise ValueError('No valid date and numeric value pairs')
    series = valid.groupby(valid.date.dt.floor('D')).value.sum().sort_index()
    if len(series)<10: raise ValueError('At least ten distinct valid dates required')
    x=(series.index-series.index[0]).days.to_numpy().reshape(-1,1); y=series.to_numpy(); split=int(len(y)*.8)
    model=LinearRegression().fit(x[:split],y[:split]); mae=float(np.abs(model.predict(x[split:])-y[split:]).mean()); model.fit(x,y)
    future=pd.date_range(series.index[-1]+pd.Timedelta(days=1),periods=horizon,freq='D'); pred=model.predict((future-series.index[0]).days.to_numpy().reshape(-1,1))
    return {'mae':mae,'history':[{'date':d.isoformat(),'value':float(v)} for d,v in series.items()], 'points':[{'date':d.isoformat(),'value':float(v)} for d,v in zip(future,pred)]}
