"""Streamlit interface for aggregate clinical education."""
import streamlit as st
import plotly.express as px
from analysis import load_data,prepare,prevalence,cohort
st.set_page_config(page_title='Hypertension population explorer',layout='wide')
st.title('Hypertension population explorer')
st.warning('Educational population analysis only. Not a diagnostic tool or individual risk prediction. Associations do not establish causation.')
@st.cache_data
def get_data():
    raw=load_data(); return raw,prepare(raw)
raw,d=get_data()
st.sidebar.header('Patient population filters')
ages=st.sidebar.slider('Age range (years)',float(d.Age.min()),float(d.Age.max()),(float(d.Age.min()),float(d.Age.max())))
genders=st.sidebar.multiselect('Gender',sorted(d.Gender.unique()),default=sorted(d.Gender.unique()))
f=cohort(d,ages,genders)
if f.empty:
    st.info('No patients match these filters. Broaden the selection.'); st.stop()
a,b=st.tabs(['1. Data overview','2. Explore associations'])
with a:
    cols=st.columns(4)
    for col,label,value in zip(cols,['Patients','Recorded HTN','Prevalence','Mean age'],[len(f),int(f.HTN.sum()),f'{f.HTN.mean():.1%}',f'{f.Age.mean():.1f} years']): col.metric(label,value)
    st.plotly_chart(px.histogram(f,x='Age',color='Hypertension',barmode='overlay',labels={'Age':'Age (years)'}),use_container_width=True)
    st.dataframe(prevalence(f,'Gender'),hide_index=True)
    with st.expander('Data quality and interpretation'):
        st.write('Full source dataset missing counts. Numeric blanks are retained; available observations are used per analysis. Categorical blanks are Unknown. No scaling. No patient identifiers or dates supplied.')
        st.dataframe(raw.isna().sum().rename('Missing').to_frame())
with b:
    names={'Age group':'Age_Group','Gender':'Gender','BMI group':'BMI_Group','Salt intake':'Salt_Intake','Activity':'Physical_Activity','Alcohol':'Alcohol_Consumption','Smoking':'Smoking_Status','Stress':'Stress_Level','Sleep duration':'Sleep_Group','Family history':'Family_History_HTN'}
    label=st.selectbox('Compare hypertension prevalence by',list(names))
    t=prevalence(f,names[label]); t['group']=t[names[label]].astype(str)
    t['plus']=t.upper_pct-t.prevalence_pct; t['minus']=t.prevalence_pct-t.lower_pct
    fig=px.bar(t,x='group',y='prevalence_pct',error_y='plus',error_y_minus='minus',hover_data=['n','cases'],labels={'group':label,'prevalence_pct':'Recorded hypertension (%)'})
    fig.update_yaxes(range=[0,100]); st.plotly_chart(fig,use_container_width=True)
    st.dataframe(t[['group','n','cases','prevalence_pct','lower_pct','upper_pct']].round(2),hide_index=True)
    st.caption('95% Wilson intervals describe sampling uncertainty, not confounding or selection bias. Small groups are unstable. Missing numerical values are excluded only from the relevant comparison.')
    if (t.n<30).any(): st.warning('Some groups contain fewer than 30 patients; interpret cautiously.')
    st.subheader('Clinical measurements (descriptive only)')
    v=st.selectbox('Measurement',['BMI','Waist_Circumference_cm','Creatinine_mg_dL','Fasting_Glucose_mg_dL','Cholesterol_mg_dL','Pulse_Pressure','Estimated_MAP'])
    st.plotly_chart(px.box(f.dropna(subset=[v]),x='Hypertension',y=v,points=False),use_container_width=True)
    st.caption(f'{f[v].notna().sum()} available measurements. BP-derived features are not independent early risk factors.')
