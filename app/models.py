"""Model: the Student entity (plain data, no database code)."""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Student:
    student_no: str
    first_name: str
    last_name: str
    email: str
    course: str
    year_level: int
    id: Optional[int] = None

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"
