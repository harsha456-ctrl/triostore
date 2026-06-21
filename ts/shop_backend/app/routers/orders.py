from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.models.database import get_db, Order, OrderItem, Product, Customer, Notification, Admin
from app.schemas.schemas import OrderCreate, OrderOut, OrderStatusUpdate, NotificationOut
from app.utils.auth import get_current_admin

router = APIRouter(tags=["Orders & Notifications"])


def _create_order_notification(db: Session, order: Order, customer: Customer):
    """Create a push-style notification for admin when a purchase happens."""
    items_summary = ", ".join(
        f"{item.quantity}x {item.product.name}" for item in order.items
    )
    message = (
        f"🛒 NEW ORDER #{order.id} | Customer: {customer.name} ({customer.email}) | "
        f"Items: {items_summary} | Total: ₹{order.total_amount:.2f}"
    )
    notif = Notification(order_id=order.id, message=message)
    db.add(notif)
    db.commit()


# ── Orders ────────────────────────────────────────────

@router.post("/orders", response_model=OrderOut, summary="Place a new order (triggers admin notification)")
def place_order(data: OrderCreate, db: Session = Depends(get_db)):
    if data.customer_id:
        customer = db.query(Customer).filter(Customer.id == data.customer_id).first()
        if not customer:
            raise HTTPException(404, "Customer not found")
    else:
        if not data.customer_name or not data.customer_email:
            raise HTTPException(400, "customer_id or customer details (name and email) are required")
        
        # Search for customer by email
        customer = db.query(Customer).filter(Customer.email == data.customer_email).first()
        if not customer:
            # Create a guest customer account (without password/hashed_password)
            customer = Customer(
                name=data.customer_name,
                email=data.customer_email,
                phone=data.customer_phone or "",
                address=data.shipping_address,
                hashed_password=""
            )
            db.add(customer)
            db.flush()  # get customer.id

    # Validate products & check stock
    order_items = []
    total = 0.0
    for item_data in data.items:
        product = db.query(Product).filter(Product.id == item_data.product_id, Product.is_active == True).first()
        if not product:
            raise HTTPException(404, f"Product {item_data.product_id} not found or inactive")
        if product.stock_quantity < item_data.quantity:
            raise HTTPException(400, f"Insufficient stock for '{product.name}'. Available: {product.stock_quantity}")
        order_items.append((product, item_data.quantity))
        total += product.price * item_data.quantity

    # Create order
    order = Order(
        customer_id=customer.id,
        total_amount=total,
        shipping_address=data.shipping_address,
        status="pending",
    )
    db.add(order)
    db.flush()  # Get order.id

    # Create order items & deduct stock
    for product, qty in order_items:
        oi = OrderItem(order_id=order.id, product_id=product.id, quantity=qty, unit_price=product.price)
        db.add(oi)
        product.stock_quantity -= qty

    db.commit()
    db.refresh(order)

    # Trigger admin notification
    _create_order_notification(db, order, customer)

    return order


@router.get("/orders", response_model=List[OrderOut], summary="Admin: list all orders")
def list_orders(
    status: Optional[str] = None,
    customer_id: Optional[int] = None,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin),
):
    q = db.query(Order)
    if status:
        q = q.filter(Order.status == status)
    if customer_id:
        q = q.filter(Order.customer_id == customer_id)
    return q.order_by(Order.created_at.desc()).all()


@router.get("/orders/{order_id}", response_model=OrderOut, summary="Admin: get order details")
def get_order(order_id: int, db: Session = Depends(get_db), admin: Admin = Depends(get_current_admin)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(404, "Order not found")
    return order


@router.patch("/orders/{order_id}/status", response_model=OrderOut, summary="Admin: update order status")
def update_order_status(
    order_id: int,
    data: OrderStatusUpdate,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin),
):
    valid_statuses = ["pending", "confirmed", "shipped", "delivered", "cancelled"]
    if data.status not in valid_statuses:
        raise HTTPException(400, f"Invalid status. Choose from: {valid_statuses}")

    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(404, "Order not found")

    # If cancelling, restore stock
    if data.status == "cancelled" and order.status != "cancelled":
        for item in order.items:
            item.product.stock_quantity += item.quantity

    order.status = data.status
    db.commit()
    db.refresh(order)
    return order


# ── Notifications ─────────────────────────────────────

@router.get("/notifications", response_model=List[NotificationOut], summary="Admin: get all notifications")
def get_notifications(
    unread_only: bool = False,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin),
):
    q = db.query(Notification)
    if unread_only:
        q = q.filter(Notification.is_read == False)
    return q.order_by(Notification.created_at.desc()).all()


@router.patch("/notifications/{notif_id}/read", summary="Admin: mark notification as read")
def mark_read(notif_id: int, db: Session = Depends(get_db), admin: Admin = Depends(get_current_admin)):
    n = db.query(Notification).filter(Notification.id == notif_id).first()
    if not n:
        raise HTTPException(404, "Notification not found")
    n.is_read = True
    db.commit()
    return {"message": "Marked as read"}


@router.patch("/notifications/read-all", summary="Admin: mark all notifications as read")
def mark_all_read(db: Session = Depends(get_db), admin: Admin = Depends(get_current_admin)):
    db.query(Notification).filter(Notification.is_read == False).update({"is_read": True})
    db.commit()
    return {"message": "All notifications marked as read"}
