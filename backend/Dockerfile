FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements-container.txt ./
RUN pip install --no-cache-dir -r requirements-container.txt && \
    pip install --no-cache-dir torch==2.3.1 torchvision==0.18.1 --index-url https://download.pytorch.org/whl/cpu
COPY *.py ./
RUN groupadd --gid 10001 civiclens && useradd --uid 10001 --gid 10001 --no-create-home civiclens && mkdir -p /data/uploads /models && chown -R 10001:10001 /data /models /app
ENV CIVICLENS_DB_PATH=/data/civiclens.db CIVICLENS_UPLOAD_DIR=/data/uploads CIVICLENS_MODEL_PATH=/models/final_model.pt
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=5s --start-period=20s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=3)"
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
