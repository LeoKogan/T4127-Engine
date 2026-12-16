"""
Download CRA payroll deduction data (T4127 CSVs, optional PDFs).

Sources:
  - T4127 (Payroll Deductions Formulas): CSVs with rates, thresholds, claim codes
  - T4127 PDF: master formulas document for computer programs
  - T4032ON (Ontario Payroll Deductions Tables): PDFs used by the regression tests

Files are saved into <dest>/<year>/csvs and <dest>/<year>/pdfs, where <dest>
defaults to the package's own cra_data folder (or T4127_DATA_DIR), which is
exactly where payroll_calc.data.loader looks for them.
"""

import datetime
import sys
from pathlib import Path
from typing import Optional, Union

import requests

from .config import data_root

YEAR = datetime.date.today().year
YR = str(YEAR)[2:]  # e.g. "26"

# CRA publishes a January edition every year and sometimes a July edition.
EDITIONS = {"jan": "01", "jul": "07"}
T4127_BASE_TEMPLATE = "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/t4127-{edition}"
T4032_BASE_TEMPLATE = "https://www.canada.ca/content/dam/cra-arc/migration/cra-arc/tx/bsnss/tpcs/pyrll/t4032/{year}"

# Kept for backward compatibility
T4127_CSV_BASE = T4127_BASE_TEMPLATE.format(edition="jan")
T4032_PDF_BASE = T4032_BASE_TEMPLATE.format(year=YEAR)

PROVINCE_CODES = [
    "fd", "ab", "bc", "mb", "nb", "nl", "ns", "nt",
    "nv",   # Nunavut (CRA uses 'nv', not 'nu')
    "on",
    "pei",  # Prince Edward Island (CRA uses 'pei', not 'pe')
    "sk", "yt",
]
PAY_PERIODS = ["52", "26", "24", "12"]


def csv_filenames(year: int = YEAR, edition: str = "jan") -> list[str]:
    """CSV file names for a tax year and edition (jan/jul)."""
    sfx = f"{EDITIONS[edition]}-{str(year)[2:]}"
    claim = [f"cc-{prov}-{sfx}e.csv" for prov in PROVINCE_CODES]
    rates = [
        f"cpp-qpp-br-{sfx}e.csv",
        f"cpp-qpp-ttl-{sfx}e.csv",
        f"cpp-qpp-addntl-{sfx}e.csv",
        f"cpp-qpp-scnd-addntl-{sfx}e.csv",
        f"ei-{sfx}e.csv",
        f"qpip-{sfx}e.csv",
        f"rtsncmtrshldcnstnt-{sfx}e.csv",
        f"thrrtsmnts-{sfx}e.csv",
    ]
    return claim + rates


def formula_pdf_filename(year: int = YEAR, edition: str = "jan") -> str:
    return f"t4127-{EDITIONS[edition]}-{str(year)[2:]}e.pdf"


def t4032_on_pdfs(year: int = YEAR) -> list[str]:
    yr = str(year)[2:]
    return (
        [f"t4032-on-1-{yr}e.pdf"]
        + [f"t4032cpp-{pp}pp-{yr}eng.pdf" for pp in PAY_PERIODS]
        + [f"t4032cpp2-rpc2-{yr}eng.pdf"]
        + [f"t4032einoqc-{yr}eng.pdf"]
        + [f"t4032-on-{pp}pp-{yr}-eng.pdf" for pp in PAY_PERIODS]
    )


# Backward-compatible module constants
ALL_CSVS = csv_filenames(YEAR)
T4127_FORMULA_PDF = formula_pdf_filename(YEAR)
T4032_ON_PDFS = t4032_on_pdfs(YEAR)


def download_file(url: str, dest: Path, timeout: int = 30) -> bool:
    """Download a single file. Returns True on success."""
    try:
        r = requests.get(url, timeout=timeout)
        r.raise_for_status()
        dest.write_bytes(r.content)
        return True
    except requests.RequestException as e:
        print(f"  FAILED: {e}", file=sys.stderr)
        return False


def download_all(year: Optional[int] = None, dest: Optional[Union[str, Path]] = None,
                 edition: str = "jan", include_pdfs: bool = True) -> bool:
    """Download one CRA edition. Returns True when every file succeeded."""
    year = year or YEAR
    data_dir = Path(dest or data_root()) / str(year)
    csv_dir = data_dir / "csvs"
    pdf_dir = data_dir / "pdfs"
    csv_dir.mkdir(parents=True, exist_ok=True)
    base = T4127_BASE_TEMPLATE.format(edition=edition)

    ok, fail = 0, 0
    files = csv_filenames(year, edition)
    print(f"=== Downloading T4127 CSVs ({len(files)} files, {edition} {year}) ===")
    for filename in files:
        print(f"  {filename} ...", end=" ")
        if download_file(f"{base}/{filename}", csv_dir / filename):
            print("OK")
            ok += 1
        else:
            fail += 1

    if include_pdfs:
        pdf_dir.mkdir(parents=True, exist_ok=True)
        pdf = formula_pdf_filename(year, edition)
        print(f"\n=== Downloading T4127 Formulas PDF ===\n  {pdf} ...", end=" ")
        if download_file(f"{base}/{pdf}", pdf_dir / pdf):
            print("OK")
            ok += 1
        else:
            fail += 1
        pdfs = t4032_on_pdfs(year)
        t4032_base = T4032_BASE_TEMPLATE.format(year=year)
        print(f"\n=== Downloading T4032ON PDFs ({len(pdfs)} files) ===")
        for filename in pdfs:
            print(f"  {filename} ...", end=" ")
            if download_file(f"{t4032_base}/{filename}", pdf_dir / filename):
                print("OK")
                ok += 1
            else:
                fail += 1

    print(f"\nDone: {ok} succeeded, {fail} failed")
    print(f"Data saved to: {data_dir.resolve()}")
    return fail == 0


if __name__ == "__main__":
    success = download_all()
    sys.exit(0 if success else 1)
