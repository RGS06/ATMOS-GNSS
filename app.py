"""Offline dashboard. Reads data only, never executes model binaries."""
from pathlib import Path
import json,gzip
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
import numpy as np
P=Path(__file__).resolve().parent
D=P/'results'
st.set_page_config(page_title='ATMOS • GNSS',layout='wide')
m=json.loads((D/'metrics.json').read_text())
@st.cache_data
def read(path,stamp):
    return pd.read_csv(path)
def data(name):
    path=D/name
    return read(path,path.stat().st_mtime_ns)
r=data('replay.csv.gz')
st.caption('ATMOS–GNSS   /   INDIA     •     RESEARCH REPLAY     /     2026 UTC')
st.title('Water vapour over India')
st.write('Four GNSS reference stations · Six weather-based estimates at Survey of India locations')
st.caption('Retrospective analysis of archived data. No live warnings. PWV is the liquid depth of water in the atmospheric column.')
a,b,c,d=st.columns(4)
a.metric('Regional PWV RMSE',f"{m['regional']['rmse']:.2f} mm")
b.metric('1 h forecast RMSE',f"{m['forecast']['1']['ai']['rmse']:.2f} mm")
c.metric('Rain average precision',f"{m['rain']['regional']['ap']:.3f}")
d.metric('Unseen site RMSE',f"{m['unseen']['rmse']:.2f} mm")
def chart(df,x,series,unit):
    fig=go.Figure()
    for (col,label),color in zip(series,['#00796f','#df7126','#52689a']):
        fig.add_scatter(x=df[x],y=df[col],name=label,line=dict(color=color,width=2),connectgaps=False)
    fig.update_layout(yaxis_title=unit,hovermode='x unified',height=350,margin=dict(t=15,b=5,l=5,r=5),legend=dict(orientation='h',y=-.2))
    st.plotly_chart(fig,use_container_width=True)
def download(file,label):
    payload=(D/file).read_bytes()
    if file.endswith('.csv.gz'):
        st.download_button(label,gzip.decompress(payload),file[:-3],mime='text/csv')
    else:
        st.download_button(label,payload,file,mime='text/csv' if file.endswith('.csv') else 'application/json')
one,two,three,four=st.tabs(['Forecast replay','GNSS retrieval','Regional estimates','Seasonal record'])
names={'IISC':'Bengaluru','HYDE':'Hyderabad','LCK4':'Lucknow','SHLG':'Shillong'}
with one:
    left,right=st.columns([2,1])
    code=left.selectbox('Reference station',list(names),format_func=lambda x:names[x]+' · '+x)
    h=right.radio('Lead time (hours)',['1','3','6'],horizontal=True)
    v=r[r.site_code==code].copy()
    v.issue=pd.to_datetime(v.issue)
    v=v.set_index('issue').asfreq('h').reset_index()
    times=v.loc[v['forecast_'+h].notna() & v.rain_mm.notna(),'issue']
    i=st.slider('Choose an eligible issue time',0,len(times)-1,len(times)//2)
    time=times.iloc[i]
    row=v[v.issue==time].iloc[0]
    st.subheader(time.strftime('%d %b %Y  ·  %H:%M UTC'))
    a,b,c,d=st.columns(4)
    a.metric('Current PWV',f'{row.pwv_india_mm:.2f} mm')
    b.metric('Forecast +'+h+' h',f"{row['forecast_'+h]:.2f} mm")
    c.metric('Retrieved +'+h+' h',f"{row['actual_'+h]:.2f} mm")
    d.metric('6 h rain score',f'{row.rain_regional:.1%}')
    st.caption(f'Archive rainfall over the following six hours was {row.rain_mm:.1f} mm. Model event threshold ≥2 mm. Scores are uncalibrated.')
    st.write('Forecast and subsequent retrieval by issue time · centred seven-day window')
    chart(v[(v.issue-time).abs()<=pd.Timedelta('84h')],'issue',[('actual_'+h,'Future retrieval'),('forecast_'+h,'AI forecast'),('pwv_india_mm','Persistence')],'PWV (mm)')
    st.table(pd.DataFrame([{'Lead':k+' h','Trials':z['ai']['n'],'AI RMSE (mm)':round(z['ai']['rmse'],3),'Persistence (mm)':round(z['persistence']['rmse'],3),'Skill (%)':round(100*(1-z['ai']['rmse']/z['persistence']['rmse']),1)} for k,z in m['forecast'].items()]))
    st.write('Rain discrimination · identical test windows')
    st.table(pd.DataFrame({k:m['rain'][k] for k in ['weather','regional']}).T.round(4))
    st.caption('2024 calibration → 2025 model training → partial 2026 evaluation. Each issue follows a completed hour. Archive delivery latency is unknown.')
    download('replay.csv.gz','Download full replay')
with two:
    st.subheader('From total delay to column water')
    st.write('NGL provides processed GNSS delays. Pressure determines the hydrostatic component. The regional temperature fit converts residual wet delay into PWV.')
    slope,intercept=m['calibration_slope_intercept']
    st.code(f'Tm = {intercept:.5f} + {slope:.7f} × Ts     (kelvin)')
    st.write(f"Agreement against NGL PWV across {len(r):,} station-hours. Regional RMSE {m['regional']['rmse']:.3f} mm versus Bevis {m['bevis']['rmse']:.3f} mm. Both share ZTD.")
    a,b,c=st.columns(3)
    z=a.number_input('Total delay (mm)',min_value=0.,max_value=3500.,value=2320.)
    p=b.number_input('Pressure (hPa)',min_value=500.,max_value=1100.,value=910.)
    temp=c.number_input('Temperature (°C)',min_value=-50.,max_value=65.,value=25.)
    st.caption('Calculator uses IISC latitude 13.0212° and height 843.7 m.')
    wet=z-2.2768*p/(1-.00266*np.cos(np.deg2rad(26.0424))-.00028*.8437)
    tm=intercept+slope*(temp+273.15)
    if wet<0: st.warning('Negative wet delay. Check pressure and total delay.')
    else: st.metric('Illustrative PWV',f'{wet*1e5/(461.495*(22.1+373900/tm)):.2f} mm')
    download('metrics.json','Download validation metrics')
with three:
    st.subheader('Six SoI locations · estimates only')
    st.info('Weather, coordinates and calendar drive these estimates. No SoI receiver observations were available. Accuracy at these six sites is unknown.')
    e=data('estimated.csv.gz').copy()
    e['month']=e.timestamp_utc.str[:7]
    q=e.pivot_table(index='month',columns='site_code',values='estimated_pwv_mm')
    coords=pd.read_csv(P/'sites.csv').set_index('site_code')
    month=st.selectbox('Map month (UTC)',list(q.index),index=list(q.index).index('2025-07'))
    fig=go.Figure()
    pts=coords.loc[q.columns]
    fig.add_scatter(x=pts.lon,y=pts.lat,text=pts.index,mode='markers+text',textposition='top center',marker=dict(size=22,color=q.loc[month].values,colorscale='Teal',colorbar=dict(title='mm')),customdata=q.loc[month].values,hovertemplate='%{text} · %{customdata:.1f} mm<extra></extra>')
    fig.update_layout(xaxis_title='Longitude (°E)',yaxis_title='Latitude (°N)',height=355,margin=dict(t=12,b=10),yaxis=dict(range=[12,22]))
    st.plotly_chart(fig,use_container_width=True)
    chosen=st.multiselect('Compare monthly means',list(q.columns),default=['BANG','UDPI'],max_selections=3)
    if chosen: chart(q.reset_index(),'month',[(x,x) for x in chosen],'Estimated PWV (mm)')
    st.write('Unseen reference stations · calibration and spatial model both exclude the test station')
    st.table(pd.DataFrame(m['loso']).T.round(3))
    st.caption('Errors and bias in mm. Positive bias indicates overestimation. Final month is partial.')
    download('sites.geojson','Download six estimated points')
    download('estimated.csv.gz','Download hourly estimates')
with four:
    st.subheader('Monthly GNSS-derived PWV')
    q=data('monthly.csv').copy()
    q.loc[q.coverage<.9,'mean']=np.nan
    st.write('January to July 2025 mean PWV rose from 14.2 to 71.0 mm at Lucknow and from 19.6 to 43.9 mm at Bengaluru. All four monthly means exceed 90% coverage.')
    w=q.pivot(index='month',columns='site_code',values='mean').reset_index()
    chart(w,'month',[(code,names[code])],'Mean PWV (mm)')
    st.caption('Uses the station selected in Forecast replay. Months below 90% coverage are hidden. Short records cannot establish climate trends.')
    st.dataframe(q[q.site_code==code],hide_index=True)
    download('monthly.csv','Download monthly record with coverage')
st.caption('NGL IGS20 · Open-Meteo Historical Weather API · Survey of India site coordinates · See README.md for sources and limitations.')

