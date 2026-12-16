"""Tests for the bundled CRA data and the configurable data directory / year."""

import shutil
from decimal import Decimal

import pytest

from payroll_calc import config
from payroll_calc.calculator import calculate
from payroll_calc.config import PayPeriod, Province, csv_path, available_years
from payroll_calc.data.loader import load_cra_data, detect_suffix
from payroll_calc.download_cra import csv_filenames
from payroll_calc.models import DeductionRequest


def _smoke(cra):
    return calculate(DeductionRequest(province=Province.AB, pay_period=PayPeriod.BIWEEKLY,
                                      gross_pay=Decimal("1200")), cra)


def test_bundled_2026_csvs_present():
    path = csv_path(2026, config.PACKAGE_DATA_ROOT)
    for name in csv_filenames(2026, "jan"):
        assert (path / name).is_file(), name
    assert 2026 in available_years(config.PACKAGE_DATA_ROOT)


def test_load_by_year_matches_default():
    r = _smoke(load_cra_data(year=2026))
    assert (r.federal_tax, r.provincial_tax, r.cpp_total, r.ei_premium) == (
        Decimal("59.72"), Decimal("19.31"), Decimal("63.39"), Decimal("19.56"))


def test_custom_data_dir(tmp_path, monkeypatch):
    shutil.copytree(csv_path(2026, config.PACKAGE_DATA_ROOT), tmp_path / "2026" / "csvs")
    r1 = _smoke(load_cra_data(year=2026, data_dir=tmp_path))
    monkeypatch.setenv("T4127_DATA_DIR", str(tmp_path))
    r2 = _smoke(load_cra_data(year=2026))
    assert r1 == r2
    assert r1.federal_tax == Decimal("59.72")


def test_detect_suffix_prefers_july(tmp_path):
    (tmp_path / "rtsncmtrshldcnstnt-01-26e.csv").write_text("")
    assert detect_suffix(tmp_path) == "01-26"
    (tmp_path / "rtsncmtrshldcnstnt-07-26e.csv").write_text("")
    assert detect_suffix(tmp_path) == "07-26"
    assert detect_suffix(tmp_path, 2027) == "01-27"


def test_july_filenames():
    assert "ei-07-26e.csv" in csv_filenames(2026, "jul")


def test_missing_year_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_cra_data(year=2031, data_dir=tmp_path)
