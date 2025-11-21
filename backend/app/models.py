"""
SQLAlchemy 資料庫模型定義
"""
from sqlalchemy import Column, Integer, String, Text, ForeignKey, Boolean, JSON
from sqlalchemy.orm import relationship
from app.database import Base


class Ingredient(Base):
    """食材模型"""
    __tablename__ = "ingredients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    category = Column(String(50), nullable=False, index=True)  # 分類：蔬菜、肉類、海鮮等
    common_names = Column(JSON, default=list)  # 別名列表

    # 關聯到 RecipeIngredient
    recipe_ingredients = relationship("RecipeIngredient", back_populates="ingredient")

    def __repr__(self):
        return f"<Ingredient(id={self.id}, name={self.name}, category={self.category})>"


class Recipe(Base):
    """料理模型"""
    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)  # 料理描述
    difficulty = Column(String(20), nullable=False)  # 難度：簡單、中等、困難
    cooking_time = Column(Integer, nullable=False)  # 烹飪時間（分鐘）
    servings = Column(Integer, default=2)  # 份量（幾人份）
    steps = Column(JSON, nullable=False)  # 烹飪步驟列表
    youtube_url = Column(String(500), nullable=True)  # YouTube 影片連結
    image_url = Column(String(500), nullable=True)  # 料理圖片 URL

    # 關聯到 RecipeIngredient
    recipe_ingredients = relationship("RecipeIngredient", back_populates="recipe", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Recipe(id={self.id}, name={self.name}, difficulty={self.difficulty})>"


class RecipeIngredient(Base):
    """料理-食材關聯表"""
    __tablename__ = "recipe_ingredients"

    id = Column(Integer, primary_key=True, index=True)
    recipe_id = Column(Integer, ForeignKey("recipes.id"), nullable=False, index=True)
    ingredient_id = Column(Integer, ForeignKey("ingredients.id"), nullable=False, index=True)
    amount = Column(String(100), nullable=False)  # 數量（如：200g、2顆、適量）
    is_required = Column(Boolean, default=True)  # 是否必需

    # 關聯到 Recipe 和 Ingredient
    recipe = relationship("Recipe", back_populates="recipe_ingredients")
    ingredient = relationship("Ingredient", back_populates="recipe_ingredients")

    def __repr__(self):
        return f"<RecipeIngredient(recipe_id={self.recipe_id}, ingredient_id={self.ingredient_id}, amount={self.amount})>"
