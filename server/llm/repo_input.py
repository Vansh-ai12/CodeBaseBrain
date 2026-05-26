import os
import uuid
import shutil
import tempfile

from git import Repo

from sentence_transformers import SentenceTransformer

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct
)




QDRANT_COLLECTION = "repo_chunks"

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

IGNORE_DIRS = {
    ".git",
    "node_modules",
    "venv",
    "__pycache__",
    "dist",
    "build",
    ".next",

}

ALLOWED_EXTENSIONS = {
    ".py",
    ".js",
    ".ts",
    ".tsx",
    ".jsx",
    ".java",
    ".cpp",
    ".go",
    ".rs",
    ".json",
    ".yaml",
    ".yml",
    ".md",
    ".env"
}

CHUNK_SIZE = 800



def initialize_qdrant():

    qdrant = QdrantClient(
        host="localhost",
        port=6333
    )

    existing_collections = [
        collection.name
        for collection in
        qdrant.get_collections().collections
    ]

    if QDRANT_COLLECTION not in existing_collections:

        qdrant.create_collection(
            collection_name=QDRANT_COLLECTION,
            vectors_config=VectorParams(
                size=384,
                distance=Distance.COSINE
            )
        )

    return qdrant


qdrant = initialize_qdrant()

embedding_model = SentenceTransformer(
    EMBEDDING_MODEL
)


def chunk_text(
    text: str,
    chunk_size: int = CHUNK_SIZE
):

    chunks = []

    for i in range(
        0,
        len(text),
        chunk_size
    ):

        chunk = text[i:i + chunk_size]

        chunks.append(chunk)

    return chunks


def read_file(file_path: str):

    try:

        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as file:

            return file.read()

    except:

        return None



def generate_repo_embeddings(url: str, BATCH_SIZE = 100):


    temp_dir = tempfile.mkdtemp()

    try:


        Repo.clone_from(
            url,
            temp_dir
        )

        points = []
        total_chunks = 0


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


                chunks = chunk_text(content)

                embeddings = embedding_model.encode(
                    chunks
                ).tolist()

                for idx, (chunk, embedding) in enumerate(
                    zip(chunks, embeddings)
                ):

                    relative_path = os.path.relpath(
                        file_path,
                        temp_dir
                    )

                    point = PointStruct(
                        id=str(uuid.uuid4()),

                        vector=embedding,

                        payload={
                            "repo_url": url,
                            "file_path": relative_path,
                            "file_name": file,
                            "file_extension": file_ext,
                            "chunk_index": idx,
                            "content": chunk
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

        return {
            "status": "success",
            "total_chunks": total_chunks,
            "repo_url": url
        }

    except Exception as e:

        return {
            "status": "error",
            "message": str(e)
        }

    finally:

        shutil.rmtree(
            temp_dir,
            ignore_errors=True
        )



if __name__ == "__main__":

    result = generate_repo_embeddings(
        "https://github.com/Vansh-ai12/Montessa-Personal-Finance-Tracker-"
    )

    print(result)