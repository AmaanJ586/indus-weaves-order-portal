import sqlite3, random
from datetime import date, timedelta

random.seed(7)
conn = sqlite3.connect("portal.db")
c = conn.cursor()
c.executescript("""
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS orders;
CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT, role TEXT);
CREATE TABLE orders (id INTEGER PRIMARY KEY, owner_id INTEGER, customer TEXT, product TEXT,
                     quantity INTEGER, amount REAL, status TEXT, order_date TEXT, notes TEXT);
""")

users = [("admin", "Admin@123", "admin"), ("sales1", "Sales1@123", "sales"),
         ("sales2", "Sales2@123", "sales"), ("dispatch1", "Dispatch1@123", "dispatch")]
c.executemany("INSERT INTO users(username, password, role) VALUES (?,?,?)", users)

customers = ["Northwind Textiles", "Baltic Fabrics", "Sunrise Garments", "Alpine Home Co",
             "Gulf Linen Traders", "Harbor Retail Group", "Metro Apparel", "Silk Route Imports"]
products = ["Cotton bedsheets", "Denim fabric roll", "Cotton towels", "Printed curtains",
            "Linen tablecloths", "Cotton yarn", "Jacquard upholstery"]
statuses = ["Pending", "Packed", "Shipped", "Delivered"]

for i in range(1, 61):
    qty = random.randint(50, 2000)
    c.execute("INSERT INTO orders(owner_id, customer, product, quantity, amount, status, order_date, notes) "
              "VALUES (?,?,?,?,?,?,?,?)",
              (random.choice([2, 3]), random.choice(customers), random.choice(products), qty,
               round(qty * random.uniform(2.5, 9.0), 2), random.choice(statuses),
               str(date(2026, 11, 1) + timedelta(days=random.randint(0, 30))),
               "Sample order (generated data)"))
conn.commit()
conn.close()
print("Database created with 4 users and 60 orders.")