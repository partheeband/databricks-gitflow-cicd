from src.bronze.ingest_customers import validate_customer


def test_valid_customer():
    assert validate_customer(101, "Partheeban") is True


def test_missing_customer_id():
    assert validate_customer(None, "Partheeban") is False


def test_missing_customer_name():
    assert validate_customer(101, "") is False