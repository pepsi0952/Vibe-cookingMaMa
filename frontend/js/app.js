/**
 * 好好做飯 - 前端應用邏輯
 */

// ===== 設定區 =====
const API_BASE_URL = 'http://localhost:8000/api';
const STORAGE_KEY = 'selectedIngredients';

// 全域變數
let allIngredients = {};
let selectedIngredients = new Set();

// ===== 初始化 =====
$(document).ready(function() {
    console.log('應用程式已載入');

    // 從 localStorage 載入已選擇的食材
    loadSelectedFromStorage();

    // 載入食材列表
    loadIngredients();

    // 綁定事件
    bindEvents();
});

// ===== 從 localStorage 載入已選擇的食材 =====
function loadSelectedFromStorage() {
    try {
        const stored = localStorage.getItem(STORAGE_KEY);
        if (stored) {
            selectedIngredients = new Set(JSON.parse(stored));
            console.log('已載入已選擇的食材:', selectedIngredients.size, '種');
        }
    } catch (error) {
        console.error('載入已選擇的食材時發生錯誤:', error);
    }
}

// ===== 儲存已選擇的食材到 localStorage =====
function saveSelectedToStorage() {
    try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify([...selectedIngredients]));
    } catch (error) {
        console.error('儲存已選擇的食材時發生錯誤:', error);
    }
}

// ===== 綁定事件 =====
function bindEvents() {
    // 清除所有選擇
    $('#clear-all').click(function() {
        selectedIngredients.clear();
        saveSelectedToStorage();
        updateSelectedDisplay();
        $('.ingredient-checkbox input[type="checkbox"]').prop('checked', false);
    });

    // 搜尋料理
    $('#search-recipes').click(function() {
        searchRecipes();
    });

    // 點擊已選標籤移除食材
    $(document).on('click', '#selected-tags .badge', function() {
        const ingredientId = $(this).data('id');
        selectedIngredients.delete(ingredientId);
        saveSelectedToStorage();
        updateSelectedDisplay();
        $(`#ingredient-${ingredientId}`).prop('checked', false);
    });
}

// ===== 載入食材列表 =====
function loadIngredients() {
    console.log('開始載入食材...');
    $('#ingredients-loading').show();

    $.ajax({
        url: `${API_BASE_URL}/ingredients/by-category`,
        type: 'GET',
        success: function(data) {
            console.log('食材載入成功:', data);
            allIngredients = data;
            renderIngredients(data);
            $('#ingredients-loading').hide();
            $('#ingredientsAccordion').show();

            // 恢復已選擇的食材狀態
            selectedIngredients.forEach(id => {
                $(`#ingredient-${id}`).prop('checked', true);
            });
            updateSelectedDisplay();
        },
        error: function(xhr, status, error) {
            console.error('載入食材失敗:', error);
            $('#ingredients-loading').html(`
                <div class="alert alert-danger">
                    <i class="bi bi-exclamation-triangle"></i>
                    載入食材失敗，請確認後端 API 是否正常運作
                    <br><small>錯誤訊息: ${error}</small>
                </div>
            `);
        }
    });
}

// ===== 渲染食材列表 =====
function renderIngredients(data) {
    const categories = {
        'vegetables': '蔬菜類',
        'meat': '肉類',
        'seafood': '海鮮類',
        'seasonings': '調味料',
        'staples': '主食',
        'others': '其他'
    };

    for (const [key, categoryName] of Object.entries(categories)) {
        const ingredients = data[key] || [];
        const container = $(`#${key}-list`);
        container.empty();

        if (ingredients.length === 0) {
            container.html('<p class="text-muted">此分類暫無食材</p>');
            continue;
        }

        ingredients.forEach(ingredient => {
            const checkbox = $(`
                <div class="ingredient-checkbox">
                    <input type="checkbox"
                           id="ingredient-${ingredient.id}"
                           value="${ingredient.id}"
                           data-name="${ingredient.name}">
                    <label for="ingredient-${ingredient.id}">${ingredient.name}</label>
                </div>
            `);

            // 綁定勾選事件
            checkbox.find('input').change(function() {
                const id = parseInt($(this).val());
                const name = $(this).data('name');

                if ($(this).is(':checked')) {
                    selectedIngredients.add(id);
                    console.log('選擇食材:', name, '(ID:', id, ')');
                } else {
                    selectedIngredients.delete(id);
                    console.log('取消選擇食材:', name, '(ID:', id, ')');
                }

                saveSelectedToStorage();
                updateSelectedDisplay();
            });

            container.append(checkbox);
        });
    }
}

// ===== 更新已選擇的食材顯示 =====
function updateSelectedDisplay() {
    $('#selected-count').text(selectedIngredients.size);

    const tagsContainer = $('#selected-tags');
    tagsContainer.empty();

    if (selectedIngredients.size === 0) {
        tagsContainer.html('<p class="text-muted small">尚未選擇任何食材</p>');
        return;
    }

    // 找出已選擇的食材名稱
    const selectedNames = [];
    for (const [category, ingredients] of Object.entries(allIngredients)) {
        ingredients.forEach(ingredient => {
            if (selectedIngredients.has(ingredient.id)) {
                selectedNames.push({
                    id: ingredient.id,
                    name: ingredient.name
                });
            }
        });
    }

    // 顯示標籤
    selectedNames.forEach(item => {
        const badge = $(`
            <span class="badge bg-primary" data-id="${item.id}">
                ${item.name} <i class="bi bi-x"></i>
            </span>
        `);
        tagsContainer.append(badge);
    });
}

// ===== 搜尋料理 =====
function searchRecipes() {
    if (selectedIngredients.size === 0) {
        alert('請至少選擇一種食材');
        return;
    }

    console.log('開始搜尋料理，已選擇:', selectedIngredients.size, '種食材');

    // 隱藏歡迎訊息，顯示載入動畫
    $('#welcome-message').hide();
    $('#no-results').hide();
    $('#search-results').hide();
    $('#recipes-loading').show();

    // 滾動到料理區
    $('html, body').animate({
        scrollTop: $('#recipes').offset().top - 80
    }, 500);

    $.ajax({
        url: `${API_BASE_URL}/recipes/search`,
        type: 'POST',
        contentType: 'application/json',
        data: JSON.stringify({
            ingredient_ids: [...selectedIngredients]
        }),
        success: function(data) {
            console.log('搜尋結果:', data);
            $('#recipes-loading').hide();

            if (data.total_exact === 0 && data.total_partial === 0) {
                $('#no-results').show();
            } else {
                renderSearchResults(data);
                $('#search-results').show();
            }
        },
        error: function(xhr, status, error) {
            console.error('搜尋料理失敗:', error);
            $('#recipes-loading').hide();
            alert('搜尋料理時發生錯誤，請稍後再試');
        }
    });
}

// ===== 渲染搜尋結果 =====
function renderSearchResults(data) {
    // 完全匹配
    $('#exact-count').text(data.total_exact);
    const exactContainer = $('#exact-matches');
    exactContainer.empty();

    if (data.total_exact > 0) {
        $('#exact-matches-section').show();
        data.exact_matches.forEach(match => {
            const card = createRecipeCard(match, true);
            exactContainer.append(card);
        });
    } else {
        $('#exact-matches-section').hide();
    }

    // 部分匹配
    $('#partial-count').text(data.total_partial);
    const partialContainer = $('#partial-matches');
    partialContainer.empty();

    if (data.total_partial > 0) {
        $('#partial-matches-section').show();
        data.partial_matches.forEach(match => {
            const card = createRecipeCard(match, false);
            partialContainer.append(card);
        });
    } else {
        $('#partial-matches-section').hide();
    }
}

// ===== 建立料理卡片 =====
function createRecipeCard(match, isExactMatch) {
    const recipe = match.recipe;
    const matchPercentage = Math.round(match.match_percentage);

    // 難度圖示
    const difficultyIcon = {
        '簡單': '<i class="bi bi-star"></i>',
        '中等': '<i class="bi bi-star-fill"></i><i class="bi bi-star-fill"></i>',
        '困難': '<i class="bi bi-star-fill"></i><i class="bi bi-star-fill"></i><i class="bi bi-star-fill"></i>'
    };

    // 缺少的食材
    let missingHtml = '';
    if (!isExactMatch && match.missing_ingredients.length > 0) {
        const missingNames = match.missing_ingredients.map(ing =>
            `<span class="ingredient-tag">${ing.name}</span>`
        ).join('');
        missingHtml = `
            <div class="missing-ingredients">
                <strong><i class="bi bi-exclamation-circle"></i> 缺少食材：</strong>
                ${missingNames}
            </div>
        `;
    }

    const card = $(`
        <div class="col-md-6 col-lg-4 mb-4 fade-in">
            <div class="card recipe-card" data-recipe-id="${recipe.id}">
                <span class="match-badge badge ${isExactMatch ? 'bg-success' : 'bg-warning text-dark'}">
                    ${matchPercentage}%
                </span>
                <div class="recipe-card-body">
                    <h5 class="recipe-card-title">${recipe.name}</h5>
                    <p class="recipe-card-text">${recipe.description || '美味的台灣家常料理'}</p>

                    <div class="recipe-info">
                        <span class="badge bg-info">
                            ${difficultyIcon[recipe.difficulty] || ''} ${recipe.difficulty}
                        </span>
                        <span class="badge bg-warning text-dark">
                            <i class="bi bi-clock"></i> ${recipe.cooking_time} 分鐘
                        </span>
                        <span class="badge bg-secondary">
                            <i class="bi bi-people"></i> ${recipe.servings} 人份
                        </span>
                    </div>

                    ${missingHtml}

                    <button class="btn btn-primary btn-sm w-100 mt-2">
                        <i class="bi bi-book"></i> 查看食譜
                    </button>
                </div>
            </div>
        </div>
    `);

    // 綁定點擊事件
    card.find('.recipe-card, .btn-primary').click(function(e) {
        e.preventDefault();
        loadRecipeDetail(recipe.id);
    });

    return card;
}

// ===== 載入料理詳情 =====
function loadRecipeDetail(recipeId) {
    console.log('載入料理詳情:', recipeId);

    // 顯示 Modal
    const modal = new bootstrap.Modal($('#recipeModal')[0]);
    modal.show();

    // 顯示載入動畫
    $('#recipe-loading').show();
    $('#recipe-content').hide();

    $.ajax({
        url: `${API_BASE_URL}/recipes/${recipeId}`,
        type: 'GET',
        success: function(data) {
            console.log('料理詳情:', data);
            renderRecipeDetail(data);
            $('#recipe-loading').hide();
            $('#recipe-content').show();
        },
        error: function(xhr, status, error) {
            console.error('載入料理詳情失敗:', error);
            $('#recipe-loading').html(`
                <div class="alert alert-danger">
                    <i class="bi bi-exclamation-triangle"></i>
                    載入料理詳情失敗
                </div>
            `);
        }
    });
}

// ===== 渲染料理詳情 =====
function renderRecipeDetail(recipe) {
    // 基本資訊
    $('#recipe-name').text(recipe.name);
    $('#recipe-difficulty').text(recipe.difficulty);
    $('#recipe-time').text(recipe.cooking_time);
    $('#recipe-servings').text(recipe.servings);

    // 描述
    if (recipe.description) {
        $('#recipe-description').text(recipe.description);
        $('#recipe-description-container').show();
    } else {
        $('#recipe-description-container').hide();
    }

    // YouTube 影片
    if (recipe.youtube_url) {
        // 轉換為 embed URL
        let embedUrl = recipe.youtube_url;
        if (embedUrl.includes('watch?v=')) {
            embedUrl = embedUrl.replace('watch?v=', 'embed/');
        } else if (embedUrl.includes('youtu.be/')) {
            embedUrl = embedUrl.replace('youtu.be/', 'youtube.com/embed/');
        }
        $('#youtube-iframe').attr('src', embedUrl);
        $('#youtube-container').show();
    } else {
        $('#youtube-container').hide();
    }

    // 食材列表
    const ingredientsTable = $('#recipe-ingredients');
    ingredientsTable.empty();

    recipe.ingredients.forEach(ingredient => {
        const row = $(`
            <tr>
                <td>${ingredient.name}</td>
                <td>${ingredient.amount}</td>
                <td>
                    ${ingredient.is_required
                        ? '<span class="badge bg-danger">必需</span>'
                        : '<span class="badge bg-secondary">可選</span>'}
                </td>
            </tr>
        `);
        ingredientsTable.append(row);
    });

    // 烹飪步驟
    const stepsList = $('#recipe-steps');
    stepsList.empty();

    recipe.steps.forEach((step, index) => {
        const stepItem = $(`
            <li class="list-group-item">${step}</li>
        `);
        stepsList.append(stepItem);
    });
}

// ===== 工具函數 =====

// 顯示成功訊息
function showSuccess(message) {
    // 可以使用 Bootstrap Toast 或其他通知元件
    console.log('✓', message);
}

// 顯示錯誤訊息
function showError(message) {
    console.error('✗', message);
    alert(message);
}

// 防抖函數（用於搜尋輸入等）
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// ===== 鍵盤快捷鍵 =====
$(document).keydown(function(e) {
    // Ctrl/Cmd + Enter: 搜尋料理
    if ((e.ctrlKey || e.metaKey) && e.keyCode === 13) {
        e.preventDefault();
        searchRecipes();
    }

    // Esc: 清除所有選擇
    if (e.keyCode === 27 && !$('#recipeModal').hasClass('show')) {
        $('#clear-all').click();
    }
});

// ===== 應用資訊 =====
console.log(`
╔═══════════════════════════════════════╗
║        好好做飯 - 智能食譜推薦        ║
║   根據現有食材推薦可製作的台灣料理    ║
╚═══════════════════════════════════════╝
版本: 1.0.0
後端 API: ${API_BASE_URL}
`);
