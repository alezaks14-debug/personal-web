"""Orchestrator — coordinates the full pipeline and updates task status.

The orchestrator runs each pipeline step in sequence, updating the
Task row in SQLite after each step so the frontend can poll progress.
"""
import logging
from pathlib import Path

from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.skill import Skill
from app.services.pipeline.parser import parse, ParseError
from app.services.pipeline.cleaner import clean
from app.services.pipeline.chunker import chunk
from app.services.pipeline.analyzer import analyze
from app.services.pipeline.skill_gen import generate_skill
from app.utils.llm_client import get_default

logger = logging.getLogger(__name__)


def run_pipeline(task_id: str, filepath: str, db_factory):
    """Run the full knowledge distillation pipeline.

    Each step updates the task's status in the database so the
    frontend can poll for progress via the tasks API.

    Args:
        task_id: The task's primary key
        filepath: Absolute path to the uploaded file
        db_factory: A callable that returns a new SQLAlchemy Session
    """
    db: Session = db_factory()
    try:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            logger.error(f"Task {task_id} not found")
            return

        filename = Path(filepath).name

        # ── Step 1: Parse ──
        logger.info(f"[{task_id}] Step 1/5: Parsing {filename}")
        _update_step(task, "parsing", 0, db)
        raw_text = parse(filepath)
        _update_step(task, "parsing", 20, db)

        # ── Step 2: Clean ──
        logger.info(f"[{task_id}] Step 2/5: Cleaning ({len(raw_text)} chars)")
        _update_step(task, "cleaning", 25, db)
        cleaned_text = clean(raw_text)
        _update_step(task, "cleaning", 40, db)

        # ── Step 3: Chunk ──
        logger.info(f"[{task_id}] Step 3/5: Chunking ({len(cleaned_text)} chars)")
        _update_step(task, "chunking", 45, db)
        chunks = chunk(cleaned_text)
        _update_step(task, "chunking", 60, db)

        # ── Step 4: Analyze (stub) ──
        logger.info(f"[{task_id}] Step 4/5: Analyzing ({len(chunks)} chunks)")
        _update_step(task, "analyzing", 65, db)
        analyses = analyze(chunks)
        _update_step(task, "analyzing", 80, db)

        # ── Step 5: Generate Skill (stub) ──
        logger.info(f"[{task_id}] Step 5/5: Generating Skill")
        _update_step(task, "generating", 85, db)

        default_cfg = get_default()
        model_used = f"{default_cfg['provider']}/{default_cfg['model']}"
        skill_title = Path(filename).stem

        skill_content = generate_skill(skill_title, chunks, analyses)

        skill = Skill(
            title=skill_title,
            source_filename=filename,
            source_file_type=task.file_type,
            content=skill_content,
            model_used=model_used,
            chunk_count=len(chunks),
            total_tokens=0,  # Will be tracked when AI steps are implemented
        )
        db.add(skill)
        db.flush()

        task.skill_id = skill.id
        task.status = "done"
        task.step_index = 5
        task.progress = 100.0
        db.commit()

        logger.info(f"[{task_id}] Pipeline complete → Skill {skill.id}")

    except ParseError as e:
        _fail_task(task, f"Parse error: {e}", db)
    except Exception as e:
        logger.exception(f"[{task_id}] Pipeline failed")
        _fail_task(task, str(e), db)
    finally:
        db.close()


def _update_step(task: Task, status: str, progress: float, db: Session):
    """Update the task's current step and progress."""
    task.status = status
    task.progress = progress
    if status in Task.STEPS:
        task.step_index = Task.STEPS.index(status)
    db.commit()


def _fail_task(task: Task, error: str, db: Session):
    """Mark the task as failed."""
    if task:
        task.status = "error"
        task.error_message = error
        db.commit()
