"""Task model - tracks pipeline processing status."""
import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, Integer, Float, Text
from app.database import Base


class Task(Base):
    __tablename__ = "tasks"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4())[:8])
    filename = Column(String, nullable=False)
    filepath = Column(String, nullable=False)
    file_type = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)

    # Pipeline step: parsing | cleaning | chunking | analyzing | generating | done | error
    status = Column(String, default="parsing", nullable=False)
    step_index = Column(Integer, default=0)  # 0-5
    progress = Column(Float, default=0.0)  # 0-100
    error_message = Column(Text, nullable=True)

    # Timing
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Result references
    skill_id = Column(String, nullable=True)

    STEPS = ["parsing", "cleaning", "chunking", "analyzing", "generating", "done"]

    def to_dict(self):
        return {
            "id": self.id,
            "filename": self.filename,
            "file_type": self.file_type,
            "file_size": self.file_size,
            "status": self.status,
            "step_index": self.step_index,
            "progress": self.progress,
            "error_message": self.error_message,
            "steps": self.STEPS,
            "skill_id": self.skill_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
