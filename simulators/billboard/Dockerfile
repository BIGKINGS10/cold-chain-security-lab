# SecLab billboard simulator image (capstone 8b). Runs only on a private internal Docker network.
FROM python:3.12-slim
RUN pip install --no-cache-dir cryptography==44.0.0
RUN mkdir -p /data /screen
WORKDIR /app
COPY *.py /app/
ENV PYTHONUNBUFFERED=1
