# 🛒 Shop Admin Backend (FastAPI + SQLite)

A complete Python backend for your e-commerce shop with admin login, product/stock management, image uploads, customer tracking, and real-time purchase notifications.

---

## ⚡ Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Seed demo data (creates admin + sample products/customers)
python seed.py

# 3. Run the server
uvicorn app.main:app --reload
```

Open **http://127.0.0.1:8000/docs** for the interactive API explorer.

---

## 🔐 Admin Login

| Field    | Value      |
|----------|------------|
| Username | `admin`    |
| Password | `admin123` |

```
POST /admin/login
form-data: username=admin&password=admin123
→ Returns: { "access_token": "...", "token_type": "bearer" }
```

Use the token as: `Authorization: Bearer <token>`

---

## 📦 API Endpoints

### Admin
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/admin/setup` | Create admin (first time only) |
| POST | `/admin/login` | Login → get JWT token |
| GET  | `/admin/me` | Current admin info |
| GET  | `/admin/dashboard` | Live stats & revenue |

### Products & Stock
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET    | `/products` | List all products (filter by stock/category) |
| POST   | `/products` | Add new product (with image upload) |
| PUT    | `/products/{id}` | Update name, price, description |
| PUT    | `/products/{id}/image` | Change product image |
| PATCH  | `/products/{id}/stock` | Update stock quantity |
| DELETE | `/products/{id}` | Delete product |
| GET    | `/categories` | List categories |
| POST   | `/categories` | Create category |

### Customers
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET    | `/customers` | List all customers (search/filter) |
| GET    | `/customers/{id}` | Customer details + order history |
| PUT    | `/customers/{id}` | Update customer info |
| DELETE | `/customers/{id}` | Remove customer |

### Orders
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST   | `/orders` | Place order (triggers notification!) |
| GET    | `/orders` | List orders (filter by status) |
| GET    | `/orders/{id}` | Order details |
| PATCH  | `/orders/{id}/status` | Update: pending→confirmed→shipped→delivered |

### 🔔 Notifications
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET    | `/notifications` | All notifications (unread_only=true) |
| PATCH  | `/notifications/{id}/read` | Mark one as read |
| PATCH  | `/notifications/read-all` | Mark all as read |

---

## 🗂️ Project Structure

```
shop_backend/
├── app/
│   ├── main.py              # FastAPI app entry point
│   ├── models/
│   │   └── database.py      # SQLAlchemy models (Admin, Product, Customer, Order, Notification)
│   ├── schemas/
│   │   └── schemas.py       # Pydantic request/response models
│   ├── routers/
│   │   ├── admin.py         # Login, dashboard
│   │   ├── products.py      # CRUD + image + stock
│   │   ├── customers.py     # Customer management
│   │   └── orders.py        # Orders + notifications
│   └── utils/
│       └── auth.py          # JWT + password hashing
├── uploads/
│   └── products/            # Uploaded product images
├── seed.py                  # Demo data seeder
├── requirements.txt
└── README.md
```

---

## 🔔 How Notifications Work

Every time a customer places an order via `POST /orders`, the backend **automatically creates an admin notification** with:
- Order number
- Customer name & email
- Items purchased
- Total amount

Admins poll `GET /notifications?unread_only=true` to see new alerts.

---

## 🔒 Security Notes (for production)
- Change `SECRET_KEY` in `app/utils/auth.py` to a long random string
- Use `.env` + `python-dotenv` for secrets
- Switch SQLite → PostgreSQL for production
- Add HTTPS via nginx + Let's Encrypt
