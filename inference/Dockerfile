FROM python:3.12-slim
WORKDIR /srv/cropsentry
ENV PYTHONUNBUFFERED=1 TF_CPP_MIN_LOG_LEVEL=2 TF_NUM_INTEROP_THREADS=2 TF_NUM_INTRAOP_THREADS=2
COPY inference/requirements.txt inference/requirements.txt
RUN pip install --no-cache-dir -r inference/requirements.txt \
    && useradd --system --no-create-home inference
COPY --chown=inference:inference inference/__init__.py inference/app.py inference/
COPY --chown=inference:inference environmental_model/predictor.py environmental_model/predictor.py
COPY --chown=inference:inference environmental_model/saved_model/cropsentry_final_era5land_rf.pkl environmental_model/saved_model/cropsentry_spike_classifier.pkl environmental_model/saved_model/cropsentry_spike_classifier_metadata.json environmental_model/saved_model/
COPY --chown=inference:inference disease_model/saved_model/cropsentry_mobilenetv2.keras disease_model/saved_model/class_names.json disease_model/saved_model/
USER inference
EXPOSE 8080
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT:-8080} --workers 1 --threads 2 inference.app:app"]
