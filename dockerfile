ARG AIRFLOW_VERSION=3.4.0
ARG PYTHON_VERSION=3.14

FROM apache/airflow:${AIRFLOW_VERSION}-python${PYTHON_VERSION}

ENV AIRFLOW_HOME=/opt/airflow

COPY Requirements.txt /

RUN uv pip install --no-cache-dir "apache-airflow==${AIRFLOW_VERSION}" -r /Requirements.txt