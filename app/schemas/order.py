from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import List, Dict, Optional
from ..models.order import OrderStatus

class OrderItemBase(BaseModel):
    item_id: int
    quantity: int

class OrderItemCreate(OrderItemBase):
    pass

class OrderItem(OrderItemBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    item_price: float

class OrderBase(BaseModel):
    status: OrderStatus = OrderStatus.PENDING

class OrderCreate(OrderBase):
    items: List[OrderItemCreate]

class Order(OrderBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    code: str
    created_at: datetime
    updated_at: datetime
    items: List[OrderItem]

# Special Views
class ClientOrderView(BaseModel):
    code: str

class ClientViewResponse(BaseModel):
    preparing: List[ClientOrderView]

class KitchenViewResponse(BaseModel):
    pending: List[Order]
    preparing: List[Order]
    ready: List[Order]
