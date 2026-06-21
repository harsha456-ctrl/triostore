import os, shutil, uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.models.database import get_db, Product, Category, Admin
from app.schemas.schemas import ProductCreate, ProductUpdate, ProductOut, CategoryCreate, CategoryOut
from app.utils.auth import get_current_admin, get_current_admin_optional

router = APIRouter(tags=["Products & Stock"])

UPLOAD_DIR = "uploads/products"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ── Categories ────────────────────────────────────────

@router.post("/categories", response_model=CategoryOut, summary="Create category")
def create_category(data: CategoryCreate, db: Session = Depends(get_db), admin: Admin = Depends(get_current_admin)):
    cat = Category(**data.model_dump())
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


@router.get("/categories", response_model=List[CategoryOut], summary="List all categories")
def list_categories(db: Session = Depends(get_db)):
    return db.query(Category).all()


@router.delete("/categories/{cat_id}", summary="Delete category")
def delete_category(cat_id: int, db: Session = Depends(get_db), admin: Admin = Depends(get_current_admin)):
    cat = db.query(Category).filter(Category.id == cat_id).first()
    if not cat:
        raise HTTPException(404, "Category not found")
    db.delete(cat)
    db.commit()
    return {"message": "Category deleted"}


# ── Products ──────────────────────────────────────────

@router.post("/products", response_model=ProductOut, summary="Add new product")
def create_product(
    name: str = Form(...),
    description: str = Form(""),
    price: float = Form(...),
    stock_quantity: int = Form(...),
    category_id: Optional[int] = Form(None),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin),
):
    image_url = None
    if image:
        ext = image.filename.split(".")[-1]
        filename = f"{uuid.uuid4()}.{ext}"
        path = os.path.join(UPLOAD_DIR, filename)
        with open(path, "wb") as f:
            shutil.copyfileobj(image.file, f)
        image_url = f"/{UPLOAD_DIR}/{filename}"

    product = Product(
        name=name,
        description=description,
        price=price,
        stock_quantity=stock_quantity,
        category_id=category_id,
        image_url=image_url,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.get("/products", response_model=List[ProductOut], summary="List all products with stock")
def list_products(
    low_stock: Optional[bool] = None,
    category_id: Optional[int] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    admin: Optional[Admin] = Depends(get_current_admin_optional),
):
    q = db.query(Product)
    if not admin:
        q = q.filter(Product.is_active == True)
    else:
        if low_stock:
            q = q.filter(Product.stock_quantity <= 5)
    if category_id:
        q = q.filter(Product.category_id == category_id)
    if search:
        q = q.filter(Product.name.ilike(f"%{search}%"))
    return q.all()


@router.get("/products/{product_id}", response_model=ProductOut, summary="Get product details")
def get_product(product_id: int, db: Session = Depends(get_db), admin: Admin = Depends(get_current_admin)):
    p = db.query(Product).filter(Product.id == product_id).first()
    if not p:
        raise HTTPException(404, "Product not found")
    return p


@router.put("/products/{product_id}", response_model=ProductOut, summary="Update product details & price")
def update_product(
    product_id: int,
    data: ProductUpdate,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin),
):
    p = db.query(Product).filter(Product.id == product_id).first()
    if not p:
        raise HTTPException(404, "Product not found")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(p, field, value)
    db.commit()
    db.refresh(p)
    return p


@router.put("/products/{product_id}/image", response_model=ProductOut, summary="Change product image")
def update_product_image(
    product_id: int,
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin),
):
    p = db.query(Product).filter(Product.id == product_id).first()
    if not p:
        raise HTTPException(404, "Product not found")

    # Remove old image
    if p.image_url and os.path.exists(p.image_url.lstrip("/")):
        os.remove(p.image_url.lstrip("/"))

    ext = image.filename.split(".")[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    path = os.path.join(UPLOAD_DIR, filename)
    with open(path, "wb") as f:
        shutil.copyfileobj(image.file, f)

    p.image_url = f"/{UPLOAD_DIR}/{filename}"
    db.commit()
    db.refresh(p)
    return p


@router.patch("/products/{product_id}/stock", response_model=ProductOut, summary="Update stock quantity")
def update_stock(
    product_id: int,
    quantity: int,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin),
):
    p = db.query(Product).filter(Product.id == product_id).first()
    if not p:
        raise HTTPException(404, "Product not found")
    p.stock_quantity = quantity
    db.commit()
    db.refresh(p)
    return p


@router.delete("/products/{product_id}", summary="Delete product")
def delete_product(product_id: int, db: Session = Depends(get_db), admin: Admin = Depends(get_current_admin)):
    p = db.query(Product).filter(Product.id == product_id).first()
    if not p:
        raise HTTPException(404, "Product not found")
    db.delete(p)
    db.commit()
    return {"message": "Product deleted"}
