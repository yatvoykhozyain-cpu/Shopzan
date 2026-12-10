"""
Скрипт для создания тестовых данных магазина
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'website.settings')
django.setup()

from shop.models import Category, Product

# Создаем категории
categories_data = [
    {'name': 'Электроника', 'slug': 'electronics', 'description': 'Смартфоны, планшеты, ноутбуки'},
    {'name': 'Одежда', 'slug': 'clothing', 'description': 'Мужская и женская одежда'},
    {'name': 'Обувь', 'slug': 'shoes', 'description': 'Обувь на все сезоны'},
    {'name': 'Книги', 'slug': 'books', 'description': 'Художественная и учебная литература'},
    {'name': 'Спорт', 'slug': 'sports', 'description': 'Спортивные товары и инвентарь'},
    {'name': 'Дом и сад', 'slug': 'home-garden', 'description': 'Товары для дома и сада'},
]

for cat_data in categories_data:
    Category.objects.get_or_create(
        slug=cat_data['slug'],
        defaults={'name': cat_data['name'], 'description': cat_data['description']}
    )

print('Категории созданы!')

# Создаем товары
products_data = [
    # Электроника
    {'name': 'Смартфон Galaxy S24', 'slug': 'galaxy-s24', 'category_slug': 'electronics', 'price': 79990, 'stock': 10, 'description': 'Флагманский смартфон Samsung с AMOLED экраном'},
    {'name': 'iPhone 15 Pro', 'slug': 'iphone-15-pro', 'category_slug': 'electronics', 'price': 129990, 'stock': 5, 'description': 'Новейший iPhone с процессором A17 Pro'},
    {'name': 'Ноутбук MacBook Air', 'slug': 'macbook-air', 'category_slug': 'electronics', 'price': 119990, 'stock': 8, 'description': 'Ультратонкий ноутбук Apple с чипом M2'},
    {'name': 'Наушники AirPods Pro', 'slug': 'airpods-pro', 'category_slug': 'electronics', 'price': 24990, 'stock': 20, 'description': 'Беспроводные наушники с шумоподавлением'},
    
    # Одежда
    {'name': 'Куртка зимняя', 'slug': 'winter-jacket', 'category_slug': 'clothing', 'price': 12990, 'stock': 15, 'description': 'Теплая зимняя куртка с капюшоном'},
    {'name': 'Джинсы классические', 'slug': 'classic-jeans', 'category_slug': 'clothing', 'price': 4990, 'stock': 30, 'description': 'Классические джинсы прямого кроя'},
    {'name': 'Футболка базовая', 'slug': 'basic-tshirt', 'category_slug': 'clothing', 'price': 1490, 'stock': 50, 'description': 'Базовая футболка из хлопка'},
    
    # Обувь
    {'name': 'Кроссовки Nike Air', 'slug': 'nike-air', 'category_slug': 'shoes', 'price': 9990, 'stock': 12, 'description': 'Легкие беговые кроссовки'},
    {'name': 'Ботинки зимние', 'slug': 'winter-boots', 'category_slug': 'shoes', 'price': 7990, 'stock': 18, 'description': 'Теплые зимние ботинки'},
    
    # Книги
    {'name': 'Python для начинающих', 'slug': 'python-beginners', 'category_slug': 'books', 'price': 990, 'stock': 25, 'description': 'Учебник по Python для новичков'},
    {'name': 'Мастер и Маргарита', 'slug': 'master-margarita', 'category_slug': 'books', 'price': 590, 'stock': 40, 'description': 'Роман Михаила Булгакова'},
    
    # Спорт
    {'name': 'Гантели 10 кг', 'slug': 'dumbbells-10kg', 'category_slug': 'sports', 'price': 3990, 'stock': 20, 'description': 'Набор гантелей по 10 кг'},
    {'name': 'Коврик для йоги', 'slug': 'yoga-mat', 'category_slug': 'sports', 'price': 1990, 'stock': 35, 'description': 'Нескользящий коврик для йоги'},
    
    # Дом и сад
    {'name': 'Кофемашина автоматическая', 'slug': 'coffee-machine', 'category_slug': 'home-garden', 'price': 29990, 'stock': 6, 'description': 'Автоматическая кофемашина с капучинатором'},
    {'name': 'Комплект постельного белья', 'slug': 'bed-linen', 'category_slug': 'home-garden', 'price': 4990, 'stock': 22, 'description': 'Комплект постельного белья из сатина'},
]

for prod_data in products_data:
    category = Category.objects.get(slug=prod_data['category_slug'])
    Product.objects.get_or_create(
        slug=prod_data['slug'],
        defaults={
            'name': prod_data['name'],
            'category': category,
            'price': prod_data['price'],
            'stock': prod_data['stock'],
            'description': prod_data['description'],
            'available': True
        }
    )

print('Товары созданы!')
print(f'Всего категорий: {Category.objects.count()}')
print(f'Всего товаров: {Product.objects.count()}')
