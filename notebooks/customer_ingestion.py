# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
import sys
from pathlib import Path

project_root = Path.cwd().parent

sys.path.insert(0, str(project_root))

# COMMAND ----------

from src.bronze.ingest_customers import validate_customer

# COMMAND ----------



customers = [
    (101, "Partheeban"),
    (102, ""),
    (None, "Customer C"),
]

for customer_id, customer_name in customers:
    is_valid = validate_customer(customer_id, customer_name)

    print(
        f"Customer ID: {customer_id}, "
        f"Name: {customer_name}, "
        f"Valid: {is_valid}"
    )

# COMMAND ----------

print("Mocking RunTime Failure")

# COMMAND ----------

raise RuntimeError("Simulated v1.0.1 production incident: bad deployment")
