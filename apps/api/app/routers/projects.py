from fastapi import APIRouter, HTTPException

from app.schemas.scene import (
    GenerateRequest,
    GenerateResponse,
    PatchProjectRequest,
    PatchProjectResponse,
    Project,
)
from app.services.gemini_service import generate_script
from app.services.project_store import get_project_path, load_project, new_project_id, save_project

router = APIRouter(prefix="/api/v1/projects", tags=["projects"])


@router.post("/generate", response_model=GenerateResponse)
def create_from_topic(body: GenerateRequest):
    try:
        script = generate_script(body.topic)
    except ValueError as e:
        raise HTTPException(status_code=503, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Gemini error: {e}") from e

    project_id = new_project_id()
    project = Project(id=project_id, topic=body.topic, script=script)
    save_project(project)
    return GenerateResponse(project_id=project_id, script=script)


@router.get("/{project_id}", response_model=Project)
def get_project(project_id: str):
    project = load_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.patch("/{project_id}", response_model=PatchProjectResponse)
def patch_project(project_id: str, body: PatchProjectRequest):
    project = load_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    project.script.scenes = body.scenes
    save_project(project)
    return PatchProjectResponse(
        project=project,
        saved_to=str(get_project_path(project_id)),
    )
