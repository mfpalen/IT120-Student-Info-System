# ---- Web application image: Student Information System (Flask) ----
# 1. Start from a small official Python base image
FROM python:3.12-slim

# 2. Python settings: no .pyc files, log output straight to the console
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 3. All app files live in /app inside the container
WORKDIR /app

# 4. Install dependencies first (this layer is cached until requirements change)
COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the application source code
COPY app/ .

# 6. Run as a non-root user for security
RUN useradd --create-home appuser
USER appuser

# 7. The app listens on port 5000 inside the container
EXPOSE 5000

# 8. Start the app with Gunicorn: 1 worker process with 4 threads, so in-memory
#    mode (STORAGE=memory) keeps one shared student list
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", "app:app"]
