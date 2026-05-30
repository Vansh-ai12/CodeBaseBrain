from sqlalchemy import Column, ForeignKey, String, Text, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from database import Base

import uuid

from sqlalchemy import UniqueConstraint


class User(Base):

    __tablename__ = "users"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    username = Column(
        String,
        nullable=False
    )

    email = Column(
        String,
        unique=True,
        nullable=False
    )

    hashed_password = Column(
        String(255),
        nullable=False
    )

    projects = relationship(
        "Project",
        back_populates="owner"
    )
    analysis_count = Column(
        Integer,
        default=0
    )


class Project(Base):

    __tablename__ = "projects"

    pid = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    project_name = Column(String)

    github_url = Column(
        String,
        nullable=False
    )

    owner_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id")
    )

    owner = relationship(
        "User",
        back_populates="projects"
    )

    analyses = relationship(
        "ProjectAnalysis",
        back_populates="project"
    )
    repo_summary = Column(Text)

    __table_args__ = (
        UniqueConstraint(
            "github_url",
            "owner_id",
            name="unique_user_repo"
        ),
    )


class ProjectAnalysis(Base):

    __tablename__ = "project_analyses"

    analysis_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    project_id = Column(
        UUID(as_uuid=True),
        ForeignKey("projects.pid")
    )

    section_detected = Column(String)

    ai_summary = Column(Text)

    architecture_explanation = Column(Text)

    dependency_mapping = Column(Text)

    authentication_flow = Column(Text)

    module_summary = Column(Text)


    project = relationship(
        "Project",
        back_populates="analyses"
    )


