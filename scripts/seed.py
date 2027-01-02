import random
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from faker import Faker
from src.db import get_connection

CUSTOMER_START_DATE = datetime(2026, 1, 1, tzinfo=timezone.utc)
CUSTOMER_END_DATE = datetime(2026, 10, 31, tzinfo=timezone.utc)
ORDER_END_DATE = datetime(2026, 12, 31, tzinfo=timezone.utc)


def clear_tables(cur):
    cur.execute("TRUNCATE TABLE payments, order_items, orders, products, customers, categories RESTART IDENTITY;")


def seed_customers(cur, fake, count=50):
    countries = ["Poland", "Germany", "UK", "USA", "France", "Czechia"]
    customers = []

    for _ in range(count):
        first_name = fake.first_name()
        last_name = fake.last_name()
        email = fake.unique.email()
        created_at = fake.date_time_between(start_date=CUSTOMER_START_DATE, end_date=CUSTOMER_END_DATE,
                                            tzinfo=timezone.utc)
        country = random.choice(countries)

        cur.execute("""INSERT INTO customers (first_name, last_name, email, created_at, country)
                       VALUES (%s, %s, %s, %s, %s)
                       RETURNING id;""",
                    (first_name, last_name, email, created_at, country))
        new_id = cur.fetchone()[0]
        customers.append((new_id, created_at))
    return customers


def seed_categories(cur):
    categories = ["Laptops", "Computers", "Monitors", "Phones", "Accessories"]
    category_ids = {}

    for category in categories:
        cur.execute("INSERT INTO categories (name) VALUES (%s) RETURNING id;", (category,))
        new_id = cur.fetchone()[0]
        category_ids[category] = new_id
    return category_ids


def seed_products(cur, category_ids):
    products_data = [
        # Laptops
        ("Laptop Dell XPS 15", Decimal("1200.00"), 23, "Laptops"),
        ("MacBook Air M3", Decimal("1150.00"), 14, "Laptops"),
        ("Lenovo ThinkPad X1", Decimal("1450.00"), 9, "Laptops"),
        ("ASUS ROG Zephyrus", Decimal("1850.00"), 5, "Laptops"),
        # Computers
        ("Custom Gaming PC", Decimal("1750.00"), 0, "Computers"),  # stock = 0 (brak w magazynie)
        ("Mac Mini M4", Decimal("699.00"), 18, "Computers"),
        ("Dell OptiPlex Tower", Decimal("890.00"), 12, "Computers"),
        # Monitors
        ("Monitor Dell UltraSharp 27", Decimal("900.00"), 23, "Monitors"),
        ("LG UltraGear 27 OLED", Decimal("780.00"), 2, "Monitors"),  # stock = 2 (mały stan)
        ("Samsung Odyssey G7", Decimal("620.00"), 11, "Monitors"),
        # Phones
        ("iPhone 18 Pro", Decimal("1500.00"), 80, "Phones"),
        ("Samsung Galaxy S26", Decimal("1100.00"), 35, "Phones"),
        ("Google Pixel 10 Pro", Decimal("999.00"), 20, "Phones"),
        ("OnePlus 14", Decimal("750.00"), 16, "Phones"),
        # Accessories
        ("Razer Keyboard", Decimal("300.00"), 8, "Accessories"),
        ("Logitech MX Master 3S", Decimal("110.00"), 45, "Accessories"),
        ("Sony WH-1000XM5", Decimal("350.00"), 19, "Accessories"),
        ("USB-C Hub 7-in-1", Decimal("55.00"), 60, "Accessories"),
    ]
    products = []
    for name, price, stock, category_name in products_data:
        category_id = category_ids[category_name]
        cur.execute("""INSERT INTO products (name, price, stock, category_id)
                       VALUES (%s, %s, %s, %s)
                       RETURNING id;
                    """,
                    (name, price, stock, category_id),
                    )
        new_id = cur.fetchone()[0]
        products.append((new_id, price))
    return products


def seed_orders(cur, fake, customers, count=500):
    orders = []

    for _ in range(count):
        customer_id, customer_created_at = random.choice(customers)
        created_at = fake.date_time_between(
            start_date=customer_created_at,
            end_date=ORDER_END_DATE,
            tzinfo=timezone.utc,
        )
        status = random.choice(["pending", "confirmed", "cancelled", "paid", "shipped", "delivered"])

        cur.execute("""INSERT INTO orders (created_at, status, customer_id)
                       VALUES (%s, %s, %s)
                       RETURNING id;""",
                    (created_at, status, customer_id))
        new_id = cur.fetchone()[0]
        orders.append((new_id, status, created_at))
    return orders


def seed_order_items(cur, orders, products):
    order_totals = {}

    for order_id, status, created_at in orders:
        order_total = Decimal("0.00")
        for product_id, unit_price in random.sample(products, random.randint(1, 4)):
            quantity = random.randint(1, 5)
            cur.execute("""INSERT INTO order_items (quantity, unit_price, product_id, order_id)
                           VALUES (%s, %s, %s, %s);""",
                        (quantity, unit_price, product_id, order_id))
            order_total += quantity * unit_price
        order_totals[order_id] = order_total
    return order_totals


def seed_payments(cur, orders, order_totals):
    payment_methods = ["card", "blik", "bank_transfer"]

    for order_id, status, created_at in orders:
        amount = order_totals[order_id]
        payment_method = random.choice(payment_methods)

        if status in ["paid", "shipped", "delivered"]:
            payment_status = "completed"
            paid_at = created_at + timedelta(minutes=random.randint(5, 60))
        elif status == "cancelled":
            payment_status = random.choice(["failed", "refunded"])
            if payment_status == "refunded":
                paid_at = created_at + timedelta(minutes=random.randint(5, 60))
            else:
                paid_at = None
        else:
            payment_status = "pending"
            paid_at = None

        cur.execute("""INSERT INTO payments (status, amount, payment_method, paid_at, order_id)
                       VALUES (%s, %s, %s, %s, %s);""",
                    (payment_status, amount, payment_method, paid_at, order_id))


def main():
    random.seed(42)
    Faker.seed(42)
    fake = Faker()

    with get_connection() as conn:
        with conn.cursor() as cur:
            clear_tables(cur)

            category_ids = seed_categories(cur)
            customers = seed_customers(cur, fake, count=50)
            products = seed_products(cur, category_ids)
            orders = seed_orders(cur, fake, customers, count=500)
            order_totals = seed_order_items(cur, orders, products)
            seed_payments(cur, orders, order_totals)

    print("DONE")


if __name__ == "__main__":
    main()
