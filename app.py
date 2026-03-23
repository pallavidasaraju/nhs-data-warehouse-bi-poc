"""
NHS Data Warehouse BI Platform
Demonstrates: SUS/SLAM-aligned commissioning output generation, Payment by Results (PbR)
data pipeline, SQL data models, and self-service BI dashboards for NHS healthcare analytics.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sample_data import (
    generate_sus_spells,
    generate_slam_activity,
    generate_pbr_summary,
)

st.set_page_config(page_title="NHS Data Warehouse BI Platform", layout="wide", page_icon="📊")

# ── Data ──────────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    sus = generate_sus_spells(300)
    slam = generate_slam_activity(200)
    pbr = generate_pbr_summary(sus)
    return pd.DataFrame(sus), pd.DataFrame(slam), pd.DataFrame(pbr)

sus_df, slam_df, pbr_df = load_data()

# ── Header ────────────────────────────────────────────────────────────────────
st.title("📊 NHS Data Warehouse BI Platform")
st.caption("Buckinghamshire Healthcare NHS Trust | Business Intelligence & Analytics")
st.markdown("Demonstrates NHS commissioning data warehouse analytics: SUS/SLAM outputs, Payment by Results (PbR) pipeline, NHS Data Standards compliance, and self-service BI dashboards.")
st.divider()

tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Commissioning Overview",
    "🏥 SUS Inpatient Activity",
    "📋 SLAM Monitoring",
    "💷 Payment by Results (PbR)"
])

# ── Tab 1: Commissioning Overview ─────────────────────────────────────────────
with tab1:
    col1, col2, col3, col4 = st.columns(4)
    total_tariff = sus_df["pbr_tariff_gbp"].sum()
    total_spells = len(sus_df)
    avg_los = sus_df["los_days"].mean()
    slam_variance = slam_df["variance"].sum()

    col1.metric("Total SUS Spells", f"{total_spells:,}")
    col2.metric("Total PbR Tariff", f"£{total_tariff:,.0f}")
    col3.metric("Average LoS (days)", f"{avg_los:.1f}")
    col4.metric("SLAM Total Variance", f"{slam_variance:+.0f}")

    st.subheader("Monthly Commissioning Activity by Specialty")
    monthly_spec = sus_df.groupby(["month", "specialty"])["spell_id"].count().reset_index()
    monthly_spec.columns = ["Month", "Specialty", "Spells"]
    fig = px.line(monthly_spec, x="Month", y="Spells", color="Specialty",
                  title="Monthly SUS Spells by Specialty")
    st.plotly_chart(fig, use_container_width=True)

    col_a, col_b = st.columns(2)
    with col_a:
        spec_counts = sus_df["specialty"].value_counts().reset_index()
        spec_counts.columns = ["Specialty", "Spells"]
        fig2 = px.pie(spec_counts, names="Specialty", values="Spells",
                      title="Spell Distribution by Specialty",
                      color_discrete_sequence=px.colors.qualitative.Safe)
        st.plotly_chart(fig2, use_container_width=True)
    with col_b:
        adm_counts = sus_df["admission_method"].value_counts().reset_index()
        adm_counts.columns = ["Admission Method", "Count"]
        fig3 = px.bar(adm_counts, x="Admission Method", y="Count",
                      title="Spells by Admission Method",
                      color="Admission Method")
        st.plotly_chart(fig3, use_container_width=True)

# ── Tab 2: SUS Inpatient Activity ─────────────────────────────────────────────
with tab2:
    st.subheader("SUS Inpatient Spell Detail")
    st.info("Secondary Uses Service (SUS) — NHS inpatient activity data used for commissioning, benchmarking, and national reporting.")

    specialty_filter = st.multiselect("Filter by Specialty", sus_df["specialty"].unique().tolist(),
                                       default=sus_df["specialty"].unique().tolist())
    filtered = sus_df[sus_df["specialty"].isin(specialty_filter)]

    st.subheader("Length of Stay Distribution")
    fig4 = px.histogram(filtered, x="los_days", nbins=20,
                        title="Length of Stay (Days) — SUS Inpatient Spells",
                        color_discrete_sequence=["#3498db"])
    st.plotly_chart(fig4, use_container_width=True)

    st.subheader("Top Diagnoses (ICD-10 Primary)")
    diag_counts = filtered["diagnosis_description"].value_counts().reset_index()
    diag_counts.columns = ["Diagnosis", "Count"]
    fig5 = px.bar(diag_counts, x="Count", y="Diagnosis", orientation="h",
                  title="Primary Diagnoses by Volume", color="Count",
                  color_continuous_scale="Blues")
    st.plotly_chart(fig5, use_container_width=True)

    st.subheader("HRG Code Activity")
    hrg_counts = filtered["hrg_code"].value_counts().reset_index()
    hrg_counts.columns = ["HRG Code", "Spells"]
    st.dataframe(hrg_counts, use_container_width=True)

# ── Tab 3: SLAM Monitoring ────────────────────────────────────────────────────
with tab3:
    st.subheader("SLAM — Service Level Agreement Monitoring")
    st.info("SLAM monitors actual vs contracted activity for NHS commissioning. Variances trigger contract performance reviews.")

    over_performing = len(slam_df[slam_df["variance"] > 10])
    under_performing = len(slam_df[slam_df["variance"] < -10])
    on_target = len(slam_df) - over_performing - under_performing

    col1, col2, col3 = st.columns(3)
    col1.metric("Over-performing Contracts", over_performing, delta=f"+{over_performing}")
    col2.metric("Under-performing Contracts", under_performing, delta=f"-{under_performing}", delta_color="inverse")
    col3.metric("On Target", on_target)

    fig6 = px.scatter(slam_df, x="contracted_activity", y="actual_activity",
                      color="service", size="actual_activity",
                      title="SLAM: Contracted vs Actual Activity",
                      labels={"contracted_activity": "Contracted Activity", "actual_activity": "Actual Activity"})
    fig6.add_shape(type="line", x0=70, y0=70, x1=130, y1=130,
                   line=dict(color="red", dash="dash"))
    st.plotly_chart(fig6, use_container_width=True)

    st.subheader("Variance by Service")
    service_var = slam_df.groupby("service")["variance"].sum().reset_index()
    service_var.columns = ["Service", "Total Variance"]
    fig7 = px.bar(service_var, x="Service", y="Total Variance",
                  title="SLAM Cumulative Variance by Service",
                  color="Total Variance", color_continuous_scale="RdYlGn")
    st.plotly_chart(fig7, use_container_width=True)

# ── Tab 4: Payment by Results ─────────────────────────────────────────────────
with tab4:
    st.subheader("Payment by Results (PbR) Pipeline")
    st.info("PbR calculates NHS payments to providers using HRG tariffs. This dashboard aggregates SUS spell data into monthly commissioning invoices.")

    monthly_tariff = sus_df.groupby("month")["pbr_tariff_gbp"].sum().reset_index()
    monthly_tariff.columns = ["Month", "Total PbR Tariff (£)"]
    fig8 = px.bar(monthly_tariff, x="Month", y="Total PbR Tariff (£)",
                  title="Monthly PbR Tariff — NHS Commissioning",
                  color="Total PbR Tariff (£)", color_continuous_scale="Blues")
    st.plotly_chart(fig8, use_container_width=True)

    st.subheader("PbR Commissioning Summary by Month and Commissioner")
    pbr_view = sus_df.groupby(["month", "commissioner_code"]).agg(
        spells=("spell_id", "count"),
        total_tariff=("pbr_tariff_gbp", "sum"),
        excess_bed_days=("excess_bed_days", "sum")
    ).reset_index()
    pbr_view.columns = ["Month", "Commissioner", "Spells", "Tariff (£)", "Excess Bed Days"]
    pbr_view["Tariff (£)"] = pbr_view["Tariff (£)"].round(0)
    st.dataframe(pbr_view, use_container_width=True)

    st.download_button(
        label="📥 Download PbR Summary (CSV)",
        data=pbr_view.to_csv(index=False),
        file_name="pbr_commissioning_summary.csv",
        mime="text/csv",
    )
