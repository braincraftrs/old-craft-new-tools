FROM python:3.13-slim
RUN pip install --no-cache-dir "paho-mqtt>=2,<3"
WORKDIR /app
COPY store.py dashboard.py backup.py page.html ./
