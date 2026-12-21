# Student Information System (Dockerized)

IT 120 – Integrative Programming and Technologies 2, Final Project.

A web app for managing student records (add, view, search, edit, delete),
built with **Flask** and **PostgreSQL**, packaged with **Docker** and run
with **Docker Compose**. It uses the **Repository design pattern**.

```
WEB BROWSER  ->  sis_web (Flask, port 8080:5000)  ->  sis_db (PostgreSQL, port 5432)
                                                        |
                                                   volume: pgdata
```

## Prerequisites

- Docker Desktop (Docker Engine 24+ with Docker Compose v2)
- Git

Check them:

```bash
docker --version
docker compose version
```

## Setup and run

```bash
git clone <your-repo-url>
cd IT120-Student-Info-System

# 1. Create your environment file (holds DB password + secret key, not committed)
cp .env.example .env          # Windows PowerShell: copy .env.example .env
#    then edit .env and set your own POSTGRES_PASSWORD and SECRET_KEY

# 2. Build the image and start both containers
docker compose up --build -d

# 3. Open the app
#    http://localhost:8080
```

Health check (proves the web container can reach the database):
http://localhost:8080/health

## Project structure

```
.
├── app/
│   ├── app.py                         # Flask routes (no SQL here)
│   ├── models.py                      # Student data class
│   ├── repositories/
│   │   └── student_repository.py      # REPOSITORY PATTERN (all data access)
│   ├── templates/                     # HTML pages (Jinja2)
│   └── requirements.txt
├── db/init.sql                        # creates the table + sample data
├── Dockerfile                         # builds the web app image
├── compose.yaml                       # web + db services, volume, network
├── .env.example                       # template for environment variables
└── docs/                              # documentation PDF
```

## Design pattern: Repository

`app/repositories/student_repository.py` defines an abstract
`StudentRepository` interface and two implementations:

| Class | Stores data in |
|---|---|
| `PostgresStudentRepository` | PostgreSQL container (default) |
| `InMemoryStudentRepository` | Python memory (no database) |

The routes in `app.py` only call `repo.get_all()`, `repo.add()`, `repo.update()`,
`repo.delete()`, and never contain SQL. To switch storage, set `STORAGE=memory`
in `.env` and run `docker compose up -d` again; no route code changes.
The page footer shows which repository is active.

## Docker commands for the demo

| Purpose | Command |
|---|---|
| Docker version | `docker --version` |
| Compose version | `docker compose version` |
| Build image only | `docker build -t student-info-system:1.0 .` |
| List images | `docker images` |
| Build + run all services | `docker compose up --build -d` |
| Compose services | `docker compose ps` |
| Running containers | `docker ps` |
| All containers | `docker ps -a` |
| Logs | `docker logs sis_web` / `docker compose logs` |
| Inspect container | `docker inspect sis_web` |
| Show port mapping | `docker port sis_web` |
| Stop a container | `docker stop sis_web` |
| Start a container | `docker start sis_web` |
| Remove a container | `docker rm -f sis_web` |
| List volumes | `docker volume ls` |
| Inspect volume | `docker volume inspect it120-student-info-system_pgdata` |
| Query DB inside container | `docker exec -it sis_db psql -U sis_user -d sis_db -c "SELECT * FROM students;"` |
| Stop everything (keep data) | `docker compose down` |
| Stop + delete data | `docker compose down -v` |

The volume name starts with the project folder name; run `docker volume ls` to see yours.

### Running the image alone (without Compose)

```bash
docker build -t student-info-system:1.0 .
docker run -d --name sis_single -p 8001:5000 -e STORAGE=memory student-info-system:1.0
# open http://localhost:8001  (uses the in-memory repository, no database)
docker stop sis_single && docker rm sis_single
```

### Showing data persistence

1. Add a student in the browser.
2. `docker compose down` (containers are removed).
3. `docker compose up -d`, then refresh: the student is still there, because
   PostgreSQL stores its files in the `pgdata` named volume.
4. `docker compose down -v` deletes the volume, so the data resets to the sample rows.

## Environment variables

| Variable | Used by | Purpose |
|---|---|---|
| `WEB_PORT` | compose | host port for the app (default 8080) |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | db + web | database name and credentials |
| `SECRET_KEY` | web | Flask session key |
| `STORAGE` | web | `postgres` or `memory` (picks the repository) |

## Troubleshooting

- **Port 8080 already in use**: change `WEB_PORT` in `.env`.
- **Changed DB password but login fails**: the volume keeps the old password; run `docker compose down -v` then `up` again.
