def validate_data(customers, products, orders):
    datasets = {
        "customers": (customers, "customer_id"),
        "products": (products, "product_id"),
        "orders": (orders, "order_id"),
    }

    for name, (data, primary_key) in datasets.items():
        if data.empty:
            raise ValueError(f"{name}: No records found")

        if data.isna().any().any():
            raise ValueError(f"{name}: Missing values found")

        if data[primary_key].duplicated().any():
            raise ValueError(f"{name}: Duplicate IDs found")

    if customers["email"].duplicated().any():
        raise ValueError("Duplicate customer emails found")

    if (products["price"] <= 0).any():
        raise ValueError("Product price must be positive")

    if (products["stock_quantity"] < 0).any():
        raise ValueError("Stock quantity cannot be negative")

    if (orders["quantity"] <= 0).any():
        raise ValueError("Order quantity must be positive")

    if not orders["customer_id"].isin(customers["customer_id"]).all():
        raise ValueError("Orders contain unknown customers")

    if not orders["product_id"].isin(products["product_id"]).all():
        raise ValueError("Orders contain unknown products")

    valid_statuses = {"pending", "completed", "cancelled"}

    if not orders["status"].isin(valid_statuses).all():
        raise ValueError("Invalid order status found")

    prices = products.set_index("product_id")["price"].to_dict()

    for order in orders.itertuples(index=False):
        expected_total = prices[order.product_id] * order.quantity

        if order.total_amount != expected_total:
            raise ValueError(
                f"Order {order.order_id}: "
                f"Expected {expected_total}, got {order.total_amount}"
            )