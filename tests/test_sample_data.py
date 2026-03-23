"""Tests for NHS Data Warehouse BI Platform sample data."""
import pytest
from sample_data import (
    generate_sus_spells,
    generate_slam_activity,
    generate_pbr_summary,
)


def test_sus_spells_count():
    spells = generate_sus_spells(50)
    assert len(spells) == 50


def test_sus_spell_fields():
    spells = generate_sus_spells(10)
    required = [
        "spell_id", "commissioner_code", "provider", "specialty",
        "admission_method", "discharge_method", "admission_date",
        "discharge_date", "los_days", "primary_diagnosis", "diagnosis_description",
        "hrg_code", "pbr_tariff_gbp", "excess_bed_days", "month",
    ]
    for spell in spells:
        for field in required:
            assert field in spell, f"Missing field: {field}"


def test_los_positive():
    spells = generate_sus_spells(100)
    for s in spells:
        assert s["los_days"] >= 1


def test_pbr_tariff_range():
    spells = generate_sus_spells(100)
    for s in spells:
        assert 800 <= s["pbr_tariff_gbp"] <= 8000


def test_excess_bed_days_non_negative():
    spells = generate_sus_spells(100)
    for s in spells:
        assert s["excess_bed_days"] >= 0


def test_hrg_codes_valid():
    valid_hrg = {"AA22A", "HB13B", "LA04A", "FZ38Z", "DZ11M"}
    spells = generate_sus_spells(50)
    for s in spells:
        assert s["hrg_code"] in valid_hrg


def test_admission_methods_valid():
    valid = {"Elective", "Emergency", "Transfer", "Maternity"}
    spells = generate_sus_spells(50)
    for s in spells:
        assert s["admission_method"] in valid


def test_slam_activity_count():
    activity = generate_slam_activity(80)
    assert len(activity) == 80


def test_slam_variance_calculated():
    activity = generate_slam_activity(50)
    for a in activity:
        expected = a["actual_activity"] - a["contracted_activity"]
        assert a["variance"] == expected


def test_slam_fields():
    activity = generate_slam_activity(10)
    required = [
        "slam_id", "commissioner_code", "service", "activity_type",
        "activity_date", "contracted_activity", "actual_activity", "variance", "month"
    ]
    for a in activity:
        for field in required:
            assert field in a, f"Missing field: {field}"


def test_pbr_summary_not_empty():
    spells = generate_sus_spells(100)
    pbr = generate_pbr_summary(spells)
    assert len(pbr) > 0


def test_pbr_summary_fields():
    spells = generate_sus_spells(100)
    pbr = generate_pbr_summary(spells)
    for entry in pbr:
        assert "month" in entry
        assert "commissioner_code" in entry
        assert "spells" in entry
        assert "total_tariff_gbp" in entry


def test_pbr_spells_positive():
    spells = generate_sus_spells(100)
    pbr = generate_pbr_summary(spells)
    for entry in pbr:
        assert entry["spells"] > 0
        assert entry["total_tariff_gbp"] > 0


def test_pbr_total_spells_match_sus():
    spells = generate_sus_spells(100)
    pbr = generate_pbr_summary(spells)
    total_pbr_spells = sum(e["spells"] for e in pbr)
    assert total_pbr_spells == 100


def test_commissioner_codes_valid():
    valid_codes = {"14E", "06N", "10Q", "15M", "13P"}
    spells = generate_sus_spells(50)
    for s in spells:
        assert s["commissioner_code"] in valid_codes
