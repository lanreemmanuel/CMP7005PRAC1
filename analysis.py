"""Population-level hypertension exploration; no individual prediction."""
from pathlib import Path
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parent
RAW=ROOT/'data/hypertension_dataset_5000.csv'

def load_data(path=RAW):
    return pd.read_csv(path)

def prepare(df):
    d=df.copy().drop_duplicates()
    for c in d.select_dtypes('object'):
        d[c]=d[c].str.strip().replace('',np.nan)
    for c in ['Salt_Intake','Alcohol_Consumption','Stress_Level']:
        d[c]=d[c].fillna('Unknown')
    d['HTN']=d.Hypertension.map({'Yes':1,'No':0})
    if d.HTN.isna().any(): raise ValueError('Unexpected target label')
    d['Age_Group']=pd.cut(d.Age,[18,40,60,np.inf],right=False,labels=['18–39','40–59','60+'])
    d['BMI_Group']=pd.cut(d.BMI,[0,18.5,25,30,np.inf],right=False,labels=['Underweight','Healthy range','Overweight','Obesity'])
    d['Sleep_Group']=pd.cut(d.Sleep_Hours,[0,7,9,np.inf],right=False,labels=['<7 hours','7–<9 hours','9+ hours'])
    d['Pulse_Pressure']=d.Systolic_BP_mmHg-d.Diastolic_BP_mmHg
    d['Estimated_MAP']=d.Diastolic_BP_mmHg+d.Pulse_Pressure/3
    return d

def prevalence(d, group):
    t=d.groupby(group,observed=True).HTN.agg(n='size',cases='sum').reset_index()
    t['prevalence_pct']=100*t.cases/t.n
    p=t.cases/t.n; z=1.96; den=1+z*z/t.n
    mid=(p+z*z/(2*t.n))/den; half=z*np.sqrt(p*(1-p)/t.n+z*z/(4*t.n*t.n))/den
    t['lower_pct']=100*(mid-half); t['upper_pct']=100*(mid+half)
    return t

def cohort(d, ages, genders):
    return d[d.Age.between(*ages)&d.Gender.isin(genders)]

def numeric_summary(d, columns):
    return d.groupby('Hypertension')[columns].agg(['count','median','mean']).T


# Validated application datasets
PREPROCESSED = ROOT / "data/preprocessed_hypertension.csv"
RISK_FACTORS = ROOT / "data/hypertension_risk_factors.csv"


def load_preprocessed_data():
    """Load the validated population analysis dataset."""
    data = pd.read_csv(PREPROCESSED)

    # Maintain compatibility with existing functions
    data["HTN"] = data["Hypertension_Binary"]

    return data


def load_risk_factor_data():
    """Load the dataset excluding potential target leakage."""
    data = pd.read_csv(RISK_FACTORS)

    data["HTN"] = data["Hypertension_Binary"]

    return data
