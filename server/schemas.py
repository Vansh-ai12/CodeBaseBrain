from pydantic import BaseModel
from typing import Optional,Any
from uuid import UUID



class UserSchema(BaseModel):
    username: str
    email: str
    password: str


class UserLoginSchema(BaseModel):
    email: str
    password: str

class ProjectCreateSchema(BaseModel):
    project_name: str
    github_url: str


class AnalysisCreateSchema(BaseModel):
    section_detected: Optional[str] = None
    ai_summary: Optional[str] = None
    architecture_explanation: Optional[str] = None
    dependency_mapping: Optional[str] = None
    authentication_flow: Optional[str] = None
    module_summary: Optional[str] = None


class ProjectResponseSchema(BaseModel):

    pid: UUID

    project_name: str

    github_url: str

    owner_id: UUID

    repo_summary: Optional[str] = None

    class Config:
        from_attributes = True


class AnalysisResponseSchema(BaseModel):

    analysis_id: UUID

    project_id: UUID

    section_detected: Optional[str] = None

    ai_summary: Optional[str] = None

    architecture_explanation: Optional[str] = None

    dependency_mapping: Optional[str] = None

    authentication_flow: Optional[str] = None

    module_summary: Optional[str] = None

    class Config:
        from_attributes = True


class APIResponseSchema(BaseModel):

    status: str

    message: str

    data: Optional[dict] = None


class TaskStatusSchema(BaseModel):

    task_id: str

    status: str

    result: Optional[Any] = None


class ProjectListResponseSchema(BaseModel):

    projects: list[ProjectResponseSchema]



class AnalysisListResponseSchema(BaseModel):

    analyses: list[AnalysisResponseSchema]


class TaskStartResponseSchema(BaseModel):

    message: str

    task_id: str


class RepositorySummaryResponseSchema(BaseModel):

    type: str

    summary: str
