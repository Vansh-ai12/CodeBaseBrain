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

_embedding_model = None

def get_embedding_model():

    global _embedding_model

    if _embedding_model is None:

        _embedding_model = SentenceTransformer(
            EMBEDDING_MODEL
        )

    return _embedding_model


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


