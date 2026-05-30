from fastapi import APIRouter, Depends, HTTPException
import requests
from sqlalchemy.orm import Session

from auth.auth_handler import verify_token
from database import get_db
from models import Project, ProjectAnalysis

from pydantic import BaseModel
from typing import Optional

from schemas import (
    APIResponseSchema,
    AnalysisResponseSchema,
    ProjectCreateSchema,
    AnalysisCreateSchema,
    ProjectResponseSchema,
    ProjectListResponseSchema,
    AnalysisListResponseSchema,
    TaskStartResponseSchema,
    RepositorySummaryResponseSchema,
    TaskStatusSchema
)

from tasks import generate_repo_embeddings
from tasks import analyze_repository_task
from celery.result import AsyncResult
from tasks import app

from qdrant_client.http.models import (
    Filter,
    FieldCondition,
    MatchValue
)

from llm.repo_input import (
    initialize_qdrant,
    QDRANT_COLLECTION
)

import uuid
router = APIRouter(
    prefix="/projects",
    tags=["Projects"]
)



def normalize_github_url(
    github_url: str
):

    github_url = github_url.strip()

    github_url = github_url.lower()

    github_url = github_url.rstrip("/")

    github_url = github_url.replace(
        ".git",
        ""
    )

    return github_url


@router.get(
    "/tasks/{task_id}",
    response_model=TaskStatusSchema
)
def get_task_status(task_id: str):

    task = AsyncResult(task_id, app=app)

    return {
        "task_id": task_id,
        "status": task.status,
        "result": (
            str(task.result)
            if task.failed()
            else task.result
        ) if task.ready() else None
    }


@router.post(
    "/create",
    response_model=APIResponseSchema
)
def create_project(
    project: ProjectCreateSchema,
    payload = Depends(verify_token),
    db: Session = Depends(get_db)
):

    try:

        github_url = normalize_github_url(
            project.github_url
        )



        if not github_url.startswith(
            "https://github.com/"
        ):

            raise HTTPException(
                status_code=400,
                detail="Invalid GitHub URL"
            )
        
        



        parts = github_url.rstrip("/").split("/")

        if len(parts) < 5:

            raise HTTPException(
                status_code=400,
                detail="Invalid repository URL"
            )

        owner = parts[-2]

        repo_name = parts[-1].replace(
            ".git",
            ""
        )



        github_api = (
            f"https://api.github.com/repos/"
            f"{owner}/{repo_name}"
        )

        response = requests.get(
            github_api,
            timeout=10
        )



        if response.status_code == 404:

            raise HTTPException(
                status_code=404,
                detail="Repository not found"
            )



        if response.status_code != 200:

            raise HTTPException(
                status_code=400,
                detail="GitHub API error"
            )

        repo_data = response.json()



        if repo_data.get("private"):

            raise HTTPException(
                status_code=403,
                detail="Private repositories are not allowed"
            )



        if repo_data.get("archived"):

            raise HTTPException(
                status_code=400,
                detail="Archived repositories not allowed"
            )
        user_id = uuid.UUID(payload["user_id"])

        existing_project = db.query(Project).filter(
            Project.github_url == github_url,
            Project.owner_id == user_id
        ).first()

        if existing_project:

            raise HTTPException(
                status_code=400,
                detail="Project already exists"
            )

        
        
        


        new_project = Project(
            project_name=project.project_name,
            github_url=github_url,
            owner_id=user_id
        )

        db.add(new_project)

        db.commit()

        db.refresh(new_project)

        embedding_task = generate_repo_embeddings.delay(
            github_url,
            str(new_project.pid),
            str(user_id)
        )

        return {
            "status": "success",
            "message": "Project created successfully",
            "data": {
                "project_id": str(new_project.pid),
                "embedding_task_id": embedding_task.id
            }
        }

    except HTTPException as e:

        raise e

    except requests.exceptions.RequestException:

        raise HTTPException(
            status_code=500,
            detail="GitHub API request failed"
        )

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )



@router.get("/", response_model=ProjectListResponseSchema)
def get_all_projects(
    payload = Depends(verify_token),
    db: Session = Depends(get_db)
):

    try:

        user_id = uuid.UUID(payload["user_id"])

        projects = db.query(Project).filter(Project.owner_id == user_id).all()

        return {
            "projects": projects
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )



@router.get("/{project_id}", response_model=ProjectResponseSchema)
def get_project(
    project_id: str,
    payload = Depends(verify_token),
    db: Session = Depends(get_db)
):

    try:

        user_id = uuid.UUID(payload["user_id"])

        project = db.query(Project).filter(
            Project.pid == project_id,
            Project.owner_id == user_id
        ).first()

        if not project:
            raise HTTPException(
                status_code=404,
                detail="Project not found"
            )

        return project

    except HTTPException as e:
        raise e

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )



@router.delete(
    "/{project_id}",
    response_model=APIResponseSchema
)
def delete_project(
    project_id: str,
    payload = Depends(verify_token),
    db: Session = Depends(get_db)
):

    try:
        qdrant = initialize_qdrant()

        user_id = uuid.UUID(payload["user_id"])

        project = db.query(Project).filter(
            Project.pid == project_id,
            Project.owner_id == user_id
        ).first()

        if not project:
            raise HTTPException(
                status_code=404,
                detail="Project not found"
            )
        qdrant.delete(
            collection_name=QDRANT_COLLECTION,

            points_selector=Filter(
                must=[
                    FieldCondition(
                        key="project_id",
                        match=MatchValue(
                            value=str(project.pid)
                        )
                    )
                ]
            )
        )

        db.query(ProjectAnalysis).filter(
            ProjectAnalysis.project_id == project.pid
        ).delete()

        db.delete(project)

        db.commit()

        return {
            "status": "success",
            "message": "Project deleted successfully",
            "data": None
        }

    except HTTPException as e:
        raise e

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )



@router.put(
    "/{project_id}",
    response_model=APIResponseSchema
)
def update_project(
    project_id: str,
    updated_project: ProjectCreateSchema,
    payload = Depends(verify_token),
    db: Session = Depends(get_db)
):

    try:
        qdrant = initialize_qdrant()

        github_url = normalize_github_url(
            updated_project.github_url
        )

        if not github_url.startswith(
            "https://github.com/"
        ):

            raise HTTPException(
                status_code=400,
                detail="Invalid GitHub URL"
            )

        parts = github_url.rstrip("/").split("/")

        if len(parts) < 5:

            raise HTTPException(
                status_code=400,
                detail="Invalid repository URL"
            )

        owner = parts[-2]

        repo_name = parts[-1].replace(
            ".git",
            ""
        )

        github_api = (
            f"https://api.github.com/repos/"
            f"{owner}/{repo_name}"
        )

        response = requests.get(
            github_api,
            timeout=10
        )

        if response.status_code == 404:

            raise HTTPException(
                status_code=404,
                detail="Repository not found"
            )

        if response.status_code != 200:

            raise HTTPException(
                status_code=400,
                detail="GitHub API error"
            )

        repo_data = response.json()

        if repo_data.get("private"):

            raise HTTPException(
                status_code=403,
                detail="Private repositories are not allowed"
            )

        if repo_data.get("archived"):

            raise HTTPException(
                status_code=400,
                detail="Archived repositories not allowed"
            )

        user_id = uuid.UUID(payload["user_id"])

        project = db.query(Project).filter(
            Project.pid == project_id,
            Project.owner_id == user_id
        ).first()

        if not project:
            raise HTTPException(
                status_code=404,
                detail="Project not found"
            )
        existing_project = db.query(Project).filter(
            Project.github_url == github_url,
            Project.owner_id == user_id,
            Project.pid != project.pid
        ).first()

        if existing_project:

            raise HTTPException(
                status_code=400,
                detail="Project with this repository already exists"
            )

        
        qdrant.delete(
            collection_name=QDRANT_COLLECTION,

            points_selector=Filter(
                must=[
                    FieldCondition(
                        key="project_id",
                        match=MatchValue(
                            value=str(project.pid)
                        )
                    )
                ]
            )
        )
        db.query(ProjectAnalysis).filter(
            ProjectAnalysis.project_id == project.pid
        ).delete()
        project.repo_summary = None
        project.project_name = updated_project.project_name
        project.github_url = github_url

        db.commit()

        db.refresh(project)

        embedding_task = generate_repo_embeddings.delay(
            github_url,
            str(project.pid),
            str(user_id)
        )

        return {
            "status": "success",
            "message": "Project updated successfully",
            "data": {
                "embedding_task_id": embedding_task.id
            }
        }
    except HTTPException as e:
        raise e

    except requests.exceptions.RequestException:

        raise HTTPException(
            status_code=500,
            detail="GitHub API request failed"
        )

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )



@router.post("/{project_id}/analysis", response_model=TaskStartResponseSchema)
def create_project_analysis(
    project_id: str,
    user_query:str,
    payload = Depends(verify_token),
    db: Session = Depends(get_db),
   
):

    try:

        user_id = uuid.UUID(payload["user_id"])

        project = db.query(Project).filter(
            Project.pid == project_id,
            Project.owner_id == user_id
        ).first()

        if not project:
            raise HTTPException(
                status_code=404,
                detail="Project not found"
            )

        github_url = project.github_url

        task = analyze_repository_task.delay(
            user_query=user_query,
            repo_url=github_url,
            project_id=str(project.pid),
            owner_id=str(user_id)
        )
        return {
            "message": "Analysis started",
            "task_id": task.id
        }



    except HTTPException as e:
        raise e

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )



@router.get("/{project_id}/analysis", response_model=AnalysisListResponseSchema)
def get_project_analyses(
    project_id: str,
    payload = Depends(verify_token),
    db: Session = Depends(get_db)
):

    try:

        user_id = uuid.UUID(payload["user_id"])

        project = db.query(Project).filter(
            Project.pid == project_id,
            Project.owner_id == user_id
        ).first()

        if not project:
            raise HTTPException(
                status_code=404,
                detail="Project not found"
            )

        analyses = db.query(ProjectAnalysis).filter(
            ProjectAnalysis.project_id == project.pid
        ).all()

        return {
            "analyses": analyses
        }

    except HTTPException as e:
        raise e

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )




@router.get("/{project_id}/analysis/{analysis_id}", response_model=AnalysisResponseSchema)
def get_single_analysis(
    project_id: str,
    analysis_id: str,
    payload = Depends(verify_token),
    db: Session = Depends(get_db)
):

    try:

        user_id = uuid.UUID(payload["user_id"])

        project = db.query(Project).filter(
            Project.pid == project_id,
            Project.owner_id == user_id
        ).first()

        if not project:
            raise HTTPException(
                status_code=404,
                detail="Project not found"
            )

        analysis = db.query(ProjectAnalysis).filter(
            ProjectAnalysis.analysis_id == analysis_id,
            ProjectAnalysis.project_id == project.pid
        ).first()

        if not analysis:
            raise HTTPException(
                status_code=404,
                detail="Analysis not found"
            )

        return analysis

    except HTTPException as e:
        raise e

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    
@router.delete(
    "/{project_id}/analysis/{analysis_id}"
)
def delete_analysis(
    project_id: str,
    analysis_id: str,
    payload=Depends(verify_token),
    db: Session = Depends(get_db)
):
    user_id = uuid.UUID(
        payload["user_id"]
    )

    project = db.query(Project).filter(
        Project.pid == project_id,
        Project.owner_id == user_id
    ).first()

    if not project:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    analysis = db.query(
        ProjectAnalysis
    ).filter(
        ProjectAnalysis.analysis_id
        == analysis_id,
        ProjectAnalysis.project_id
        == project.pid
    ).first()

    if not analysis:
        raise HTTPException(
            status_code=404,
            detail="Analysis not found"
        )

    db.delete(analysis)

    db.commit()

    return {
        "message":
        "Analysis deleted"
    }