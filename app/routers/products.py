from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import require_role
from app.database import get_db
from app.models import Product
from app.schemas import ProductCreate, ProductOut

router = APIRouter(prefix="/products", tags=["products"])


@router.post("", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
def create_product(
    payload: ProductCreate,
    db: Session = Depends(get_db),
    user: dict = Depends(require_role("ADMIN")),
):
    email = user.get("email")
    if not email:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Token sem e-mail")

    product = Product(
        codigo=payload.codigo,
        nome=payload.nome,
        preco=payload.preco,
        status=payload.status,
        admin_email=email,
    )
    db.add(product)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Código já cadastrado")
    db.refresh(product)
    return product


@router.get("", response_model=list[ProductOut])
def list_products(
    db: Session = Depends(get_db),
    _: dict = Depends(require_role("ADMIN", "USER")),
):
    return db.query(Product).order_by(Product.id.desc()).all()


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    _: dict = Depends(require_role("ADMIN")),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Produto não encontrado")
    db.delete(product)
    db.commit()
