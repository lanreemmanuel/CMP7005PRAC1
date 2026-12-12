import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from analysis import *
def test_source():
    d=prepare(load_data()); assert len(d)==5000; assert d.HTN.sum()==1750
    assert (d.Pulse_Pressure==d.Systolic_BP_mmHg-d.Diastolic_BP_mmHg).all()
    assert d.Alcohol_Consumption.eq('Unknown').sum()==1368
    assert d.Sleep_Hours.isna().sum()==163

def test_groups():
    d=prepare(load_data()); t=prevalence(d,'Gender'); assert t.n.sum()==5000
    assert (t.lower_pct<=t.prevalence_pct).all(); assert (t.upper_pct>=t.prevalence_pct).all()
    assert cohort(d,(18,90),[]).empty
    assert len(cohort(d,(18,90),['Female','Male']))==5000
