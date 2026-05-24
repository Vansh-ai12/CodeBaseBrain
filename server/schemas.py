from pydantic import BaseModel
from typing import Optional

class UserSchema(BaseModel):
    username: str
    emailId: str
    password:str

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
