from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models import StatusProduto


class ProductBase(BaseModel):
    codigo: str = Field(min_length=1, max_length=60)
    nome: str = Field(min_length=1, max_length=120)
    preco: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    status: StatusProduto = StatusProduto.DISPONIVEL


class ProductCreate(ProductBase):
    pass


class ProductOut(ProductBase):
    id: int
    data_cadastro: datetime
    admin_email: str

    model_config = ConfigDict(from_attributes=True)
