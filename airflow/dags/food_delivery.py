from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator

with DAG("food_delivery", schedule="*/15 * * * *", max_active_runs=1, default_args={"retries": 2}):

    restaurants = BashOperator(
        task_id="load_restaurants",
        bash_command="cd $PROJECT_DIR && python etl/load_restaurants.py")

    customers = BashOperator(
        task_id="load_customers",
        bash_command="cd $PROJECT_DIR && python etl/load_customers.py")

    orders = BashOperator(  # runs in /tmp because our project is read-only here
        task_id="load_orders",
        bash_command="cd /tmp && python $PROJECT_DIR/spark_jobs/load_orders.py")

    facts = BashOperator(
        task_id="build_facts",
        bash_command="cd $PROJECT_DIR && python etl/build_facts.py")

    [restaurants, customers] >> orders >> facts