"""Modelo único de pedido. Todo adaptador converte o formato do seu canal para estes modelos."""

from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, Field


class Canal(StrEnum):
    MERCADO_LIVRE = "mercadolivre"
    SHOPEE = "shopee"
    LOJA = "loja"


class Status(StrEnum):
    PAGO = "pago"
    PENDENTE = "pendente"
    CANCELADO = "cancelado"


class Pedido(BaseModel):
    """Pedido vindo de um canal de venda, já normalizado."""

    canal: Canal
    id_externo: str = Field(min_length=1)
    data: datetime
    cliente: str
    valor: Decimal = Field(ge=0)
    moeda: str = Field(default="BRL", min_length=3, max_length=3)
    status: Status


class PedidoErp(BaseModel):
    """Pedido como foi registrado no ERP (sempre em BRL)."""

    numero: str
    canal: Canal
    id_externo: str
    data: datetime
    valor: Decimal = Field(ge=0)
