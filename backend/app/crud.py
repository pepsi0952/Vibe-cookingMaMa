"""
CRUD 操作 - 資料庫查詢和業務邏輯
"""
from sqlalchemy.orm import Session, joinedload
from typing import List, Dict, Optional
from app import models, schemas


# ===== Ingredient CRUD =====

def get_ingredient(db: Session, ingredient_id: int) -> Optional[models.Ingredient]:
    """取得單一食材"""
    return db.query(models.Ingredient).filter(models.Ingredient.id == ingredient_id).first()


def get_ingredient_by_name(db: Session, name: str) -> Optional[models.Ingredient]:
    """依名稱取得食材"""
    return db.query(models.Ingredient).filter(models.Ingredient.name == name).first()


def get_ingredients(db: Session, skip: int = 0, limit: int = 1000) -> List[models.Ingredient]:
    """取得所有食材"""
    return db.query(models.Ingredient).offset(skip).limit(limit).all()


def get_ingredients_by_category(db: Session) -> Dict[str, List[models.Ingredient]]:
    """依分類取得食材"""
    all_ingredients = get_ingredients(db)

    # 分類映射
    category_map = {
        "蔬菜": "vegetables",
        "肉類": "meat",
        "海鮮": "seafood",
        "調味料": "seasonings",
        "主食": "staples",
        "其他": "others"
    }

    result = {
        "vegetables": [],
        "meat": [],
        "seafood": [],
        "seasonings": [],
        "staples": [],
        "others": []
    }

    for ingredient in all_ingredients:
        category_key = category_map.get(ingredient.category, "others")
        result[category_key].append(ingredient)

    return result


def create_ingredient(db: Session, ingredient: schemas.IngredientCreate) -> models.Ingredient:
    """建立食材"""
    db_ingredient = models.Ingredient(
        name=ingredient.name,
        category=ingredient.category,
        common_names=ingredient.common_names
    )
    db.add(db_ingredient)
    db.commit()
    db.refresh(db_ingredient)
    return db_ingredient


# ===== Recipe CRUD =====

def get_recipe(db: Session, recipe_id: int) -> Optional[models.Recipe]:
    """取得單一料理（含食材詳細資訊）"""
    return db.query(models.Recipe)\
        .options(joinedload(models.Recipe.recipe_ingredients).joinedload(models.RecipeIngredient.ingredient))\
        .filter(models.Recipe.id == recipe_id)\
        .first()


def get_recipe_by_name(db: Session, name: str) -> Optional[models.Recipe]:
    """依名稱取得料理"""
    return db.query(models.Recipe).filter(models.Recipe.name == name).first()


def get_recipes(db: Session, skip: int = 0, limit: int = 100) -> List[models.Recipe]:
    """取得所有料理（不含食材詳細資訊）"""
    return db.query(models.Recipe).offset(skip).limit(limit).all()


def create_recipe(db: Session, recipe: schemas.RecipeCreate) -> models.Recipe:
    """建立料理（含食材關聯）"""
    # 建立料理
    db_recipe = models.Recipe(
        name=recipe.name,
        description=recipe.description,
        difficulty=recipe.difficulty,
        cooking_time=recipe.cooking_time,
        servings=recipe.servings,
        steps=recipe.steps,
        youtube_url=recipe.youtube_url,
        image_url=recipe.image_url
    )
    db.add(db_recipe)
    db.flush()  # 取得 recipe_id 但不提交

    # 建立食材關聯
    for ingredient in recipe.ingredients:
        db_recipe_ingredient = models.RecipeIngredient(
            recipe_id=db_recipe.id,
            ingredient_id=ingredient.ingredient_id,
            amount=ingredient.amount,
            is_required=ingredient.is_required
        )
        db.add(db_recipe_ingredient)

    db.commit()
    db.refresh(db_recipe)
    return db_recipe


# ===== Recipe Search Logic =====

def search_recipes_by_ingredients(
    db: Session,
    ingredient_ids: List[int],
    match_threshold: float = 0.5
) -> schemas.RecipeSearchResponse:
    """
    根據選擇的食材搜尋料理

    Args:
        db: 資料庫 session
        ingredient_ids: 使用者選擇的食材 ID 列表
        match_threshold: 匹配度閾值（0.0-1.0），低於此值的不顯示

    Returns:
        RecipeSearchResponse: 包含完全匹配和部分匹配的料理
    """
    selected_ingredient_set = set(ingredient_ids)
    exact_matches = []
    partial_matches = []

    # 取得所有料理及其食材
    all_recipes = db.query(models.Recipe)\
        .options(joinedload(models.Recipe.recipe_ingredients).joinedload(models.RecipeIngredient.ingredient))\
        .all()

    for recipe in all_recipes:
        # 取得此料理所需的必需食材
        required_ingredients = [
            ri for ri in recipe.recipe_ingredients
            if ri.is_required
        ]

        if not required_ingredients:
            continue

        # 計算匹配度
        required_ids = set(ri.ingredient_id for ri in required_ingredients)
        matched_ids = required_ids & selected_ingredient_set
        missing_ids = required_ids - selected_ingredient_set

        match_percentage = (len(matched_ids) / len(required_ids)) * 100 if required_ids else 0

        # 如果匹配度太低，跳過
        if match_percentage < (match_threshold * 100):
            continue

        # 取得缺少的食材詳細資訊
        missing_ingredients = [
            ri.ingredient for ri in required_ingredients
            if ri.ingredient_id in missing_ids
        ]

        # 建立 RecipeSimple
        recipe_simple = schemas.RecipeSimple(
            id=recipe.id,
            name=recipe.name,
            description=recipe.description,
            difficulty=recipe.difficulty,
            cooking_time=recipe.cooking_time,
            servings=recipe.servings,
            image_url=recipe.image_url
        )

        # 建立 RecipeMatch
        recipe_match = schemas.RecipeMatch(
            recipe=recipe_simple,
            match_percentage=match_percentage,
            missing_ingredients=missing_ingredients,
            is_exact_match=(len(missing_ids) == 0)
        )

        # 分類為完全匹配或部分匹配
        if recipe_match.is_exact_match:
            exact_matches.append(recipe_match)
        else:
            partial_matches.append(recipe_match)

    # 排序：完全匹配依料理名稱，部分匹配依匹配度（高到低）
    exact_matches.sort(key=lambda x: x.recipe.name)
    partial_matches.sort(key=lambda x: x.match_percentage, reverse=True)

    return schemas.RecipeSearchResponse(
        exact_matches=exact_matches,
        partial_matches=partial_matches,
        total_exact=len(exact_matches),
        total_partial=len(partial_matches)
    )


def get_recipe_detail(db: Session, recipe_id: int) -> Optional[schemas.RecipeDetail]:
    """
    取得料理詳細資訊（含食材列表）
    """
    recipe = get_recipe(db, recipe_id)
    if not recipe:
        return None

    # 轉換食材資訊為簡化格式
    ingredients = [
        schemas.RecipeIngredientSimple(
            name=ri.ingredient.name,
            amount=ri.amount,
            is_required=ri.is_required
        )
        for ri in recipe.recipe_ingredients
    ]

    return schemas.RecipeDetail(
        id=recipe.id,
        name=recipe.name,
        description=recipe.description,
        difficulty=recipe.difficulty,
        cooking_time=recipe.cooking_time,
        servings=recipe.servings,
        steps=recipe.steps,
        youtube_url=recipe.youtube_url,
        image_url=recipe.image_url,
        ingredients=ingredients
    )
