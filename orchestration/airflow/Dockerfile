FROM apache/airflow:2.9.3-python3.11
ARG AIRFLOW_VERSION=2.9.3
USER airflow
COPY requirements-airflow.txt /tmp/requirements-airflow.txt
RUN pip install --no-cache-dir --default-timeout=300 --retries 10 \
    "apache-airflow==${AIRFLOW_VERSION}" \
    -r /tmp/requirements-airflow.txt \
    --constraint "${HOME}/constraints.txt"
