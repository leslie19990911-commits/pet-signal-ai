FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PET_SIGNAL_HOST=0.0.0.0
ENV PET_SIGNAL_PORT=8765

WORKDIR /app

COPY backend ./backend
COPY frontend ./frontend
COPY run_local.py ./run_local.py

EXPOSE 8765

CMD ["python", "run_local.py"]
