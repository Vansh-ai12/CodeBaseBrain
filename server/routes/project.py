from fastapi import APIRouter, Depends, HTTPException
import requests
from sqlalchemy.orm import Session

from auth.auth_handler import verify_token
from database import get_db
from models import Project, ProjectAnalysis

from pydantic import BaseModel
from typing import Optional

from schemas import ProjectCreateSchema,AnalysisCreateSchema

router = APIRouter(
    prefix="/projects",
    tags=["Projects"]
)



@router.post("/create")
def create_project(
    project: ProjectCreateSchema,
    payload = Depends(verify_token),
    db: Session = Depends(get_db)
):

    try:

        github_url = project.github_url.strip()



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


        new_project = Project(
            project_name=project.project_name,
            github_url=github_url,
            owner_id=payload["user_id"]
        )

        db.add(new_project)

        db.commit()

        db.refresh(new_project)

        return {
            "message": "Project created successfully",
            "project_id": str(new_project.pid)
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



@router.get("/")
def get_all_projects(
    payload = Depends(verify_token),
    db: Session = Depends(get_db)
):

    try:

        projects = db.query(Project).filter(
            Project.owner_id == payload["user_id"]
        ).all()

        return {
            "projects": projects
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )



@router.get("/{project_id}")
def get_project(
    project_id: str,
    payload = Depends(verify_token),
    db: Session = Depends(get_db)
):

    try:

        project = db.query(Project).filter(
            Project.pid == project_id,
            Project.owner_id == payload["user_id"]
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



@router.delete("/{project_id}")
def delete_project(
    project_id: str,
    payload = Depends(verify_token),
    db: Session = Depends(get_db)
):

    try:

        project = db.query(Project).filter(
            Project.pid == project_id,
            Project.owner_id == payload["user_id"]
        ).first()

        if not project:
            raise HTTPException(
                status_code=404,
                detail="Project not found"
            )

        db.delete(project)

        db.commit()

        return {
            "message": "Project deleted successfully"
        }

    except HTTPException as e:
        raise e

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )



@router.put("/{project_id}")
def update_project(
    project_id: str,
    updated_project: ProjectCreateSchema,
    payload = Depends(verify_token),
    db: Session = Depends(get_db)
):

    try:

        project = db.query(Project).filter(
            Project.pid == project_id,
            Project.owner_id == payload["user_id"]
        ).first()

        if not project:
            raise HTTPException(
                status_code=404,
                detail="Project not found"
            )

        project.project_name = updated_project.project_name
        project.github_url = updated_project.github_url

        db.commit()

        db.refresh(project)

        return {
            "message": "Project updated successfully"
        }

    except HTTPException as e:
        raise e

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )



@router.post("/{project_id}/analysis")
def create_project_analysis(
    project_id: str,
    analysis: AnalysisCreateSchema,
    payload = Depends(verify_token),
    db: Session = Depends(get_db)
):

    try:

        project = db.query(Project).filter(
            Project.pid == project_id,
            Project.owner_id == payload["user_id"]
        ).first()

        if not project:
            raise HTTPException(
                status_code=404,
                detail="Project not found"
            )

        # ============================================
        # PLACE FOR YOUR AI LOGIC
        # ============================================
        #
        # Here later you can:
        #
        # - clone GitHub repo
        # - chunk files
        # - generate embeddings
        # - run LLM analysis
        # - generate summaries
        # - dependency graphs
        # - architecture explanations
        #
        # ============================================

        new_analysis = ProjectAnalysis(
            project_id=project.pid,
            section_detected=analysis.section_detected,
            ai_summary=analysis.ai_summary,
            architecture_explanation=analysis.architecture_explanation,
            dependency_mapping=analysis.dependency_mapping,
            authentication_flow=analysis.authentication_flow,
            module_summary=analysis.module_summary
        )

        db.add(new_analysis)

        db.commit()

        db.refresh(new_analysis)

        return {
            "message": "Analysis stored successfully",
            "analysis_id": str(new_analysis.analysis_id)
        }

    except HTTPException as e:
        raise e

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )



@router.get("/{project_id}/analysis")
def get_project_analyses(
    project_id: str,
    payload = Depends(verify_token),
    db: Session = Depends(get_db)
):

    try:

        project = db.query(Project).filter(
            Project.pid == project_id,
            Project.owner_id == payload["user_id"]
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




@router.get("/{project_id}/analysis/{analysis_id}")
def get_single_analysis(
    project_id: str,
    analysis_id: str,
    payload = Depends(verify_token),
    db: Session = Depends(get_db)
):

    try:

        project = db.query(Project).filter(
            Project.pid == project_id,
            Project.owner_id == payload["user_id"]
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