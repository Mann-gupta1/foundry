FROM python:3.11-slim AS base
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir -e ".[data,eval]" && pip install fastapi uvicorn httpx prometheus-client
COPY config ./config
EXPOSE 8000 8080
CMD ["python", "-m", "foundry.serving.serve_vllm", "--mock", "--host", "0.0.0.0", "--port", "8000"]
