FROM python:3.12-slim
WORKDIR /srv/cropsentry
ENV PYTHONUNBUFFERED=1 CROPSENTRY_WORKSPACE_ONLY=1 CROPSENTRY_DB_PATH=/data/cropsentry.db
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
    && useradd --system --no-create-home workspace \
    && install -d -m 0700 -o workspace -g workspace /data
COPY --chown=workspace:workspace backend/app.py backend/database.py backend/workspace.py ./
USER workspace
EXPOSE 8080
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT:-8080} --workers 1 --threads 2 app:app"]
