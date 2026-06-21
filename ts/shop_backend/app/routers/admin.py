from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.database import get_db, Admin, Product, Customer, Order, Notification
from app.schemas.schemas import AdminCreate, AdminOut, Token, DashboardStats
from app.utils.auth import hash_password, verify_password, create_access_token, get_current_admin

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.post("/setup", response_model=AdminOut, summary="Create first admin (run once)")
def create_admin(data: AdminCreate, db: Session = Depends(get_db)):
    if db.query(Admin).first():
        raise HTTPException(status_code=400, detail="Admin already exists. Use /admin/login.")
    admin = Admin(
        username=data.username,
        email=data.email,
        hashed_password=hash_password(data.password)
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin


@router.post("/login", response_model=Token, summary="Admin login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    admin = db.query(Admin).filter(Admin.username == form_data.username).first()
    if not admin or not verify_password(form_data.password, admin.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token(data={"sub": admin.username})
    return {"access_token": token, "token_type": "bearer"}


@router.get("/me", response_model=AdminOut, summary="Get current admin info")
def me(admin: Admin = Depends(get_current_admin)):
    return admin


@router.get("/dashboard", response_model=DashboardStats, summary="Dashboard statistics")
def dashboard(db: Session = Depends(get_db), admin: Admin = Depends(get_current_admin)):
    total_products = db.query(Product).count()
    low_stock = db.query(Product).filter(Product.stock_quantity <= 5, Product.is_active == True).count()
    total_customers = db.query(Customer).count()
    total_orders = db.query(Order).count()
    pending_orders = db.query(Order).filter(Order.status == "pending").count()
    revenue_result = db.query(func.sum(Order.total_amount)).filter(Order.status != "cancelled").scalar()
    total_revenue = revenue_result or 0.0
    unread_notifs = db.query(Notification).filter(Notification.is_read == False).count()

    return DashboardStats(
        total_products=total_products,
        low_stock_products=low_stock,
        total_customers=total_customers,
        total_orders=total_orders,
        pending_orders=pending_orders,
        total_revenue=total_revenue,
        unread_notifications=unread_notifs,
    )
