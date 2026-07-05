"""Skills router — CRUD for distilled skills."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.skill_service import get_skills, get_skill, delete_skill

router = APIRouter(prefix="/api/skills", tags=["skills"])


@router.get("")
def list_skills(limit: int = 50, offset: int = 0, db: Session = Depends(get_db)):
    """List all distilled skills."""
    skills = get_skills(db, limit=limit, offset=offset)
    return [s.to_dict() for s in skills]


@router.get("/{skill_id}")
def get_one_skill(skill_id: str, db: Session = Depends(get_db)):
    """Get a single skill by id."""
    skill = get_skill(db, skill_id)
    if not skill:
        return {"error": "Skill not found"}, 404
    return skill.to_dict()


@router.delete("/{skill_id}")
def remove_skill(skill_id: str, db: Session = Depends(get_db)):
    """Delete a skill."""
    ok = delete_skill(db, skill_id)
    if not ok:
        return {"error": "Skill not found"}, 404
    return {"ok": True}
