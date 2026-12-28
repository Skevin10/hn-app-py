FROM python:3.12.16-slim

WORKDIR /opt/app

COPY src/main.py ./src/main.py

EXPOSE 8080

CMD ["python3", "src/main.py"]