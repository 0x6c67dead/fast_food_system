from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from ..database import get_db
from ..models.product import Category as CategoryModel
from ..schemas.product import Category, CategoryCreate

router = APIRouter(prefix="/categories", tags=["categories"])

@router.get("/", response_model=List[Category])
async def get_categories(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(CategoryModel))
    return result.scalars().all()

@router.post("/", response_model=Category)
async def create_category(category: CategoryCreate, db: AsyncSession = Depends(get_db)):
    db_category = CategoryModel(name=category.name)
    db.add(db_category)
    try:
        await db.commit()
        await db.refresh(db_category)
    except Exception:
        await db.rollback()
        raise HTTPException(status_code=400, detail="Category already exists")
    return db_category

@router.get("/{id}", response_model=Category)
async def get_category(id: int, db: AsyncSession = Depends(get_db)):
    db_category = await db.get(CategoryModel, id)
    if not db_category:
        raise HTTPException(status_code=404, detail="Category not found")
    return db_category

@router.delete("/{id}")
async def delete_category(id: int, db: AsyncSession = Depends(get_db)):
    db_category = await db.get(CategoryModel, id)
    if not db_category:
        raise HTTPException(status_code=404, detail="Category not found")
    await db.delete(db_category)
    await db.commit()
    return {"message": "Category deleted"}
