"""
Pydantic Schemas 定義 - 用於 API 請求和回應的資料驗證
"""
from pydantic import BaseModel, Field, HttpUrl
from typing import List, Optional


# ===== Ingredient Schemas =====

class IngredientBase(BaseModel):
    """食材基礎 Schema"""
    name: str = Field(..., min_length=1, max_length=100, description="食材名稱")
    category: str = Field(..., min_length=1, max_length=50, description="食材分類")
    common_names: List[str] = Field(default=[], description="別名列表")


class IngredientCreate(IngredientBase):
    """建立食材的 Schema"""
    pass


class Ingredient(IngredientBase):
    """食材回應 Schema"""
    id: int

    class Config:
        from_attributes = True


# ===== RecipeIngredient Schemas =====

class RecipeIngredientBase(BaseModel):
    """料理-食材關聯基礎 Schema"""
    ingredient_id: int
    amount: str = Field(..., min_length=1, max_length=100, description="數量")
    is_required: bool = Field(default=True, description="是否必需")


class RecipeIngredientCreate(RecipeIngredientBase):
    """建立料理-食材關聯的 Schema"""
    pass


class RecipeIngredient(RecipeIngredientBase):
    """料理-食材關聯回應 Schema（含食材詳細資訊）"""
    id: int
    ingredient: Ingredient

    class Config:
        from_attributes = True


class RecipeIngredientSimple(BaseModel):
    """簡化版料理-食材關聯（只含名稱和數量）"""
    name: str
    amount: str
    is_required: bool

    class Config:
        from_attributes = True


# ===== Recipe Schemas =====

class RecipeBase(BaseModel):
    """料理基礎 Schema"""
    name: str = Field(..., min_length=1, max_length=200, description="料理名稱")
    description: Optional[str] = Field(None, description="料理描述")
    difficulty: str = Field(..., description="難度：簡單、中等、困難")
    cooking_time: int = Field(..., gt=0, description="烹飪時間（分鐘）")
    servings: int = Field(default=2, gt=0, description="份量（幾人份）")
    steps: List[str] = Field(..., min_items=1, description="烹飪步驟列表")
    youtube_url: Optional[str] = Field(None, description="YouTube 影片連結")
    image_url: Optional[str] = Field(None, description="料理圖片 URL")


class RecipeCreate(RecipeBase):
    """建立料理的 Schema"""
    ingredients: List[RecipeIngredientCreate] = Field(..., min_items=1, description="所需食材列表")


class Recipe(RecipeBase):
    """料理回應 Schema（含食材詳細資訊）"""
    id: int
    recipe_ingredients: List[RecipeIngredient] = Field(default=[], description="食材列表")

    class Config:
        from_attributes = True


class RecipeSimple(BaseModel):
    """簡化版料理資訊（用於列表顯示）"""
    id: int
    name: str
    description: Optional[str]
    difficulty: str
    cooking_time: int
    servings: int
    image_url: Optional[str]

    class Config:
        from_attributes = True


class RecipeDetail(RecipeBase):
    """詳細料理資訊（含簡化的食材列表）"""
    id: int
    ingredients: List[RecipeIngredientSimple]

    class Config:
        from_attributes = True


# ===== Search Schemas =====

class RecipeSearchRequest(BaseModel):
    """搜尋料理請求 Schema"""
    ingredient_ids: List[int] = Field(..., min_items=1, description="已選擇的食材 ID 列表")


class RecipeMatch(BaseModel):
    """料理匹配結果"""
    recipe: RecipeSimple
    match_percentage: float = Field(..., ge=0, le=100, description="匹配百分比")
    missing_ingredients: List[Ingredient] = Field(default=[], description="缺少的食材")
    is_exact_match: bool = Field(..., description="是否完全匹配")


class RecipeSearchResponse(BaseModel):
    """搜尋料理回應 Schema"""
    exact_matches: List[RecipeMatch] = Field(default=[], description="完全匹配的料理")
    partial_matches: List[RecipeMatch] = Field(default=[], description="部分匹配的料理")
    total_exact: int = Field(..., description="完全匹配數量")
    total_partial: int = Field(..., description="部分匹配數量")


# ===== Category Response =====

class IngredientsByCategory(BaseModel):
    """依分類分組的食材"""
    vegetables: List[Ingredient] = Field(default=[], description="蔬菜類")
    meat: List[Ingredient] = Field(default=[], description="肉類")
    seafood: List[Ingredient] = Field(default=[], description="海鮮類")
    seasonings: List[Ingredient] = Field(default=[], description="調味料")
    staples: List[Ingredient] = Field(default=[], description="主食")
    others: List[Ingredient] = Field(default=[], description="其他")
