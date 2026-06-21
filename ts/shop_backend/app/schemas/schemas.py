from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# ── Auth ──────────────────────────────────────────────
class AdminLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None


# ── Admin ─────────────────────────────────────────────
class AdminCreate(BaseModel):
    username: str
    email: str
    password: str

class AdminOut(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool
    created_at: datetime
    class Config:
        from_attributes = True


# ── Category ──────────────────────────────────────────
class CategoryCreate(BaseModel):
    name: str
    description: Optional[str] = ""

class CategoryOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    class Config:
        from_attributes = True


# ── Product ───────────────────────────────────────────
class ProductCreate(BaseModel):
    name: str
    description: Optional[str] = ""
    price: float
    stock_quantity: int
    category_id: Optional[int] = None

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    stock_quantity: Optional[int] = None
    category_id: Optional[int] = None
    is_active: Optional[bool] = None

class ProductOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    price: float
    stock_quantity: int
    image_url: Optional[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime
    category: Optional[CategoryOut]
    class Config:
        from_attributes = True


# ── Customer ──────────────────────────────────────────
class CustomerCreate(BaseModel):
    name: str
    email: str
    phone: Optional[str] = ""
    address: Optional[str] = ""
    password: str

class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    is_active: Optional[bool] = None

class CustomerOut(BaseModel):
    id: int
    name: str
    email: str
    phone: Optional[str]
    address: Optional[str]
    is_active: bool
    created_at: datetime
    class Config:
        from_attributes = True


# ── Order ─────────────────────────────────────────────
class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int

class OrderCreate(BaseModel):
    customer_id: Optional[int] = None
    customer_name: Optional[str] = None
    customer_email: Optional[str] = None
    customer_phone: Optional[str] = None
    shipping_address: str
    items: List[OrderItemCreate]

class OrderStatusUpdate(BaseModel):
    status: str

class OrderItemOut(BaseModel):
    id: int
    product_id: int
    quantity: int
    unit_price: float
    product: Optional[ProductOut]
    class Config:
        from_attributes = True

class OrderOut(BaseModel):
    id: int
    customer_id: int
    total_amount: float
    status: str
    shipping_address: str
    created_at: datetime
    updated_at: datetime
    customer: Optional[CustomerOut]
    items: List[OrderItemOut]
    class Config:
        from_attributes = True


# ── Notification ──────────────────────────────────────
class NotificationOut(BaseModel):
    id: int
    order_id: int
    message: str
    is_read: bool
    created_at: datetime
    order: Optional[OrderOut]
    class Config:
        from_attributes = True


# ── Dashboard Stats ───────────────────────────────────
class DashboardStats(BaseModel):
    total_products: int
    low_stock_products: int
    total_customers: int
    total_orders: int
    pending_orders: int
    total_revenue: float
    unread_notifications: int
