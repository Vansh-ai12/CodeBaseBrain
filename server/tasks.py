from celery import Celery

from llm.index import analyze_repository

from qdrant_client.models import PointStruct

import hashlib

from models import (
    Project,
    ProjectAnalysis,
    User
)

from database import SessionLocal

import os
import uuid
import shutil
import tempfile

from git import Repo



from llm.repo_input import IGNORE_DIRS , ALLOWED_EXTENSIONS , read_file , chunk_text , QDRANT_COLLECTION, initialize_qdrant,  get_embedding_model

from llm.repo_summary import (
    summarize_file,
    generate_repository_summary
)

MAX_SUMMARY_FILES = 5


app = Celery(
    'tasks',

    broker='redis://localhost:6379/0',

    backend='redis://localhost:6379/0'
)


@app.task(
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3}
)
def analyze_repository_task(
    user_query: str,
    repo_url: str,
    project_id: str,
    owner_id: str
):

    db = SessionLocal()

    try:
        

        analysis_result = analyze_repository(
            user_query=user_query,
            repo_url=repo_url,
            project_id=project_id
        )

        if analysis_result.get("type") == "repository_summary":

            user = db.query(User).filter(
                User.id == uuid.UUID(owner_id)
            ).first()

            if user:

                user.analysis_count += 1

                db.commit()

            return {
                "type": "repository_summary",
                "summary": analysis_result["summary"]
            }

        project = db.query(Project).filter(
            Project.pid == project_id,
            Project.owner_id == uuid.UUID(owner_id)
        ).first()

        if not project:

            raise Exception("Project not found")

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

        user = db.query(User).filter(
            User.id == uuid.UUID(owner_id)
        ).first()

        if user:

            user.analysis_count += 1

            db.commit()

        return {
            "status": "success",
            "analysis_id": str(
                new_analysis.analysis_id
            )
        }

    except Exception as e:

        db.rollback()

        raise e

    finally:

        db.close()



@app.task(
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3}
)
def generate_repo_embeddings(
    repo_url: str,
    project_id: str,
    owner_id: str,
    BATCH_SIZE=100
):


    temp_dir = tempfile.mkdtemp()

    try:


        Repo.clone_from(
            repo_url,
            temp_dir
        )

        points = []
        total_chunks = 0
        file_summaries = []
        embedding_model = get_embedding_model()
        processed_summary_files = 0
        qdrant = initialize_qdrant()

        for root, dirs, files in os.walk(temp_dir):

            # Ignore heavy dirs
            dirs[:] = [
                d for d in dirs
                if d not in IGNORE_DIRS
            ]

            for file in files:

                file_ext = os.path.splitext(file)[1]

                if (
                    file_ext
                    not in ALLOWED_EXTENSIONS
                ):

                    continue

                file_path = os.path.join(
                    root,
                    file
                )

                content = read_file(
                    file_path
                )

                if not content:

                    continue

                try:

                    if processed_summary_files < MAX_SUMMARY_FILES:

                        relative_path = os.path.relpath(
                            file_path,
                            temp_dir
                        )

                        summary = summarize_file(
                            relative_path=relative_path,
                            content=content
                        )

                        file_summaries.append(summary)
                        processed_summary_files += 1

                except Exception as e:

                    print(
                        f"Summary generation failed: {str(e)}"
                    )


                chunks = chunk_text(content)
                if len(chunks) > 50:
                    chunks = chunks[:50]

                for idx, chunk in enumerate(chunks):

                    embedding = embedding_model.encode(
                        chunk
                    ).tolist()

                    relative_path = os.path.relpath(
                        file_path,
                        temp_dir
                    )

                    hash_input = (
                        f"{project_id}"
                        f"{relative_path}"
                        f"{idx}"
                        f"{chunk}"
                    )

                    chunk_hash = hashlib.sha256(
                        hash_input.encode("utf-8")
                    ).hexdigest()

                    # Deterministically generate a valid UUID v5 for the point ID to comply with Qdrant requirements
                    chunk_uuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, hash_input))

                    point = PointStruct(
                        id=chunk_uuid,

                        vector=embedding,

                        payload={
                            "repo_url": repo_url,
                            "project_id": project_id,
                            "owner_id": owner_id,
                            "file_path": relative_path,
                            "file_name": file,
                            "file_extension": file_ext,
                            "chunk_index": idx,
                            "content": chunk,
                            "chunk_hash": chunk_hash
                        }
                    )

                    points.append(point)

                    total_chunks += 1

                    if len(points) >= BATCH_SIZE:

                        qdrant.upsert(
                            collection_name=QDRANT_COLLECTION,
                            points=points
                        )

                        points.clear()



        if points:
            qdrant.upsert(
                collection_name=QDRANT_COLLECTION,
                points=points
            )
            
        repo_summary = generate_repository_summary(
            file_summaries
        )

        db = SessionLocal()

        project = db.query(Project).filter(
            Project.pid == project_id
        ).first()

        if project:

            project.repo_summary = repo_summary

            db.commit()

        db.close()
                


        return {
            "status": "success",
            "total_chunks": total_chunks,
            "repo_url": repo_url
        }

    except Exception as e:

        raise e

    finally:

        shutil.rmtree(
            temp_dir,
            ignore_errors=True
        )


