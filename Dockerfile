FROM python:3.12-slim

WORKDIR /app

# Скрипт использует только стандартную библиотеку — внешних зависимостей нет.
COPY speedtest.py .

# Адрес и параметры можно переопределить при запуске:
#   docker run --rm speedtest <url> -n 10
ENTRYPOINT ["python", "speedtest.py"]
