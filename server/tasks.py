from celery import Celery

from llm.index import analyse_repository

from models import (
    Project,
    ProjectAnalysis
)

from database import SessionLocal


app = Celery(
    'tasks',

    broker='redis://localhost:6379/0',

    backend='redis://localhost:6379/0'
)


@app.task
def analyse_repository_task(
    user_query: str,
    repo_url: str,
    project_id: str,
    owner_id: str
):

    db = SessionLocal()

    try:

        analysis_result = analyse_repository(
            user_query=user_query,
            repo_url=repo_url
        )

        project = db.query(Project).filter(
            Project.pid == project_id,
            Project.owner_id == owner_id
        ).first()

        if not project:

            return {
                "status": "error",
                "message": "Project not found"
            }

        new_analysis = ProjectAnalysis(
            project_id=project.pid,

            section_detected=analysis_result.get(
                "section_detected"
            ),

            ai_summary=analysis_result.get(
                "ai_summary"
            ),

            architecture_explanation=analysis_result.get(
                "architecture_explanation"
            ),

            dependency_mapping=analysis_result.get(
                "dependency_mapping"
            ),

            authentication_flow=analysis_result.get(
                "authentication_flow"
            ),

            module_summary=analysis_result.get(
                "module_summary"
            )
        )

        db.add(new_analysis)

        db.commit()

        db.refresh(new_analysis)

        return {
            "status": "success",
            "analysis_id": str(
                new_analysis.analysis_id
            )
        }

    except Exception as e:

        db.rollback()

        return {
            "status": "error",
            "message": str(e)
        }

    finally:

        db.close()