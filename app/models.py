import enum
from datetime import datetime

from sqlalchemy import Column, DateTime, Enum, Integer, Numeric, String

from app.database import Base


class StatusProduto(str, enum.Enum):
    DISPONIVEL = "DISPONIVEL"
    INDISPONIVEL = "INDISPONIVEL"


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(60), unique=True, nullable=False, index=True)
    nome = Column(String(120), nullable=False)
    preco = Column(Numeric(10, 2), nullable=False)
    data_cadastro = Column(DateTime, default=datetime.utcnow, nullable=False)
    status = Column(
        Enum(StatusProduto, name="status_produto"),
        nullable=False,
        default=StatusProduto.DISPONIVEL,
    )
    admin_email = Column(String(255), nullable=False)
