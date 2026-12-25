# Databricks notebook source

from src.bronze.ingest_customers import validate_customer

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