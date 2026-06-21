from pydantic import BaseModel, Field


class ImageTransform(BaseModel):
    x: float = 0
    y: float = 0
    scale: float = 1.0
    opacity: float = 1.0


class Scene(BaseModel):
    id: str
    start_time_sec: float = Field(alias="startTimeSec")
    end_time_sec: float = Field(alias="endTimeSec")
    subtitle: str
    tts_text: str = Field(alias="ttsText")
    image_prompt: str = Field(alias="imagePrompt")
    image_search_query: str | None = Field(default=None, alias="imageSearchQuery")
    image_url: str | None = Field(default=None, alias="imageUrl")
    image_transform: ImageTransform = Field(
        default_factory=ImageTransform, alias="imageTransform"
    )

    model_config = {"populate_by_name": True}


class HallucinationCheck(BaseModel):
    claims_verified: bool = Field(default=False, alias="claimsVerified")
    notes: str = ""

    model_config = {"populate_by_name": True}


class ProjectMetadata(BaseModel):
    language: str = "ko"
    tone: str = "informative"
    hallucination_check: HallucinationCheck = Field(
        default_factory=HallucinationCheck, alias="hallucinationCheck"
    )

    model_config = {"populate_by_name": True}


class ProjectScript(BaseModel):
    title: str
    aspect_ratio: str = Field(default="9:16", alias="aspectRatio")
    total_duration_sec: float = Field(alias="totalDurationSec")
    max_scenes: int = Field(default=5, alias="maxScenes")
    scenes: list[Scene]
    metadata: ProjectMetadata = Field(default_factory=ProjectMetadata)

    model_config = {"populate_by_name": True}


class Project(BaseModel):
    id: str
    topic: str
    script: ProjectScript
    video_url: str | None = None
    status: str = "draft"


class PatchProjectResponse(BaseModel):
    project: Project
    saved_to: str


class GenerateRequest(BaseModel):
    topic: str = Field(..., min_length=1, max_length=500)


class PatchProjectRequest(BaseModel):
    scenes: list[Scene]


class GenerateResponse(BaseModel):
    project_id: str
    script: ProjectScript


class RenderResponse(BaseModel):
    video_url: str
    status: str = "completed"
