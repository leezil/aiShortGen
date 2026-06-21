import json
import re
import uuid
from pathlib import Path

from app.config import settings
from app.schemas.scene import Project, ProjectScript

EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
PHONE_PATTERN = re.compile(r"01[0-9]-?\d{3,4}-?\d{4}")


def sanitize_topic(topic: str) -> str:
    cleaned = topic.strip()
    cleaned = EMAIL_PATTERN.sub("[EMAIL]", cleaned)
    cleaned = PHONE_PATTERN.sub("[PHONE]", cleaned)
    return cleaned[:500]


def ensure_dirs() -> None:
    settings.projects_dir.mkdir(parents=True, exist_ok=True)
    settings.outputs_dir.mkdir(parents=True, exist_ok=True)


def _project_path(project_id: str) -> Path:
    return settings.projects_dir / f"{project_id}.json"


def save_project(project: Project) -> Project:
    ensure_dirs()
    path = _project_path(project.id)
    path.write_text(
        json.dumps(project.model_dump(by_alias=True), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return project


def load_project(project_id: str) -> Project | None:
    path = _project_path(project_id)
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    return Project.model_validate(data)


def get_project_path(project_id: str) -> Path:
    return _project_path(project_id)


def new_project_id() -> str:
    return str(uuid.uuid4())
