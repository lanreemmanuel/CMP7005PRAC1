# Hypertension Population Explorer

## Project Overview

The Hypertension Population Explorer is an interactive population health analytics application developed for the CMP7005 PRAC1 assessment, MSc Computing and Information Technology, Cardiff Metropolitan University.

The project investigates demographic, lifestyle, anthropometric and clinical characteristics associated with recorded hypertension using a synthetic dataset containing 5,000 patient records.

## Live Application

[Access the Hypertension Population Explorer](https://cmp7005prac1-8kfo2ub9vpjq2ejdvv5vtg.streamlit.app/)

## Project Objectives

- Assess and improve dataset quality.
- Investigate characteristics associated with hypertension.
- Evaluate statistical significance and effect sizes.
- Assess analytical robustness through sensitivity analysis.
- Develop an interactive and reproducible population health analytics application.

## Application Features

The dashboard contains six analytical sections:

1. Population Overview
2. Demographic and Lifestyle Factors
3. Clinical Characteristics
4. Statistical Associations
5. Sensitivity Analysis
6. Data Quality and Limitations

Interactive population filters support demographic and lifestyle subgroup exploration.

## Analytical Methodology

- Data quality assessment and preprocessing.
- Feature engineering and potential target leakage prevention.
- Exploratory data analysis.
- Chi-square tests and Cramér's V.
- Mann–Whitney U tests and rank-biserial correlation.
- Benjamini–Hochberg multiple testing correction.
- Sensitivity analysis using alternative preprocessing assumptions.
- Analytical decision logging.

## Key Findings

| Indicator | Result |
|---|---:|
| Total patient records | 5,000 |
| Recorded hypertension cases | 1,750 |
| Overall hypertension prevalence | 35.0% |
| Male hypertension prevalence | 43.4% |
| Female hypertension prevalence | 27.2% |
| Statistically significant associations | 17 |
| Documented functional requirements satisfied | 8/8 |

Age demonstrated the strongest numerical association with recorded hypertension. Waist circumference, salt intake, physical activity, creatinine and fasting glucose also demonstrated notable associations.

All 17 examined associations remained statistically significant under the investigated alternative preprocessing scenarios.

## Technologies Used

- Python
- Pandas
- NumPy
- SciPy
- Matplotlib
- Seaborn
- Plotly
- Streamlit
- Jupyter Notebook
- Pytest
- GitHub

## Repository Structure

- `app.py` — Interactive Streamlit application.
- `analysis.py` — Reusable analytical functions.
- `hypertension_analysis.ipynb` — Documented analytical workflow.
- `data/` — Source datasets, validated datasets and analytical results.
- `tests/` — Automated analytical tests.
- `requirements.txt` — Project dependencies.
- `README.md` — Project documentation.

## Installation and Local Execution

Python 3.10 or later is recommended.

Clone the repository:

```bash
git clone https://github.com/lanreemmanuel/CMP7005PRAC1.git
cd CMP7005PRAC1
```

Install project dependencies:

```bash
pip install -r requirements.txt
```

Launch the application:

```bash
streamlit run app.py
```

Run automated tests:

```bash
python -m pytest tests/ -v
```

## Application Validation

The application was evaluated through:

- Dataset integrity validation.
- Automated regression testing.
- Application execution testing.
- Functional filter validation.
- Edge-case testing.
- Streamlit compatibility validation.
- Visual verification of all six analytical sections.

All eight documented functional requirements were satisfied.

## Limitations and Ethical Considerations

The dataset contains synthetic patient records and cannot establish real-world clinical validity. Observed associations do not establish causation, and bivariate analyses do not control for potential confounding factors.

The application is intended exclusively for educational population-level analysis. It must not be used for clinical diagnosis, treatment decisions or individual risk prediction.

## Academic Information

**Module:** CMP7005 – PRAC1

**Programme:** MSc Computing and Information Technology

**Institution:** Cardiff Metropolitan University

**Project:** Hypertension Population Explorer
