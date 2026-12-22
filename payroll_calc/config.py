"""Enums, constants, and province code mappings for CRA payroll deductions."""

import os
from enum import Enum
from pathlib import Path
from typing import Optional, Union

# Default tax year. Override with the T4127_YEAR environment variable.
YEAR = int(os.environ.get("T4127_YEAR", "2026"))
YR = str(YEAR)[2:]

# CRA data bundled inside the package: payroll_calc/cra_data/<year>/csvs
PACKAGE_DATA_ROOT = Path(__file__).parent / "cra_data"


def data_root() -> Path:
    """Root folder holding <year>/csvs. Override with T4127_DATA_DIR."""
    env = os.environ.get("T4127_DATA_DIR")
    return Path(env) if env else PACKAGE_DATA_ROOT


def csv_path(year: Optional[int] = None, data_dir: Optional[Union[str, Path]] = None) -> Path:
    """Folder with the CRA CSVs for a tax year (default: YEAR)."""
    root = Path(data_dir) if data_dir else data_root()
    return root / str(year or YEAR) / "csvs"


def available_years(data_dir: Optional[Union[str, Path]] = None) -> list[int]:
    """Tax years that have a csvs folder under the data root."""
    root = Path(data_dir) if data_dir else data_root()
    if not root.is_dir():
        return []
    return sorted(int(d.name) for d in root.iterdir() if d.name.isdigit() and (d / "csvs").is_dir())


CRA_DATA_PATH = csv_path()


class Province(str, Enum):
    """Canadian provinces and territories (excluding Quebec for provincial tax)."""
    AB = "AB"
    BC = "BC"
    MB = "MB"
    NB = "NB"
    NL = "NL"
    NS = "NS"
    NT = "NT"
    NU = "NU"
    ON = "ON"
    PE = "PE"
    SK = "SK"
    YT = "YT"


class PayPeriod(int, Enum):
    """Standard pay period frequencies."""
    WEEKLY = 52
    BIWEEKLY = 26
    SEMI_MONTHLY = 24
    MONTHLY = 12


# CRA CSV filenames use non-standard province codes
PROVINCE_TO_CRA_CODE = {
    Province.AB: "ab",
    Province.BC: "bc",
    Province.MB: "mb",
    Province.NB: "nb",
    Province.NL: "nl",
    Province.NS: "ns",
    Province.NT: "nt",
    Province.NU: "nv",   # CRA uses 'nv' for Nunavut
    Province.ON: "on",
    Province.PE: "pei",  # CRA uses 'pei' for PEI
    Province.SK: "sk",
    Province.YT: "yt",
}

# CRA CSV province codes back to our enum (includes Federal)
CRA_CODE_TO_PROVINCE = {v: k for k, v in PROVINCE_TO_CRA_CODE.items()}

# Table 8.1 uses short codes without prefix
TABLE81_CODE_TO_PROVINCE = {
    "AB": Province.AB,
    "BC": Province.BC,
    "MB": Province.MB,
    "NB": Province.NB,
    "NL": Province.NL,
    "NS": Province.NS,
    "NT": Province.NT,
    "NU": Province.NU,
    "ON": Province.ON,
    "PE": Province.PE,
    "SK": Province.SK,
    "YT": Province.YT,
}

# T4032 table income step sizes per pay period
# CRA uses $8 for weekly; other periods scale proportionally (8 * P/52)
TABLE_STEP_SIZE = {
    PayPeriod.WEEKLY: 8,
    PayPeriod.BIWEEKLY: 16,
    PayPeriod.SEMI_MONTHLY: 18,
    PayPeriod.MONTHLY: 34,
}

# BPAF dynamic formula parameters (from T4127 PDF Chapter 2)
BPAF_MAX = "16452"
BPAF_MIN = "14829"
BPAF_CLAWBACK_START = "181440"
BPAF_CLAWBACK_END = "258482"
BPAF_CLAWBACK_AMOUNT = "1623"
BPAF_CLAWBACK_RANGE = "77042"

# BPAMB dynamic formula parameters
BPAMB_MAX = "15780"
BPAMB_CLAWBACK_START = "200000"
BPAMB_CLAWBACK_END = "400000"

# Yearly constants that are written in the T4127 text (not in the CSVs).
# Keyed by tax year; unknown years fall back to the latest known year.
BPAF_BY_YEAR = {
    2026: {"max": "16452", "min": "14829", "start": "181440", "end": "258482",
           "amount": "1623", "range": "77042"},
    2027: {"max": "16879", "min": "15214", "start": "186157", "end": "265203",
           "amount": "1665", "range": "79046"},
}
# Alberta K5P = max(0, (K1P + K2P - threshold) x 0.25)
ALBERTA_K5P_THRESHOLD_BY_YEAR = {2026: "4896", 2027: "4993.92"}
