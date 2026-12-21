-- Runs only the first time the database volume is created.
CREATE TABLE IF NOT EXISTS students (
    id          SERIAL PRIMARY KEY,
    student_no  VARCHAR(20)  NOT NULL UNIQUE,
    first_name  VARCHAR(60)  NOT NULL,
    last_name   VARCHAR(60)  NOT NULL,
    email       VARCHAR(120) NOT NULL UNIQUE,
    course      VARCHAR(20)  NOT NULL,
    year_level  SMALLINT     NOT NULL CHECK (year_level BETWEEN 1 AND 4),
    created_at  TIMESTAMP    NOT NULL DEFAULT NOW()
);

INSERT INTO students (student_no, first_name, last_name, email, course, year_level) VALUES
  ('2026-00001', 'Juan',  'Dela Cruz', 'juan.delacruz@example.edu', 'BSIT', 3),
  ('2026-00002', 'Maria', 'Santos',    'maria.santos@example.edu',  'BSCS', 2),
  ('2026-00003', 'Jose',  'Reyes',     'jose.reyes@example.edu',    'BSIS', 4);
