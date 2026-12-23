"""Infrastructure Layer (adapters: SQLite, Playwright, BS4 parsers, CSV/XLSX, Google Sheets).

SQLite SQLAlchemy persistence lives exclusively under infrastructure/database/.
Allowed imports: domain, config, monitoring, common, approved external libraries.
Forbidden imports: fastapi (API).
"""
