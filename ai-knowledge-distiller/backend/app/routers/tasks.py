"""Tasks router — query task status for progress polling."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.task import Task

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.get("")
def list_tasks(limit: int = 20, db: Session = Depends(get_db)):
    """List recent tasks."""
    tasks = db.query(Task).order_by(Task.created_at.desc()).limit(limit).all()
    return [t.to_dict() for t in tasks]


@router.get("/{task_id}")
def get_task(task_id: str, db: Session = Depends(get_db)):
    """Get a single task's status for progress polling."""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        return {"error": "Task not found"}, 404
    return task.to_dict()
