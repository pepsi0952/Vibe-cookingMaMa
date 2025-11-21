"""
食材相關 API 路由
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app import crud, schemas
from app.database import get_db

router = APIRouter(prefix="/api/ingredients", tags=["ingredients"])


@router.get("/", response_model=List[schemas.Ingredient])
def get_all_ingredients(
    skip: int = 0,
    limit: int = 1000,
    db: Session = Depends(get_db)
):
    """
    取得所有食材列表

    - **skip**: 跳過前 N 筆資料（分頁用）
    - **limit**: 限制回傳筆數
    """
    ingredients = crud.get_ingredients(db, skip=skip, limit=limit)
    return ingredients


@router.get("/by-category", response_model=schemas.IngredientsByCategory)
def get_ingredients_by_category(db: Session = Depends(get_db)):
    """
    取得依分類分組的食材列表

    回傳格式：
    ```json
    {
        "vegetables": [...],
        "meat": [...],
        "seafood": [...],
        "seasonings": [...],
        "staples": [...],
        "others": [...]
    }
    ```
    """
    ingredients_by_category = crud.get_ingredients_by_category(db)
    return ingredients_by_category


@router.get("/{ingredient_id}", response_model=schemas.Ingredient)
def get_ingredient(ingredient_id: int, db: Session = Depends(get_db)):
    """
    取得單一食材詳細資訊

    - **ingredient_id**: 食材 ID
    """
    ingredient = crud.get_ingredient(db, ingredient_id=ingredient_id)
    if ingredient is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"找不到 ID 為 {ingredient_id} 的食材"
        )
    return ingredient


@router.post("/", response_model=schemas.Ingredient, status_code=status.HTTP_201_CREATED)
def create_ingredient(
    ingredient: schemas.IngredientCreate,
    db: Session = Depends(get_db)
):
    """
    建立新食材

    - **name**: 食材名稱（必填，唯一）
    - **category**: 食材分類（必填）
    - **common_names**: 別名列表（選填）
    """
    # 檢查是否已存在相同名稱的食材
    existing = crud.get_ingredient_by_name(db, name=ingredient.name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"食材 '{ingredient.name}' 已存在"
        )

    return crud.create_ingredient(db=db, ingredient=ingredient)
