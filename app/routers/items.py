from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from ..database import get_db
from ..models.product import Item as ItemModel
from ..schemas.product import Item, ItemCreate, ItemUpdate

router = APIRouter(prefix="/items", tags=["items"])

@router.get("/", response_model=List[Item])
async def get_items(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ItemModel))
    return result.scalars().all()

@router.post("/", response_model=Item)
async def create_item(item: ItemCreate, db: AsyncSession = Depends(get_db)):
    db_item = ItemModel(**item.model_dump())
    db.add(db_item)
    await db.commit()
    await db.refresh(db_item)
    return db_item

@router.get("/{id}", response_model=Item)
async def get_item(id: int, db: AsyncSession = Depends(get_db)):
    db_item = await db.get(ItemModel, id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    return db_item

@router.patch("/{id}", response_model=Item)
async def update_item(id: int, item_update: ItemUpdate, db: AsyncSession = Depends(get_db)):
    db_item = await db.get(ItemModel, id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    update_data = item_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_item, key, value)
    
    await db.commit()
    await db.refresh(db_item)
    return db_item

@router.delete("/{id}")
async def delete_item(id: int, db: AsyncSession = Depends(get_db)):
    db_item = await db.get(ItemModel, id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")
    await db.delete(db_item)
    await db.commit()
    return {"message": "Item deleted"}
