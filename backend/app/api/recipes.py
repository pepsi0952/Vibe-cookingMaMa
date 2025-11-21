"""
料理相關 API 路由
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app import crud, schemas
from app.database import get_db

router = APIRouter(prefix="/api/recipes", tags=["recipes"])


@router.get("/", response_model=List[schemas.RecipeSimple])
def get_all_recipes(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    取得所有料理列表（簡化版，不含食材詳情）

    - **skip**: 跳過前 N 筆資料（分頁用）
    - **limit**: 限制回傳筆數
    """
    recipes = crud.get_recipes(db, skip=skip, limit=limit)
    return recipes


@router.get("/{recipe_id}", response_model=schemas.RecipeDetail)
def get_recipe(recipe_id: int, db: Session = Depends(get_db)):
    """
    取得單一料理的完整資訊（含食材、步驟、影片連結等）

    - **recipe_id**: 料理 ID
    """
    recipe_detail = crud.get_recipe_detail(db, recipe_id=recipe_id)
    if recipe_detail is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"找不到 ID 為 {recipe_id} 的料理"
        )
    return recipe_detail


@router.post("/search", response_model=schemas.RecipeSearchResponse)
def search_recipes(
    search_request: schemas.RecipeSearchRequest,
    match_threshold: float = 0.5,
    db: Session = Depends(get_db)
):
    """
    根據選擇的食材搜尋可製作的料理

    - **ingredient_ids**: 使用者選擇的食材 ID 列表
    - **match_threshold**: 匹配度閾值（0.0-1.0），預設 0.5（50%）

    回傳結果分為：
    - **exact_matches**: 完全匹配的料理（擁有所有必需食材）
    - **partial_matches**: 部分匹配的料理（缺少部分食材，但匹配度超過閾值）
    """
    if not search_request.ingredient_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="請至少選擇一種食材"
        )

    # 驗證匹配度閾值
    if not 0 <= match_threshold <= 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="匹配度閾值必須在 0.0 到 1.0 之間"
        )

    # 搜尋料理
    search_results = crud.search_recipes_by_ingredients(
        db,
        ingredient_ids=search_request.ingredient_ids,
        match_threshold=match_threshold
    )

    return search_results


@router.post("/", response_model=schemas.Recipe, status_code=status.HTTP_201_CREATED)
def create_recipe(
    recipe: schemas.RecipeCreate,
    db: Session = Depends(get_db)
):
    """
    建立新料理（含食材關聯）

    - **name**: 料理名稱（必填，唯一）
    - **description**: 料理描述（選填）
    - **difficulty**: 難度（必填）：簡單、中等、困難
    - **cooking_time**: 烹飪時間（必填，分鐘）
    - **servings**: 份量（選填，預設 2 人份）
    - **steps**: 烹飪步驟列表（必填）
    - **youtube_url**: YouTube 影片連結（選填）
    - **image_url**: 料理圖片 URL（選填）
    - **ingredients**: 所需食材列表（必填，至少一種）
    """
    # 檢查是否已存在相同名稱的料理
    existing = crud.get_recipe_by_name(db, name=recipe.name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"料理 '{recipe.name}' 已存在"
        )

    # 驗證難度值
    valid_difficulties = ["簡單", "中等", "困難"]
    if recipe.difficulty not in valid_difficulties:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"難度必須是以下其中之一：{', '.join(valid_difficulties)}"
        )

    # 驗證所有食材是否存在
    for ingredient in recipe.ingredients:
        db_ingredient = crud.get_ingredient(db, ingredient_id=ingredient.ingredient_id)
        if not db_ingredient:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"找不到 ID 為 {ingredient.ingredient_id} 的食材"
            )

    return crud.create_recipe(db=db, recipe=recipe)
