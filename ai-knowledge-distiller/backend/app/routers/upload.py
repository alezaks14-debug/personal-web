"""Upload router — handles file upload and pipeline triggering."""
import threading
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.orm import Session

from app.database import get_db, SessionLocal
from app.models.task import Task
from app.services.pipeline.orchestrator import run_pipeline

router = APIRouter(prefix="/api/upload", tags=["upload"])

UPLOAD_DIR = Path(__file__).parent.parent.parent / "data" / "uploads"
ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md", ".markdown", ".epub", ".docx"}


@router.post("")
async def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload a file and start the distillation pipeline.

    Returns the task_id immediately; the pipeline runs in background.
    Poll GET /api/tasks/{task_id} for progress.
    """
    # Validate extension
    if not file.filename:
        return {"error": "No filename provided"}, 400

    suffix = Path(file.filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        return {
            "error": f"Unsupported file type: {suffix}. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        }, 400

    # Save file
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    filepath = UPLOAD_DIR / file.filename
    content = await file.read()

    with open(filepath, "wb") as f:
        f.write(content)

    # Create task
    task = Task(
        filename=file.filename,
        filepath=str(filepath.absolute()),
        file_type=suffix.lstrip("."),
        file_size=len(content),
        status="parsing",
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    # Start pipeline in background thread
    thread = threading.Thread(
        target=run_pipeline,
        args=(task.id, str(filepath.absolute()), SessionLocal),
        daemon=True,
    )
    thread.start()

    return task.to_dict()
