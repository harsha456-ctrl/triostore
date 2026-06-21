"""
Run this once to populate demo data:
    python seed.py
"""
import sys
sys.path.insert(0, ".")

from app.models.database import SessionLocal, Base, engine, Admin, Category, Product, Customer
from app.utils.auth import hash_password

Base.metadata.create_all(bind=engine)
db = SessionLocal()

# Admin
if not db.query(Admin).first():
    db.add(Admin(username="admin", email="admin@shop.com", hashed_password=hash_password("admin123")))
    print("✅ Admin created  →  username: admin | password: admin123")

# Categories
cats = {}
for name, desc in [
    ("shirts", "Premium Shirts"),
    ("jeans", "Baggy Jeans"),
    ("tees", "Oversized T-Shirts"),
    ("formal", "Formal Wear")
]:
    c = db.query(Category).filter(Category.name == name).first()
    if not c:
        c = Category(name=name, description=desc)
        db.add(c)
        db.flush()
    cats[name] = c

# Products
products_data = [
    ("Midnight Linen Shirt", "Breathable premium linen shirt", 1299.0, 45, "shirts", "assets/premium_shirt.png"),
    ("Urban Baggy Denim", "Relaxed fit urban denim jeans", 1799.0, 30, "jeans", "assets/baggy_jeans.png"),
    ("Oversized Drop Tee", "Heavyweight cotton oversized t-shirt", 699.0, 50, "tees", "assets/oversized_tees.png"),
    ("Gold Label Blazer", "Premium double-breasted formal blazer", 3499.0, 15, "formal", "assets/formal_wear.png"),
    ("Classic White Formal Shirt", "Tailored white cotton formal shirt", 1099.0, 25, "formal", "assets/formal_wear.png"),
    ("Casual Check Shirt", "Relaxed fit cotton flannel check shirt", 949.0, 35, "shirts", "assets/premium_shirt.png"),
    ("Slim Fit Chinos", "Classic slim fit everyday chinos", 1249.0, 20, "formal", "assets/linen_knits.png"),
    ("Formal Trousers", "Sharp tailored formal dress trousers", 1199.0, 18, "formal", "assets/linen_knits.png"),
    ("Essential Cotton Tee", "Super soft combed cotton classic tee", 499.0, 60, "tees", "assets/oversized_tees.png"),
    ("Classic Polo Tee", "Smart casual pique polo shirt", 649.0, 40, "tees", "assets/oversized_tees.png"),
    ("Urban Bomber Jacket", "Lightweight street style bomber jacket", 2299.0, 10, "formal", "assets/formal_wear.png"),
    ("Premium Fleece Hoodie", "Thick warm fleece oversized hoodie", 1399.0, 15, "shirts", "assets/premium_shirt.png")
]
for name, desc, price, stock, cat_name, img_url in products_data:
    if not db.query(Product).filter(Product.name == name).first():
        db.add(Product(name=name, description=desc, price=price, stock_quantity=stock, category_id=cats[cat_name].id, image_url=img_url))

# Customers
for name, email, phone in [
    ("Rahul Sharma", "rahul@example.com", "9876543210"),
    ("Priya Patel", "priya@example.com", "9123456780"),
    ("Amit Kumar", "amit@example.com", "9988776655"),
]:
    if not db.query(Customer).filter(Customer.email == email).first():
        db.add(Customer(name=name, email=email, phone=phone, address="Bangalore, Karnataka", hashed_password=hash_password("customer123")))

db.commit()
db.close()
print("✅ Demo data seeded successfully!")
print("\n📌 Start the server with:")
print("   uvicorn app.main:app --reload")
print("\n📖 Open docs at:  http://127.0.0.1:8000/docs")
