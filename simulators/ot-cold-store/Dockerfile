# SecLab OT simulator image (labs 7.2 to 7.5). Runs only on private Docker networks, nothing published to the host.
FROM python:3.12-slim
RUN pip install --no-cache-dir pymodbus==3.7.4
WORKDIR /app
COPY *.py /app/
ENV PYTHONUNBUFFERED=1
