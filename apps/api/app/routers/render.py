from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.config import settings
from app.schemas.scene import Project, RenderResponse
from app.services.project_store import load_project, save_project
from app.services.render_pipeline import render_project

router = APIRouter(prefix="/api/v1", tags=["render"])


@router.post("/render/{project_id}", response_model=RenderResponse)
def render_video(project_id: str):
    project = load_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    try:
        video_url = render_project(project)
    except RuntimeError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Render failed: {e}") from e

    project.video_url = video_url
    project.status = "completed"
    save_project(project)
    return RenderResponse(video_url=video_url)


@router.get("/outputs/{filename}")
def serve_output(filename: str):
    path = settings.outputs_dir / filename
    if not path.exists() or not path.is_file():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path, media_type="video/mp4", filename=filename)
