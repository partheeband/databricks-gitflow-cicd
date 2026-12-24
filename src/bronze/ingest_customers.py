def validate_customer(customer_id, customer_name):
    if customer_id is None:
        return False

    if not customer_name:
        return False

    return True