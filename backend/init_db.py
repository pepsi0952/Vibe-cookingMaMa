"""
資料庫初始化腳本
載入初始食材和料理資料
"""
import json
import os
from pathlib import Path
from app.database import SessionLocal, init_db
from app import models

# 取得專案根目錄
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"


def load_json(filename: str):
    """載入 JSON 檔案"""
    filepath = DATA_DIR / filename
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def clear_database(db):
    """清空資料庫"""
    print("清空現有資料...")
    db.query(models.RecipeIngredient).delete()
    db.query(models.Recipe).delete()
    db.query(models.Ingredient).delete()
    db.commit()
    print("✓ 資料庫已清空")


def load_ingredients(db):
    """載入食材資料"""
    print("\n載入食材資料...")
    ingredients_data = load_json("ingredients.json")

    ingredient_map = {}  # 用於後續查找 ingredient_id

    for item in ingredients_data:
        ingredient = models.Ingredient(
            name=item["name"],
            category=item["category"],
            common_names=item.get("common_names", [])
        )
        db.add(ingredient)
        db.flush()  # 取得 ID
        ingredient_map[item["name"]] = ingredient.id

    db.commit()
    print(f"✓ 已載入 {len(ingredients_data)} 種食材")

    return ingredient_map


def load_recipes(db, ingredient_map):
    """載入料理資料"""
    print("\n載入料理資料...")
    recipes_data = load_json("recipes.json")

    success_count = 0
    error_count = 0

    for item in recipes_data:
        try:
            # 建立料理
            recipe = models.Recipe(
                name=item["name"],
                description=item.get("description"),
                difficulty=item["difficulty"],
                cooking_time=item["cooking_time"],
                servings=item.get("servings", 2),
                steps=item["steps"],
                youtube_url=item.get("youtube_url"),
                image_url=item.get("image_url")
            )
            db.add(recipe)
            db.flush()  # 取得 recipe_id

            # 建立料理-食材關聯
            for ingredient_data in item["ingredients"]:
                ingredient_name = ingredient_data["name"]

                # 查找食材 ID
                if ingredient_name not in ingredient_map:
                    print(f"  ⚠ 警告：找不到食材 '{ingredient_name}'，跳過料理 '{item['name']}'")
                    db.rollback()
                    error_count += 1
                    break

                recipe_ingredient = models.RecipeIngredient(
                    recipe_id=recipe.id,
                    ingredient_id=ingredient_map[ingredient_name],
                    amount=ingredient_data["amount"],
                    is_required=ingredient_data.get("is_required", True)
                )
                db.add(recipe_ingredient)
            else:
                # 如果沒有 break（所有食材都找到了），提交此料理
                db.commit()
                success_count += 1
                print(f"  ✓ {item['name']}")

        except Exception as e:
            print(f"  ✗ 錯誤：無法載入料理 '{item['name']}': {str(e)}")
            db.rollback()
            error_count += 1

    print(f"\n✓ 成功載入 {success_count} 道料理")
    if error_count > 0:
        print(f"✗ {error_count} 道料理載入失敗")


def main():
    """主程式"""
    print("=" * 50)
    print("好好做飯 - 資料庫初始化")
    print("=" * 50)

    # 初始化資料庫（建立資料表）
    print("\n初始化資料庫結構...")
    init_db()
    print("✓ 資料表已建立")

    # 建立 session
    db = SessionLocal()

    try:
        # 清空現有資料
        clear_database(db)

        # 載入食材
        ingredient_map = load_ingredients(db)

        # 載入料理
        load_recipes(db, ingredient_map)

        print("\n" + "=" * 50)
        print("資料庫初始化完成！")
        print("=" * 50)
        print("\n您現在可以啟動 API 伺服器：")
        print("  cd backend")
        print("  uvicorn app.main:app --reload")
        print("\nAPI 文件位於：http://localhost:8000/docs")

    except Exception as e:
        print(f"\n✗ 初始化過程發生錯誤：{str(e)}")
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
