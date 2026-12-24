def validate_customer(customer_id, customer_name):
    if customer_id is None:
        return False

    return bool(customer_name)
test