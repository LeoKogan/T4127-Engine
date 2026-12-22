# About this fork

This fork of [asterling/T4127-Engine](https://github.com/asterling/T4127-Engine)
(AGPL-3.0-or-later) is used by the **Canadian Payroll** Frappe app. It keeps
the upstream history and adds only small packaging changes:

- **Bundled CRA data.** The 2026 (122nd edition, January) T4127 CSVs ship inside
  the package at `payroll_calc/cra_data/2026/csvs`, so `pip install` works with
  no download step. The large T4032 PDFs used by the exhaustive tests stay out
  of git and out of the wheel (`t4127 download` fetches them).
- **Configurable data directory and year.** `load_cra_data(year=..., data_dir=...)`,
  or the `T4127_DATA_DIR` and `T4127_YEAR` environment variables. The data
  layout is `<root>/<year>/csvs`. January (`-01-YY`) and July (`-07-YY`) file
  names are both detected; July wins when both are present.
- **Downloader.** `t4127 download --year 2027 --edition jan --dest DIR --no-pdfs`
  now writes straight to where the loader looks (the package data folder by default).
- **Pinned version** `0.1.1` (tag `v0.1.1`), and the `mcp` extra pinned to `<2`
  because the MCP server uses the v1 `FastMCP` API.

Upstream base: commit `c38f968` (v0.1.0).

Note: a few year-specific constants still live in code (`config.py` BPAF/BPAMB
parameters, Alberta K5P threshold, Ontario/BC reduction values). When the CRA
publishes a new year, check those against the new T4127 edition, not just the CSVs.

## 2027 edition (December 2026)

- **Bundled CRA data for 2027.** The 2027 (124th edition, effective January 1,
  2027) T4127 CSVs ship at `payroll_calc/cra_data/2027/csvs`.
- **Year-aware constants.** `load_cra_data` records the tax year on `CraData.year`.
  The Alberta K5P threshold now follows that year ($4,896 for 2026, $4,993.92 for
  2027). The British Columbia tax reduction upper limit is derived from S2
  (Table 8.2), which gives $41,722 for 2026 and $44,952 for 2027. Years without
  known constants use the latest known year.
