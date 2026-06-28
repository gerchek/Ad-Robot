FROM python:3.12-slim

WORKDIR /app
COPY speedtest.py .

ENTRYPOINT ["python", "speedtest.py"]
