"""
NHS Data Warehouse BI Platform — Synthetic Data Generator
Generates realistic NHS commissioning, SUS/SLAM, and PbR datasets for data warehouse analytics.
"""
from __future__ import annotations
import random
from datetime import datetime, timedelta
from typing import Any


SPECIALTIES = ["Cardiology", "Orthopaedics", "Oncology", "General Surgery", "Neurology", "Paediatrics", "A&E"]
PROVIDERS = ["Buckinghamshire Healthcare NHS Trust", "Oxford University Hospitals", "Milton Keynes University Hospital"]
COMMISSIONER_CODES = ["14E", "06N", "10Q", "15M", "13P"]  # ICB codes
ICD10_CODES = {
    "I21": "Acute myocardial infarction",
    "M16": "Osteoarthritis of hip",
    "C18": "Malignant neoplasm of colon",
    "K35": "Acute appendicitis",
    "J18": "Pneumonia, unspecified organism",
}
HRG_CODES = ["AA22A", "HB13B", "LA04A", "FZ38Z", "DZ11M"]  # Healthcare Resource Groups
ADMISSION_METHODS = ["Elective", "Emergency", "Transfer", "Maternity"]
DISCHARGE_METHODS = ["Clinical decision", "Transfer", "Death", "Self-discharge"]


def random_date(start_days_ago: int = 365, end_days_ago: int = 0) -> datetime:
    days = random.randint(end_days_ago, start_days_ago)
    return datetime.now() - timedelta(days=days)


def generate_sus_spells(n: int = 300) -> list[dict[str, Any]]:
    """SUS (Secondary Uses Service) inpatient spell records."""
    records = []
    for i in range(n):
        admission = random_date(365, 30)
        los = random.randint(1, 21)
        discharge = admission + timedelta(days=los)
        icd = random.choice(list(ICD10_CODES.keys()))
        records.append({
            "spell_id": f"SUS-{i+1:06d}",
            "commissioner_code": random.choice(COMMISSIONER_CODES),
            "provider": random.choice(PROVIDERS),
            "specialty": random.choice(SPECIALTIES),
            "admission_method": random.choice(ADMISSION_METHODS),
            "discharge_method": random.choice(DISCHARGE_METHODS),
            "admission_date": admission.strftime("%Y-%m-%d"),
            "discharge_date": discharge.strftime("%Y-%m-%d"),
            "los_days": los,
            "primary_diagnosis": icd,
            "diagnosis_description": ICD10_CODES[icd],
            "hrg_code": random.choice(HRG_CODES),
            "pbr_tariff_gbp": round(random.uniform(800, 8000), 2),
            "excess_bed_days": max(0, los - 7),
            "month": admission.strftime("%Y-%m"),
        })
    return records


def generate_slam_activity(n: int = 200) -> list[dict[str, Any]]:
    """SLAM (Service Level Agreement Monitoring) activity records."""
    records = []
    for i in range(n):
        activity_date = random_date(180, 0)
        records.append({
            "slam_id": f"SLAM-{i+1:06d}",
            "commissioner_code": random.choice(COMMISSIONER_CODES),
            "service": random.choice(SPECIALTIES),
            "activity_type": random.choice(["Inpatient", "Outpatient", "Day case", "A&E attendance"]),
            "activity_date": activity_date.strftime("%Y-%m-%d"),
            "contracted_activity": random.randint(80, 120),
            "actual_activity": random.randint(70, 130),
            "variance": 0,
            "month": activity_date.strftime("%Y-%m"),
        })
        records[-1]["variance"] = records[-1]["actual_activity"] - records[-1]["contracted_activity"]
    return records


def generate_pbr_summary(sus_spells: list[dict]) -> list[dict]:
    """Aggregate SUS spells into monthly PbR commissioning summaries."""
    from collections import defaultdict
    monthly: dict[str, dict] = defaultdict(lambda: {
        "spells": 0, "total_tariff_gbp": 0.0, "excess_bed_days": 0
    })
    for spell in sus_spells:
        key = f"{spell['month']}_{spell['commissioner_code']}"
        monthly[key]["month"] = spell["month"]
        monthly[key]["commissioner_code"] = spell["commissioner_code"]
        monthly[key]["spells"] += 1
        monthly[key]["total_tariff_gbp"] += spell["pbr_tariff_gbp"]
        monthly[key]["excess_bed_days"] += spell["excess_bed_days"]
    result = []
    for key, val in monthly.items():
        val["avg_los"] = round(val["total_tariff_gbp"] / max(val["spells"], 1) / 1000, 1)
        result.append(val)
    return sorted(result, key=lambda x: x.get("month", ""))


if __name__ == "__main__":
    sus = generate_sus_spells(300)
    slam = generate_slam_activity(200)
    pbr = generate_pbr_summary(sus)
    print(f"SUS spells: {len(sus)}")
    print(f"SLAM records: {len(slam)}")
    print(f"PbR monthly summaries: {len(pbr)}")
