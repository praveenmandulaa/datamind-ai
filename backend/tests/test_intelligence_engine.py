import pandas as pd
from app.analytics.engine import clean, analyze, train, forecast

def test_clean():
    frame=pd.DataFrame({'x':[1,1,None,3]}); result=clean(frame)
    assert len(result)==3 and result.isna().sum().sum()==0
    assert analyze(frame)['duplicates']==1

def test_training():
    frame=pd.DataFrame({'x':range(40),'y':[i*2 for i in range(40)]})
    model,schema,metrics=train(frame,'y',['x'],'REGRESSION','linear')
    assert metrics['r2']>.9 and schema['features']==['x']

def test_forecast():
    frame=pd.DataFrame({'date':pd.date_range('2024-01-01',periods=30),'y':range(30)})
    assert len(forecast(frame,'date','y',7)['points'])==7


def test_forecast_csv_dates():
    frame=pd.DataFrame({'date':pd.date_range('2024-01-01',periods=20).strftime('%Y-%m-%d'),'y':range(20)})
    result=forecast(frame,'date','y',14)
    assert len(result['history'])==20 and len(result['points'])==14

def test_forecast_repeated_dates():
    frame=pd.DataFrame({'date':list(pd.date_range('2024-01-01',periods=20))*2,'y':[1]*40})
    assert forecast(frame,'date','y',2)['history'][0]['value']==2


def test_missing_by_column():
    result = analyze(pd.DataFrame({'a':[1,None], 'b':[None,None]}))
    assert result['missing_by_column'] == {'a':1,'b':2}
    assert sum(result['missing_by_column'].values()) == result['missing']
