
"""Interactive hypertension population health analytics dashboard."""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from analysis import load_preprocessed_data


# --------------------------------------------------
# 1. Application configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Hypertension Population Explorer",
    page_icon="🩺",
    layout="wide"
)

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"

PRIMARY_COLOR = "#0F766E"
SECONDARY_COLOR = "#94A3B8"

STATUS_COLORS = {
    "No": SECONDARY_COLOR,
    "Yes": PRIMARY_COLOR
}

px.defaults.template = "plotly_white"


# --------------------------------------------------
# 2. Reusable application functions
# --------------------------------------------------

@st.cache_data
def load_application_data():
    """Load the validated preprocessed dataset."""
    return load_preprocessed_data()


@st.cache_data
def load_results(filename):
    """Load exported analytical results."""
    return pd.read_csv(DATA_DIR / filename)


def prevalence_summary(data, variable):
    """Calculate recorded hypertension prevalence by group."""

    summary = (
        data.groupby(variable, observed=True)["HTN"]
        .agg(
            Total_Records="size",
            Hypertension_Cases="sum"
        )
        .reset_index()
    )

    summary["Prevalence (%)"] = (
        summary["Hypertension_Cases"]
        / summary["Total_Records"] * 100
    )

    return summary


def prevalence_chart(data, variable, title):
    """Generate an interactive prevalence chart."""

    summary = prevalence_summary(data, variable)

    fig = px.bar(
        summary,
        x=variable,
        y="Prevalence (%)",
        text_auto=".1f",
        hover_data=[
            "Total_Records",
            "Hypertension_Cases"
        ],
        title=title,
        color_discrete_sequence=[PRIMARY_COLOR]
    )

    fig.add_hline(
        y=data["HTN"].mean() * 100,
        line_dash="dash",
        line_color=SECONDARY_COLOR,
        annotation_text="Filtered population prevalence"
    )

    fig.update_layout(
        xaxis_title=variable.replace("_", " "),
        yaxis_title="Hypertension prevalence (%)",
        yaxis_range=[0, 110],
        showlegend=False
    )

    return fig


def numerical_chart(data, variable, title):
    """Compare numerical distributions by hypertension status."""

    fig = px.box(
        data,
        x="Hypertension",
        y=variable,
        color="Hypertension",
        color_discrete_map=STATUS_COLORS,
        category_orders={
            "Hypertension": ["No", "Yes"]
        },
        title=title,
        points="outliers"
    )

    fig.update_layout(
        xaxis_title="Recorded hypertension status",
        yaxis_title=variable.replace("_", " "),
        showlegend=False
    )

    return fig


# --------------------------------------------------
# 3. Load validated data
# --------------------------------------------------

data = load_application_data()

overall_prevalence = data["HTN"].mean() * 100


# --------------------------------------------------
# 4. Application header
# --------------------------------------------------

st.title("Hypertension Population Explorer")

st.markdown(
    """
    Interactive population health analytics dashboard exploring
    demographic, lifestyle and clinical characteristics associated
    with recorded hypertension.
    """
)

st.warning(
    "Educational population analysis only. "
    "This application is not a clinically validated diagnostic "
    "or individual risk prediction tool. "
    "Observed associations do not establish causation."
)


# --------------------------------------------------
# 5. Interactive population filters
# --------------------------------------------------

st.sidebar.header("Population Filters")

age_range = st.sidebar.slider(
    "Age range (years)",
    min_value=float(data["Age"].min()),
    max_value=float(data["Age"].max()),
    value=(
        float(data["Age"].min()),
        float(data["Age"].max())
    )
)

gender_options = sorted(
    data["Gender"].dropna().unique().tolist()
)

selected_gender = st.sidebar.multiselect(
    "Gender",
    options=gender_options,
    default=gender_options
)

bmi_options = sorted(
    data["BMI_Category"].dropna().unique().tolist()
)

selected_bmi = st.sidebar.multiselect(
    "BMI category",
    options=bmi_options,
    default=bmi_options
)

activity_options = sorted(
    data["Physical_Activity"].dropna().unique().tolist()
)

selected_activity = st.sidebar.multiselect(
    "Physical activity",
    options=activity_options,
    default=activity_options
)

salt_options = sorted(
    data["Salt_Intake"].dropna().unique().tolist()
)

selected_salt = st.sidebar.multiselect(
    "Salt intake",
    options=salt_options,
    default=salt_options
)

filtered_data = data.loc[
    data["Age"].between(*age_range)
    & data["Gender"].isin(selected_gender)
    & data["BMI_Category"].isin(selected_bmi)
    & data["Physical_Activity"].isin(selected_activity)
    & data["Salt_Intake"].isin(selected_salt)
].copy()

st.sidebar.divider()

st.sidebar.caption(
    f"Selected population: {len(filtered_data):,} "
    f"of {len(data):,} records."
)

# Handle empty population selections
if filtered_data.empty:
    st.warning(
        "No patient records match the selected filters. "
        "Please adjust the population filters."
    )
    st.stop()


# --------------------------------------------------
# 6. Application navigation
# --------------------------------------------------

(
    overview_tab,
    lifestyle_tab,
    clinical_tab,
    statistics_tab,
    sensitivity_tab,
    quality_tab
) = st.tabs([
    "Population Overview",
    "Demographic and Lifestyle Factors",
    "Clinical Characteristics",
    "Statistical Associations",
    "Sensitivity Analysis",
    "Data Quality and Limitations"
])


# --------------------------------------------------
# 7. Population overview
# --------------------------------------------------

with overview_tab:

    st.header("Population Overview")

    patient_count = len(filtered_data)

    hypertension_cases = int(
        filtered_data["HTN"].sum()
    )

    prevalence = (
        filtered_data["HTN"].mean() * 100
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Patients",
        f"{patient_count:,}"
    )

    col2.metric(
        "Recorded Hypertension Cases",
        f"{hypertension_cases:,}"
    )

    col3.metric(
        "Hypertension Prevalence",
        f"{prevalence:.1f}%"
    )

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Mean Age",
        f"{filtered_data['Age'].mean():.1f} years"
    )

    col5.metric(
        "Mean BMI",
        f"{filtered_data['BMI'].mean():.1f} kg/m²"
    )

    col6.metric(
        "Mean Systolic BP",
        f"{filtered_data['Systolic_BP_mmHg'].mean():.1f} mmHg"
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        outcome_counts = (
            filtered_data["Hypertension"]
            .value_counts()
            .rename_axis("Hypertension")
            .reset_index(name="Patients")
        )

        fig = px.pie(
            outcome_counts,
            names="Hypertension",
            values="Patients",
            hole=0.55,
            title="Recorded Hypertension Distribution",
            color="Hypertension",
            color_discrete_map=STATUS_COLORS
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    with right:

        fig = px.histogram(
            filtered_data,
            x="Age",
            color="Hypertension",
            nbins=20,
            barmode="overlay",
            opacity=0.75,
            color_discrete_map=STATUS_COLORS,
            title="Age Distribution by Hypertension Status"
        )

        fig.update_layout(
            xaxis_title="Age (years)",
            yaxis_title="Patient count"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    st.plotly_chart(
        prevalence_chart(
            filtered_data,
            "Age_Group",
            "Hypertension Prevalence by Age Group"
        ),
        width="stretch"
    )

    st.caption(
        f"Full dataset prevalence: {overall_prevalence:.1f}%. "
        "Displayed population statistics respond to the "
        "selected filters."
    )


# --------------------------------------------------
# 8. Demographic and lifestyle factors
# --------------------------------------------------

with lifestyle_tab:

    st.header("Demographic and Lifestyle Factors")

    st.markdown(
        """
        Explore how recorded hypertension prevalence varies
        across demographic, anthropometric and lifestyle groups.
        """
    )

    lifestyle_factors = {
        "Age group": "Age_Group",
        "Gender": "Gender",
        "BMI category": "BMI_Category",
        "Salt intake": "Salt_Intake",
        "Physical activity": "Physical_Activity",
        "Alcohol consumption": "Alcohol_Consumption",
        "Smoking status": "Smoking_Status",
        "Stress level": "Stress_Level",
        "Sleep duration": "Sleep_Category",
        "Family history": "Family_History_HTN"
    }

    selected_factor = st.selectbox(
        "Select a demographic or lifestyle factor",
        options=list(lifestyle_factors.keys())
    )

    factor_column = lifestyle_factors[selected_factor]

    st.plotly_chart(
        prevalence_chart(
            filtered_data,
            factor_column,
            f"Hypertension Prevalence by {selected_factor}"
        ),
        width="stretch"
    )

    factor_summary = prevalence_summary(
        filtered_data,
        factor_column
    )

    st.dataframe(
        factor_summary.round(2),
        width="stretch",
        hide_index=True
    )

    if (factor_summary["Total_Records"] < 30).any():
        st.warning(
            "Some groups contain fewer than 30 records. "
            "Interpret their prevalence estimates cautiously."
        )

    st.caption(
        "Missing numerical categories are excluded from "
        "the relevant group summaries. Unknown categorical "
        "values represent unavailable information rather "
        "than confirmed behaviour."
    )

    st.subheader("Anthropometric Characteristics")

    left, right = st.columns(2)

    with left:
        st.plotly_chart(
            numerical_chart(
                filtered_data,
                "BMI",
                "BMI by Hypertension Status"
            ),
            width="stretch"
        )

    with right:
        st.plotly_chart(
            numerical_chart(
                filtered_data,
                "Waist_Circumference_cm",
                "Waist Circumference by Hypertension Status"
            ),
            width="stretch"
        )


# --------------------------------------------------
# 9. Clinical characteristics
# --------------------------------------------------

with clinical_tab:

    st.header("Clinical Characteristics")

    st.markdown(
        """
        Compare clinical biomarker distributions between
        patients with and without recorded hypertension.
        """
    )

    clinical_factors = {
        "Creatinine (mg/dL)": "Creatinine_mg_dL",
        "Fasting glucose (mg/dL)": "Fasting_Glucose_mg_dL",
        "Cholesterol (mg/dL)": "Cholesterol_mg_dL"
    }

    selected_clinical = st.selectbox(
        "Select a clinical characteristic",
        options=list(clinical_factors.keys())
    )

    clinical_column = clinical_factors[selected_clinical]

    st.plotly_chart(
        numerical_chart(
            filtered_data,
            clinical_column,
            f"{selected_clinical} by Hypertension Status"
        ),
        width="stretch"
    )

    clinical_summary = (
        filtered_data.groupby(
            "Hypertension",
            observed=True
        )[clinical_column]
        .agg(
            Available_Records="count",
            Mean="mean",
            Median="median",
            Standard_Deviation="std"
        )
        .reset_index()
    )

    st.dataframe(
        clinical_summary.round(2),
        width="stretch",
        hide_index=True
    )

    st.info(
        "Clinical comparisons use available observations. "
        "Blood pressure and derived blood pressure variables "
        "are not treated as independent risk factors because "
        "of potential target leakage."
    )


# --------------------------------------------------
# 10. Statistical associations
# --------------------------------------------------

with statistics_tab:

    st.header("Statistical Associations and Effect Sizes")

    st.info(
        "These results were calculated in Task 2c using the "
        "full analytical dataset. Population filters do not "
        "recalculate the statistical tests."
    )

    categorical_results = load_results(
        "categorical_statistics.csv"
    )

    numerical_results = load_results(
        "numerical_statistics.csv"
    )

    statistical_results = load_results(
        "statistical_summary.csv"
    )

    st.subheader("Categorical Associations")

    categorical_plot = categorical_results.sort_values(
        "Cramer's V",
        ascending=True
    )

    fig = px.bar(
        categorical_plot,
        x="Cramer's V",
        y="Variable",
        orientation="h",
        text_auto=".3f",
        color_discrete_sequence=[PRIMARY_COLOR],
        title="Categorical Association Strength"
    )

    fig.update_layout(
        xaxis_range=[0, 1],
        yaxis_title=""
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.dataframe(
        categorical_results,
        width="stretch",
        hide_index=True
    )

    st.subheader("Numerical Associations")

    numerical_plot = numerical_results.sort_values(
        "Absolute Effect Size",
        ascending=True
    )

    fig = px.bar(
        numerical_plot,
        x="Absolute Effect Size",
        y="Variable",
        orientation="h",
        text_auto=".3f",
        color_discrete_sequence=[PRIMARY_COLOR],
        title="Numerical Association Strength"
    )

    fig.update_layout(
        xaxis_range=[0, 1],
        xaxis_title="Absolute rank-biserial correlation",
        yaxis_title=""
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.dataframe(
        numerical_results,
        width="stretch",
        hide_index=True
    )

    st.subheader("Multiple Testing Correction")

    st.dataframe(
        statistical_results,
        width="stretch",
        hide_index=True
    )

    st.caption(
        "Statistical significance should be interpreted "
        "alongside effect size, sample size and practical "
        "relevance. Cramer's V and rank-biserial correlation "
        "are different association measures."
    )


# --------------------------------------------------
# 11. Sensitivity analysis
# --------------------------------------------------

with sensitivity_tab:

    st.header("Sensitivity Analysis")

    st.markdown(
        """
        Evaluate the robustness of the analytical findings
        under alternative preprocessing assumptions:

        - Available-case analysis versus median imputation.
        - Retention of outliers versus IQR-based winsorisation.
        - Exclusion versus inclusion of Unknown categories.
        """
    )

    st.info(
        "Sensitivity results represent the full analytical "
        "dataset and are independent of the population filters."
    )

    numerical_sensitivity = load_results(
        "numerical_sensitivity.csv"
    )

    categorical_sensitivity = load_results(
        "categorical_sensitivity.csv"
    )

    st.subheader("Numerical Effect Size Stability")

    numerical_sensitivity_plot = (
        numerical_sensitivity.rename(
            columns={
                numerical_sensitivity.columns[0]: "Variable"
            }
        )
    )

    fig = px.bar(
        numerical_sensitivity_plot,
        x=[
            "Original",
            "Median Imputation",
            "Winsorisation"
        ],
        y="Variable",
        orientation="h",
        barmode="group",
        color_discrete_sequence=[
            PRIMARY_COLOR,
            SECONDARY_COLOR,
            "#D97706"
        ],
        title="Comparison of Numerical Effect Sizes"
    )

    fig.update_layout(
        xaxis_title="Rank-biserial correlation",
        yaxis_title="",
        legend_title="Preprocessing scenario"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.dataframe(
        numerical_sensitivity,
        width="stretch",
        hide_index=True
    )

    st.subheader("Categorical Effect Size Stability")

    fig = px.bar(
        categorical_sensitivity,
        x=[
            "Original Cramer's V",
            "Alternative Cramer's V"
        ],
        y="Variable",
        orientation="h",
        barmode="group",
        color_discrete_sequence=[
            PRIMARY_COLOR,
            SECONDARY_COLOR
        ],
        title="Comparison of Categorical Effect Sizes"
    )

    fig.update_layout(
        xaxis_title="Cramer's V",
        yaxis_title="",
        legend_title="Preprocessing scenario"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.dataframe(
        categorical_sensitivity,
        width="stretch",
        hide_index=True
    )

    st.success(
        "The documented sensitivity analysis found that "
        "all 17 examined associations remained statistically "
        "significant under the three alternative "
        "preprocessing scenarios."
    )

    st.caption(
        "Robustness under selected preprocessing scenarios "
        "does not establish clinical validity or eliminate "
        "other sources of analytical uncertainty."
    )


# --------------------------------------------------
# 12. Data quality and limitations
# --------------------------------------------------

with quality_tab:

    st.header("Data Quality and Limitations")

    st.info(
        "Data quality indicators and analytical decisions "
        "refer to the complete validated dataset."
    )

    st.subheader("Dataset Quality Summary")

    quality_summary = pd.DataFrame({
        "Data Quality Indicator": [
            "Total records",
            "Available application variables",
            "Remaining missing values",
            "Exact duplicate records",
            "Missing hypertension outcomes"
        ],
        "Value": [
            len(data),
            data.shape[1],
            int(data.isna().sum().sum()),
            int(data.duplicated().sum()),
            int(data["Hypertension"].isna().sum())
        ]
    })

    st.dataframe(
        quality_summary,
        width="stretch",
        hide_index=True
    )

    st.subheader("Remaining Missing Observations")

    missing_summary = pd.DataFrame({
        "Variable": data.columns,
        "Missing Records": data.isna().sum().values,
        "Missing Percentage": (
            data.isna().mean().values * 100
        )
    })

    missing_summary = missing_summary.loc[
        missing_summary["Missing Records"] > 0
    ].sort_values(
        "Missing Percentage",
        ascending=False
    )

    if not missing_summary.empty:

        fig = px.bar(
            missing_summary,
            x="Missing Percentage",
            y="Variable",
            orientation="h",
            text_auto=".2f",
            color_discrete_sequence=[PRIMARY_COLOR],
            title="Remaining Missing Values by Variable"
        )

        fig.update_layout(
            xaxis_title="Missing observations (%)",
            yaxis_title=""
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    st.dataframe(
        missing_summary.round(2),
        width="stretch",
        hide_index=True
    )

    st.caption(
        "Unknown categorical values are not counted as "
        "missing by pandas but still represent unavailable "
        "source information."
    )

    st.subheader("Analytical Decision Log")

    decision_log = load_results(
        "analytical_decision_log.csv"
    )

    st.dataframe(
        decision_log,
        width="stretch",
        hide_index=True
    )

    st.subheader("Critical Limitations")

    st.markdown(
        """
        - The dataset contains synthetic patient records.
        - Observed associations do not establish causation.
        - Bivariate analyses do not control for confounding.
        - Missing observations may introduce information bias.
        - Blood pressure-related variables were excluded
          from risk factor analysis to reduce potential leakage.
        - Findings cannot establish real-world clinical validity.
        - The application must not be used for clinical diagnosis
          or individual risk prediction.
        """
    )


# --------------------------------------------------
# 13. Application footer
# --------------------------------------------------

st.divider()

st.caption(
    "CMP7005 – PRAC1 | MSc Computing and Information "
    "Technology | Cardiff Metropolitan University | "
    "Educational Population Health Analytics"
)
