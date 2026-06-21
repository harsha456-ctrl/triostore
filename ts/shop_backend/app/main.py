from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.models.database import Base, engine
from app.routers import admin, products, customers, orders

# Create all DB tables
Base.metadata.create_all(bind=engine)

# Ensure upload dirs exist
os.makedirs("uploads/products", exist_ok=True)

app = FastAPI(
    title="🛒 Shop Admin API",
    description="""
## Admin Backend for E-Commerce Shop

### Features
- **Admin Login** – JWT-based secure authentication
- **Dashboard** – Live stats: revenue, orders, stock, customers
- **Products** – Add, edit, delete, change images, update prices & stock
- **Categories** – Organize products
- **Customers** – View and manage all customer details
- **Orders** – Track and update order status
- **Notifications** – Instant admin alerts on every new purchase

### Quick Start
1. `POST /admin/setup` — Create admin account (first time only)
2. `POST /admin/login` — Login, get JWT token
3. Use `Authorization: Bearer <token>` on all protected endpoints
    """,
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve uploaded images
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Register routers
app.include_router(admin.router)
app.include_router(products.router)
app.include_router(customers.router)
app.include_router(orders.router)


@app.get("/", tags=["Root"])
def root():
    return {
        "message": "Shop Admin API is running 🚀",
        "docs": "/docs",
        "redoc": "/redoc",
    }
