"""
REPOSITORY PATTERN
==================
All data-access code for students lives here. The web routes (app.py) never
write SQL; they only call methods such as `repo.add(student)` or `repo.get(id)`.

- StudentRepository          -> the abstract interface (the "contract")
- PostgresStudentRepository  -> real implementation using PostgreSQL
- InMemoryStudentRepository  -> alternative implementation (used for tests /
                                running without a database)

Because app.py depends only on the interface, we can swap the storage
(PostgreSQL, MySQL, in-memory, ...) without touching any route code.
"""
from abc import ABC, abstractmethod
from typing import List, Optional

import psycopg2
import psycopg2.extras

from models import Student


class StudentRepository(ABC):
    """Interface: what any student data store must be able to do."""

    @abstractmethod
    def get_all(self, search: str = "") -> List[Student]: ...

    @abstractmethod
    def get(self, student_id: int) -> Optional[Student]: ...

    @abstractmethod
    def add(self, student: Student) -> Student: ...

    @abstractmethod
    def update(self, student: Student) -> None: ...

    @abstractmethod
    def delete(self, student_id: int) -> None: ...

    @abstractmethod
    def count(self) -> int: ...


class PostgresStudentRepository(StudentRepository):
    """Concrete repository that stores students in PostgreSQL."""

    COLUMNS = "id, student_no, first_name, last_name, email, course, year_level"

    def __init__(self, dsn: str):
        self.dsn = dsn

    def _connect(self):
        return psycopg2.connect(self.dsn)

    @staticmethod
    def _to_student(row) -> Student:
        return Student(
            id=row["id"],
            student_no=row["student_no"],
            first_name=row["first_name"],
            last_name=row["last_name"],
            email=row["email"],
            course=row["course"],
            year_level=row["year_level"],
        )

    def get_all(self, search: str = "") -> List[Student]:
        sql = f"SELECT {self.COLUMNS} FROM students"
        params = ()
        if search:
            sql += (" WHERE student_no ILIKE %s OR first_name ILIKE %s"
                    " OR last_name ILIKE %s OR course ILIKE %s")
            like = f"%{search}%"
            params = (like, like, like, like)
        sql += " ORDER BY last_name, first_name"
        with self._connect() as conn, conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(sql, params)
            return [self._to_student(r) for r in cur.fetchall()]

    def get(self, student_id: int) -> Optional[Student]:
        with self._connect() as conn, conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(f"SELECT {self.COLUMNS} FROM students WHERE id = %s", (student_id,))
            row = cur.fetchone()
            return self._to_student(row) if row else None

    def add(self, student: Student) -> Student:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                """INSERT INTO students (student_no, first_name, last_name, email, course, year_level)
                   VALUES (%s, %s, %s, %s, %s, %s) RETURNING id""",
                (student.student_no, student.first_name, student.last_name,
                 student.email, student.course, student.year_level),
            )
            student.id = cur.fetchone()[0]
            return student

    def update(self, student: Student) -> None:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                """UPDATE students SET student_no=%s, first_name=%s, last_name=%s,
                   email=%s, course=%s, year_level=%s WHERE id=%s""",
                (student.student_no, student.first_name, student.last_name,
                 student.email, student.course, student.year_level, student.id),
            )

    def delete(self, student_id: int) -> None:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute("DELETE FROM students WHERE id = %s", (student_id,))

    def count(self) -> int:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM students")
            return cur.fetchone()[0]


class InMemoryStudentRepository(StudentRepository):
    """Same interface, stores data in a Python dict. No database needed."""

    def __init__(self):
        self._data = {}
        self._next_id = 1

    def get_all(self, search: str = "") -> List[Student]:
        items = list(self._data.values())
        if search:
            s = search.lower()
            items = [x for x in items if s in f"{x.student_no} {x.full_name} {x.course}".lower()]
        return sorted(items, key=lambda x: (x.last_name, x.first_name))

    def get(self, student_id: int) -> Optional[Student]:
        return self._data.get(student_id)

    def add(self, student: Student) -> Student:
        student.id = self._next_id
        self._next_id += 1
        self._data[student.id] = student
        return student

    def update(self, student: Student) -> None:
        self._data[student.id] = student

    def delete(self, student_id: int) -> None:
        self._data.pop(student_id, None)

    def count(self) -> int:
        return len(self._data)
