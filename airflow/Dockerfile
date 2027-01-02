FROM apache/airflow:3.4.1-python3.12

# Spark needs Java
USER root
RUN apt-get update && apt-get install -y --no-install-recommends openjdk-21-jre-headless
USER airflow
ENV JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64

# Python libraries our jobs use
RUN pip install --no-cache-dir "apache-airflow==${AIRFLOW_VERSION}" pyspark==4.1.4 "psycopg[binary]" python-dotenv

# lets Spark talk to Postgres
ADD --chown=airflow:root https://repo1.maven.org/maven2/org/postgresql/postgresql/42.7.7/postgresql-42.7.7.jar /opt/airflow/jars/postgresql.jar
