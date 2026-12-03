"""Database initialization and master seed runner."""

from sqlalchemy.orm import Session

from app.db.base import Base
from app.db.session import SessionLocal, engine
import app.models  # noqa: F401
from app.db.seed_phase1 import seed_phase1_basics
from app.db.seed_phase2 import seed_phase2_careers_and_assessments
from app.db.seed_phase4 import seed_phase4_learning
from app.db.seed_phase5 import seed_phase5_market_data
from app.db.seed_phase6 import seed_phase6_projects
from app.db.seed_phase7 import seed_phase7_interviews
from app.db.seed_phase8 import seed_phase8_ecosystem
from app.db.seed_expansion import seed_expansion_data


def init_db() -> None:
    """Create all tables if not present and run initial seeders."""
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()
    try:
        seed_phase1_basics(db)
        seed_phase2_careers_and_assessments(db)
        seed_phase4_learning(db)
        seed_phase5_market_data(db)
        seed_phase6_projects(db)
        seed_phase7_interviews(db)
        seed_phase8_ecosystem(db)
        seed_expansion_data(db)
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
    print("Database initialized and Phase 1 seed data applied.")
