#!/usr/bin/env bash
# Step 1: create the project structure. Run from the root of your cloned repo.
# Safe to run again: existing files are never overwritten.
set -euo pipefail

# Folders
mkdir -p airflow/dags docs generator postgres/init spark_jobs sql tests data/lake

# Git does not track empty folders, so add a placeholder to each
for dir in airflow/dags docs generator postgres/init spark_jobs sql tests; do
  touch "$dir/.gitkeep"
done

# Create a file from stdin only if it does not exist yet
write_if_missing() {
  if [ -e "$1" ]; then
    echo "skipped $1 (already exists)"
    cat > /dev/null
  else
    cat > "$1"
    echo "created $1"
  fi
}

write_if_missing .gitignore <<'EOF'
.env
.venv/
data/
logs/
__pycache__/
*.pyc
.pytest_cache/
EOF

# Keep Linux line endings on both machines
write_if_missing .gitattributes <<'EOF'
* text=auto eol=lf
EOF

write_if_missing .env.example <<'EOF'
# Copy to .env and change the values. Never commit .env
PROJECT_DIR=/home/your-user/food-delivery-pipeline
KAFKA_BOOTSTRAP_SERVERS=localhost:9092
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=change_me
EOF

write_if_missing requirements.txt <<'EOF'
pyspark==4.1.4
confluent-kafka
psycopg[binary]
Faker
python-dotenv
pytest
EOF

write_if_missing README.md <<'EOF'
# Food Delivery Analytics Pipeline

Kafka, PySpark, Airflow and PostgreSQL, with SCD Type 2 dimensions.

## Status
Step 1: project setup.
EOF

echo "Done."~