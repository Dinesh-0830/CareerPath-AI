"""Standalone script to initialize schema and apply all idempotent CareerPath AI seeders."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT))

from app.db.init_db import init_db


if __name__ == "__main__":
    init_db()
    print("CareerPath AI database schema and seed data verified successfully.")
