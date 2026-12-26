FROM python:3.13-slim
WORKDIR /opt/bid
ENV PYTHONDONTWRITEBYTECODE=1
COPY requirements.lock ./
RUN python -m pip install --no-cache-dir -r requirements.lock
COPY api/ ./api/
COPY alembic.ini ./
COPY migrations/ ./migrations/
USER 10001:10001
CMD ["python", "-m", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
