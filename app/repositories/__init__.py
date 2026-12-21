from .student_repository import (
    StudentRepository,
    PostgresStudentRepository,
    InMemoryStudentRepository,
)

__all__ = ["StudentRepository", "PostgresStudentRepository", "InMemoryStudentRepository"]
