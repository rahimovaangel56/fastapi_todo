from fastapi import APIRouter, HTTPException, Depends, status
from typing import List
import schemas
from crud import CategoryRepository
from database import database

router = APIRouter(
    prefix="/categories",
    tags=["categories"],
)

async def get_repository():
    return CategoryRepository(database)

@router.get("/", response_model=List[schemas.CategoryResponse])
async def get_categories(
    repo: CategoryRepository = Depends(get_repository)
):
    """Получить все категории"""
    categories = await repo.get_all()
    return categories

@router.get("/{category_id}", response_model=schemas.CategoryResponse)
async def get_category(
    category_id: int,
    repo: CategoryRepository = Depends(get_repository)
):
    """Получить категорию по ID"""
    category = await repo.get_by_id(category_id)
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with id {category_id} not found"
        )
    return category

@router.post("/", response_model=schemas.CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
    category: schemas.CategoryCreate,
    repo: CategoryRepository = Depends(get_repository)
):
    """Создать новую категорию"""
    category_id = await repo.create(category)
    created_category = await repo.get_by_id(category_id)
    return created_category

@router.put("/{category_id}", response_model=schemas.CategoryResponse)
async def update_category(
    category_id: int,
    category: schemas.CategoryUpdate,
    repo: CategoryRepository = Depends(get_repository)
):
    """Обновить категорию"""
    updated = await repo.update(category_id, category)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with id {category_id} not found"
        )
    
    updated_category = await repo.get_by_id(category_id)
    return updated_category

@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
    category_id: int,
    repo: CategoryRepository = Depends(get_repository)
):
    """Удалить категорию"""
    deleted = await repo.delete(category_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category with id {category_id} not found"
        )