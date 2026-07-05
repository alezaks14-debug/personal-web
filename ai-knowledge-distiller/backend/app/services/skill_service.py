"""Skill service — business logic for Skill CRUD."""
from sqlalchemy.orm import Session

from app.models.skill import Skill


def get_skills(db: Session, limit: int = 50, offset: int = 0) -> list[Skill]:
    """Get all skills ordered by creation date (newest first)."""
    return (
        db.query(Skill)
        .order_by(Skill.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


def get_skill(db: Session, skill_id: str) -> Skill | None:
    """Get a single skill by id."""
    return db.query(Skill).filter(Skill.id == skill_id).first()


def delete_skill(db: Session, skill_id: str) -> bool:
    """Delete a skill. Returns True if deleted, False if not found."""
    skill = db.query(Skill).filter(Skill.id == skill_id).first()
    if not skill:
        return False
    db.delete(skill)
    db.commit()
    return True
