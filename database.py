import sqlite3


connection = sqlite3.connect("sales.db")

cursor = connection.cursor()


cursor.execute("""
CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    country TEXT
)
""")


cursor.execute("""
CREATE TABLE IF NOT EXISTS products (
    product_id INTEGER PRIMARY KEY,
    product_name TEXT NOT NULL,
    price REAL
)
""")


cursor.execute("""
CREATE TABLE IF NOT EXISTS orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    order_date TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
)
""")

customers = [
    (1, "Rahul", "India"),
    (2, "Priya", "India"),
    (3, "John", "USA"),
    (4, "Sarah", "UK"),
    (5, "Amit", "India")
]

cursor.executemany("""
INSERT OR IGNORE INTO customers
(customer_id, name, country)
VALUES (?, ?, ?)
""", customers)


products = [
    (1, "Laptop", 80000),
    (2, "Phone", 50000),
    (3, "Headphones", 5000),
    (4, "Monitor", 25000)
]

cursor.executemany("""
INSERT OR IGNORE INTO products
(product_id, product_name, price)
VALUES (?, ?, ?)
""", products)


orders = [
    (1, 1, 1, 1, "2026-08-01"),
    (2, 1, 2, 1, "2026-08-02"),
    (3, 2, 1, 1, "2026-08-03"),
    (4, 2, 3, 2, "2026-08-04"),
    (5, 3, 4, 2, "2026-08-05"),
    (6, 3, 2, 1, "2026-08-06"),
    (7, 4, 1, 2, "2026-08-07"),
    (8, 5, 3, 3, "2026-08-08"),
    (9, 5, 4, 1, "2026-08-09")
]

cursor.executemany("""
INSERT OR IGNORE INTO orders
(order_id, customer_id, product_id, quantity, order_date)
VALUES (?, ?, ?, ?, ?)
""", orders)

connection.commit()

cursor.execute("""
SELECT
    c.name,
    SUM(o.quantity * p.price) AS total_spent
FROM customers c
JOIN orders o
    ON c.customer_id = o.customer_id
JOIN products p
    ON o.product_id = p.product_id
GROUP BY c.name
ORDER BY total_spent DESC
""")

results = cursor.fetchall()

for row in results:
    print(row)

connection.close()

print("Database created successfully.")