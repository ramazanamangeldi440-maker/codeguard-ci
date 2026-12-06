
FROM python:3.12-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV CODEGUARD_SEMGREP=/opt/semgrep/bin/semgrep

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

RUN python -m venv /opt/semgrep && \
    /opt/semgrep/bin/pip install --no-cache-dir semgrep==1.187.0

COPY backend ./backend
COPY demo ./demo

RUN mkdir -p reports

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
