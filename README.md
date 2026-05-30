# 🧠 CodeBase Brain

CodeBase Brain is an AI-powered repository analysis platform that helps developers quickly understand unfamiliar codebases.

Simply provide a GitHub repository URL and the system will:

- Clone and analyze the repository
- Generate a repository-wide architecture summary
- Create vector embeddings from source code
- Store embeddings in Qdrant Vector Database
- Enable semantic code search
- Answer repository-related questions using AI

---

# Features

## Repository Analysis

The system automatically analyzes repositories and generates:

- Project Purpose
- Architecture Overview
- Backend / Frontend Flow
- Authentication Details
- Dependencies
- Important Modules

### Dashboard

<img width="1903" height="911" alt="Screenshot 2026-05-30 112249" src="https://github.com/user-attachments/assets/c85a9b67-3b1e-4e44-bf40-7b1b7b57512f" />


---

## Repository Summary

After indexing, CodeBase Brain generates a high-level repository-wide summary that helps developers understand the project structure quickly.

<img width="1907" height="908" alt="Screenshot 2026-05-30 112347" src="https://github.com/user-attachments/assets/9a13c2f0-8747-48c1-b6fb-6a56b25a87b7" />


---

## AI-Powered Analysis

Users can ask natural language questions about the repository.

Examples:

```text
How does authentication work?
```

```text
Which dependencies are used for JWT authentication?
```

```text
Explain the architecture of this repository.
```

The system retrieves relevant code context and generates accurate answers using AI.

<img width="1919" height="910" alt="Screenshot 2026-05-30 112411" src="https://github.com/user-attachments/assets/f1fd209e-8b11-4231-876f-29f6668d914e" />


---

# Architecture

## Repository Indexing Pipeline

When a repository is added:

1. Repository is cloned from GitHub
2. Files are filtered
3. Source code is split into chunks
4. Chunks are converted into embeddings
5. Embeddings are stored in Qdrant

### Indexing Architecture

<img width="1675" height="1147" alt="Architecture" src="https://github.com/user-attachments/assets/5da76dc1-e4f9-4bbf-97f3-8e31d2225555" />


---

## Question Answering Pipeline

When a user asks a question:

1. User query is converted into embeddings
2. Similar code chunks are retrieved from Qdrant
3. Relevant context is constructed
4. Context is sent to the LLM
5. AI generates the final answer

### Retrieval Architecture

<img width="2164" height="1496" alt="Architecture_Continued" src="https://github.com/user-attachments/assets/349a9bb2-3c98-46eb-9354-333b349af718" />


---

# Technology Stack

## Frontend

- Next.js
- React
- CSS

## Backend

- FastAPI
- Celery
- Redis

## AI Layer

- OpenAI
- Embeddings
- RAG (Retrieval Augmented Generation)

## Vector Database

- Qdrant

## Repository Processing

- GitPython
- Recursive Code Chunking

---

# Workflow

```text
GitHub Repository
        ↓
Repository Analysis
        ↓
Code Chunking
        ↓
Embeddings Generation
        ↓
Qdrant Storage
        ↓
Semantic Search
        ↓
LLM
        ↓
AI Generated Answers
```

---

# Future Improvements

- Dependency Graph Visualization
- Interactive Architecture Diagrams
- Multi-Repository Support
- Repository Comparison
- Team Collaboration Features
- Change Tracking Between Commits
- Faster Analysis generation
- More Semantic retrieval
- Optimization of file to loop out useful files

---

# Motivation

Developers often spend significant time understanding unfamiliar repositories.

CodeBase Brain combines repository analysis, semantic search, vector databases, and large language models to reduce onboarding time and provide instant insights into complex codebases.
