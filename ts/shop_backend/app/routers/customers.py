from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.models.database import get_db, Customer, Admin
from app.schemas.schemas import CustomerCreate, CustomerUpdate, CustomerOut
from app.utils.auth import get_current_admin, hash_password

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.post("", response_model=CustomerOut, summary="Register a new customer")
def create_customer(data: CustomerCreate, db: Session = Depends(get_db)):
    if db.query(Customer).filter(Customer.email == data.email).first():
        raise HTTPException(400, "Email already registered")
    customer = Customer(
        name=data.name,
        email=data.email,
        phone=data.phone,
        address=data.address,
        hashed_password=hash_password(data.password),
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


@router.get("", response_model=List[CustomerOut], summary="Admin: list all customers")
def list_customers(
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin),
):
    q = db.query(Customer)
    if search:
        q = q.filter(
            Customer.name.ilike(f"%{search}%") | Customer.email.ilike(f"%{search}%")
        )
    if is_active is not None:
        q = q.filter(Customer.is_active == is_active)
    return q.order_by(Customer.created_at.desc()).all()


@router.get("/{customer_id}", response_model=CustomerOut, summary="Admin: get customer detail")
def get_customer(customer_id: int, db: Session = Depends(get_db), admin: Admin = Depends(get_current_admin)):
    c = db.query(Customer).filter(Customer.id == customer_id).first()
    if not c:
        raise HTTPException(404, "Customer not found")
    return c


@router.put("/{customer_id}", response_model=CustomerOut, summary="Admin: update customer")
def update_customer(
    customer_id: int,
    data: CustomerUpdate,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin),
):
    c = db.query(Customer).filter(Customer.id == customer_id).first()
    if not c:
        raise HTTPException(404, "Customer not found")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(c, field, value)
    db.commit()
    db.refresh(c)
    return c


@router.delete("/{customer_id}", summary="Admin: delete customer")
def delete_customer(customer_id: int, db: Session = Depends(get_db), admin: Admin = Depends(get_current_admin)):
    c = db.query(Customer).filter(Customer.id == customer_id).first()
    if not c:
        raise HTTPException(404, "Customer not found")
    db.delete(c)
    db.commit()
    return {"message": "Customer deleted"}
