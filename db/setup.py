import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random

from config import DATABASE_URL
from db.models import Base, Category, Product, Customer, Order, OrderItem, Review


def seed(session):

    # ── Categories ────────────────────────────────────────
    cats = {}
    for name, desc in [
        ("Electronics",   "Gadgets, phones, laptops"),
        ("Clothing",      "Apparel for men, women, kids"),
        ("Home & Garden", "Furniture, kitchen, garden"),
        ("Sports",        "Equipment and accessories"),
        ("Books",         "Fiction, non-fiction, tech"),
    ]:
        c = Category(name=name, description=desc)
        session.add(c)
        cats[name] = c
    session.flush()

    # ── Products ──────────────────────────────────────────
    products_data = [
        ("iPhone 15 Pro",          "IP-15P",   1199.99, 45,  "Electronics",   "Apple",      4.8),
        ("Samsung Galaxy S24",     "SG-S24",    999.99, 60,  "Electronics",   "Samsung",    4.7),
        ("MacBook Air M3",         "MB-M3",    1299.99, 30,  "Electronics",   "Apple",      4.9),
        ("Sony WH-1000XM5",        "SW-XM5",    349.99, 80,  "Electronics",   "Sony",       4.8),
        ("iPad Pro 12.9",          "IP-PRO",   1099.99, 25,  "Electronics",   "Apple",      4.7),
        ("Dell XPS 15",            "DX-15",    1799.99, 20,  "Electronics",   "Dell",       4.6),
        ("AirPods Pro 2",          "AP-PRO2",   249.99, 120, "Electronics",   "Apple",      4.7),
        ("Logitech MX Master 3S",  "LM-3S",      99.99, 200, "Electronics",   "Logitech",   4.8),
        ("Nike Air Max 270",       "NA-270",    149.99, 150, "Clothing",      "Nike",       4.6),
        ("Levi's 501 Jeans",       "LV-501",     79.99, 300, "Clothing",      "Levi's",     4.5),
        ("Patagonia Down Jacket",  "PG-DJ",     229.99, 75,  "Clothing",      "Patagonia",  4.7),
        ("Adidas Ultraboost 23",   "AD-UB23",   189.99, 90,  "Clothing",      "Adidas",     4.6),
        ("Dyson V15 Detect",       "DY-V15",    699.99, 40,  "Home & Garden", "Dyson",      4.8),
        ("Instant Pot Duo 7-in-1", "IP-DUO7",    89.99, 200, "Home & Garden", "Instant Pot",4.7),
        ("Philips Hue Starter Kit","PH-HUE",    179.99, 100, "Home & Garden", "Philips",    4.5),
        ("Weber Spirit II Grill",  "WB-SP2",    499.99, 30,  "Home & Garden", "Weber",      4.7),
        ("Peloton Bike+",          "PL-BK+",   2499.99, 15,  "Sports",        "Peloton",    4.5),
        ("Garmin Forerunner 955",  "GF-955",    499.99, 55,  "Sports",        "Garmin",     4.7),
        ("TRX Pro4 Trainer",       "TX-PRO4",   199.99, 80,  "Sports",        "TRX",        4.6),
        ("Clean Code",             "BK-CC",      34.99, 500, "Books",         "O'Reilly",   4.8),
        ("Designing Data Apps",    "BK-DDIA",    49.99, 300, "Books",         "O'Reilly",   4.9),
        ("The Pragmatic Programmer","BK-PP",     39.99, 250, "Books",         "Pearson",    4.7),
    ]

    prods = []
    for name, sku, price, stock, cat, brand, rating in products_data:
        p = Product(name=name, sku=sku, price=price, stock=stock,
                    brand=brand, rating=rating, category=cats[cat])
        session.add(p)
        prods.append(p)
    session.flush()

    # ── Customers ─────────────────────────────────────────
    customers_data = [
        ("Alice Johnson",  "alice@email.com",    "New York",     "USA",       "gold"),
        ("Bob Martinez",   "bob@email.com",      "Los Angeles",  "USA",       "silver"),
        ("Carol White",    "carol@email.com",    "Chicago",      "USA",       "gold"),
        ("David Lee",      "david@email.com",    "Houston",      "USA",       "standard"),
        ("Emma Brown",     "emma@email.com",     "London",       "UK",        "silver"),
        ("Frank Wilson",   "frank@email.com",    "Toronto",      "Canada",    "standard"),
        ("Grace Chen",     "grace@email.com",    "San Francisco","USA",       "gold"),
        ("Henry Taylor",   "henry@email.com",    "Seattle",      "USA",       "standard"),
        ("Isabella Davis", "isabella@email.com", "Miami",        "USA",       "silver"),
        ("James Garcia",   "james@email.com",    "Austin",       "USA",       "gold"),
        ("Karen Anderson", "karen@email.com",    "Boston",       "USA",       "standard"),
        ("Liam Thompson",  "liam@email.com",     "Sydney",       "Australia", "silver"),
    ]

    custs = []
    for name, email, city, country, tier in customers_data:
        c = Customer(name=name, email=email, city=city,
                     country=country, tier=tier,
                     created_at=datetime.utcnow() - timedelta(days=random.randint(30, 365)))
        session.add(c)
        custs.append(c)
    session.flush()

    # ── Orders + Items ────────────────────────────────────
    statuses = ["completed", "completed", "completed", "shipped", "pending", "cancelled"]

    for _ in range(60):
        cust   = random.choice(custs)
        status = random.choice(statuses)
        days   = random.randint(1, 180)

        order = Order(
            customer=cust, status=status,
            coupon_code=random.choice([None, None, "SAVE10", "SUMMER20"]),
            created_at=datetime.utcnow() - timedelta(days=days),
            shipped_at=datetime.utcnow() - timedelta(days=days - 2)
                       if status in ("shipped", "completed") else None
        )
        session.add(order)
        session.flush()

        total = 0.0
        for prod in random.sample(prods, k=random.randint(1, 4)):
            qty = random.randint(1, 3)
            session.add(OrderItem(order=order, product=prod,
                                  quantity=qty, unit_price=prod.price))
            total += qty * prod.price
        order.total = round(total, 2)

    # ── Reviews ───────────────────────────────────────────
    comments = [
        "Great product!", "Exactly as described.",
        "Good value for money.", "Fast shipping, works perfectly.",
        "Highly recommend!", "Very happy with this purchase."
    ]
    for prod in prods:
        for _ in range(random.randint(2, 5)):
            session.add(Review(
                product_id=prod.id,
                customer_id=random.choice(custs).id,
                rating=random.randint(3, 5),
                comment=random.choice(comments),
                created_at=datetime.utcnow() - timedelta(days=random.randint(1, 90))
            ))

    session.commit()


def setup_database():
    print("\n📦 Setting up ShopMind Database...")
    engine = create_engine(DATABASE_URL)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    print("✅ Tables created")

    with Session(engine) as session:
        seed(session)

    # Summary
    with Session(engine) as s:
        for tbl in ["categories","products","customers","orders","order_items","reviews"]:
            count = s.execute(text(f"SELECT COUNT(*) FROM {tbl}")).scalar()
            print(f"   {tbl:<15} → {count} rows")

    print("\n🎉 Database ready!")


if __name__ == "__main__":
    setup_database()