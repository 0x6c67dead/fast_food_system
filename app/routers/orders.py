from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import List, Union, Optional
import random
import string
from ..database import get_db
from ..models.order import Order as OrderModel, OrderItem as OrderItemModel, OrderStatus
from ..models.product import Item as ItemModel
from ..schemas.order import Order, OrderCreate, ClientViewResponse, KitchenViewResponse

router = APIRouter(prefix="/orders", tags=["orders"])

def generate_order_code():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

@router.get("/", response_model=Union[List[Order], ClientViewResponse, KitchenViewResponse])
async def get_orders(
    view: Optional[str] = Query(None, enum=["client", "kitchen"]),
    db: AsyncSession = Depends(get_db)
):
    # Fetch orders with their items
    stmt = select(OrderModel).options(selectinload(OrderModel.items))
    result = await db.execute(stmt)
    orders = result.scalars().all()

    if view == "client":
        # Client view: 'preparing' and 'pending' combined as 'preparing', only code
        preparing_list = [
            {"code": o.code} for o in orders 
            if o.status in [OrderStatus.PENDING, OrderStatus.PREPARING]
        ]
        return {"preparing": preparing_list}

    if view == "kitchen":
        # Kitchen view: pending, preparing, ready separated
        return {
            "pending": [o for o in orders if o.status == OrderStatus.PENDING],
            "preparing": [o for o in orders if o.status == OrderStatus.PREPARING],
            "ready": [o for o in orders if o.status == OrderStatus.READY]
        }

    return orders

@router.post("/", response_model=Order)
async def create_order(order_in: OrderCreate, db: AsyncSession = Depends(get_db)):
    # Generate unique code
    code = generate_order_code()
    
    db_order = OrderModel(code=code, status=order_in.status)
    db.add(db_order)
    await db.flush() # Get ID
    
    for item_in in order_in.items:
        # Get item price
        item = await db.get(ItemModel, item_in.item_id)
        if not item:
            raise HTTPException(status_code=404, detail=f"Item {item_in.item_id} not found")
        
        db_order_item = OrderItemModel(
            order_id=db_order.id,
            item_id=item_in.item_id,
            quantity=item_in.quantity,
            item_price=item.price
        )
        db.add(db_order_item)
    
    await db.commit()
    # Refresh with items
    stmt = select(OrderModel).where(OrderModel.id == db_order.id).options(selectinload(OrderModel.items))
    result = await db.execute(stmt)
    return result.scalar_one()

@router.get("/{id}", response_model=Order)
async def get_order(id: int, db: AsyncSession = Depends(get_db)):
    stmt = select(OrderModel).where(OrderModel.id == id).options(selectinload(OrderModel.items))
    result = await db.execute(stmt)
    db_order = result.scalar_one_or_none()
    if not db_order:
        raise HTTPException(status_code=404, detail="Order not found")
    return db_order

@router.patch("/{id}/status", response_model=Order)
async def update_order_status(id: int, status: OrderStatus, db: AsyncSession = Depends(get_db)):
    db_order = await db.get(OrderModel, id)
    if not db_order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    db_order.status = status
    await db.commit()
    
    # Refresh with items
    stmt = select(OrderModel).where(OrderModel.id == id).options(selectinload(OrderModel.items))
    result = await db.execute(stmt)
    return result.scalar_one()

@router.delete("/{id}")
async def delete_order(id: int, db: AsyncSession = Depends(get_db)):
    db_order = await db.get(OrderModel, id)
    if not db_order:
        raise HTTPException(status_code=404, detail="Order not found")
    await db.delete(db_order)
    await db.commit()
    return {"message": "Order deleted"}
