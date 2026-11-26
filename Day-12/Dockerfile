# Build from the repository root: docker build -f Day-12/Dockerfile .
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY Day-11 Day-11
COPY Day-12 Day-12
RUN useradd --create-home app && chown -R app Day-12
USER app
WORKDIR /app/Day-12
EXPOSE 8000
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000"]
