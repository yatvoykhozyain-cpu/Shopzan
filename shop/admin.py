from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from .models import Category, Product, Cart, CartItem, Order, OrderItem, Payment, Review, ReviewMedia, Review, ReviewMedia


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'get_image_preview', 'products_count', 'created_at']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']
    readonly_fields = ['get_image_preview_large']

    def get_image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-height: 50px;"/>', obj.image.url)
        return '-'
    get_image_preview.short_description = 'Фото'

    def get_image_preview_large(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-height: 200px;"/>', obj.image.url)
        return 'Нет изображения'
    get_image_preview_large.short_description = 'Превью изображения'

    def products_count(self, obj):
        return obj.products.count()
    products_count.short_description = 'Товаров'

    fieldsets = (
        (None, {
            'fields': ('name', 'slug', 'description')
        }),
        ('Изображение', {
            'fields': ('image', 'get_image_preview_large')
        }),
    )


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'stock', 'available', 'created_at']
    list_filter = ['available', 'created_at', 'category']
    list_editable = ['price', 'stock', 'available']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name', 'description']


class CartItemInline(admin.TabularInline):
    model = CartItem
    raw_id_fields = ['product']
    extra = 0
    readonly_fields = ['get_item_total', 'get_product_category']

    def get_item_total(self, obj):
        return f'{obj.get_total_price()} ₸'
    get_item_total.short_description = 'Сумма'

    def get_product_category(self, obj):
        return obj.product.category.name
    get_product_category.short_description = 'Категория'


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['user', 'get_total_items', 'get_total_price', 'get_user_orders_count', 'get_user_orders_total', 'created_at']
    inlines = [CartItemInline]
    
    def get_readonly_fields(self, request, obj=None):
        return ['user', 'get_cart_details', 'get_user_orders_info']

    def get_total_items(self, obj):
        return obj.get_total_items()
    get_total_items.short_description = 'Товаров в корзине'

    def get_total_price(self, obj):
        return f'{obj.get_total_price()} ₸'
    get_total_price.short_description = 'Сумма корзины'

    def get_user_orders_count(self, obj):
        return obj.user.orders.count()
    get_user_orders_count.short_description = 'Всего заказов'

    def get_user_orders_total(self, obj):
        total = sum(order.get_total_price() for order in obj.user.orders.all())
        return f'{total} ₸'
    get_user_orders_total.short_description = 'Сумма всех заказов'

    def get_cart_details(self, obj):
        if not obj.items.exists():
            return 'Корзина пуста'
        
        html = '<table style="width:100%; border-collapse: collapse;">'
        html += '<tr><th style="border: 1px solid #ddd; padding: 8px; background: #f2f2f2;">Товар</th>'
        html += '<th style="border: 1px solid #ddd; padding: 8px; background: #f2f2f2;">Категория</th>'
        html += '<th style="border: 1px solid #ddd; padding: 8px; background: #f2f2f2;">Кол-во</th>'
        html += '<th style="border: 1px solid #ddd; padding: 8px; background: #f2f2f2;">Цена</th>'
        html += '<th style="border: 1px solid #ddd; padding: 8px; background: #f2f2f2;">Сумма</th></tr>'
        
        for item in obj.items.all():
            html += f'<tr>'
            html += f'<td style="border: 1px solid #ddd; padding: 8px;">{item.product.name}</td>'
            html += f'<td style="border: 1px solid #ddd; padding: 8px;">{item.product.category.name}</td>'
            html += f'<td style="border: 1px solid #ddd; padding: 8px;">{item.quantity}</td>'
            html += f'<td style="border: 1px solid #ddd; padding: 8px;">{item.product.price} ₸</td>'
            html += f'<td style="border: 1px solid #ddd; padding: 8px;">{item.get_total_price()} ₸</td>'
            html += f'</tr>'
        
        html += f'<tr><td colspan="4" style="border: 1px solid #ddd; padding: 8px; text-align: right;"><strong>Итого:</strong></td>'
        html += f'<td style="border: 1px solid #ddd; padding: 8px;"><strong>{obj.get_total_price()} ₸</strong></td></tr>'
        html += '</table>'
        
        return mark_safe(html)
    get_cart_details.short_description = 'Содержимое корзины'

    def get_user_orders_info(self, obj):
        orders = obj.user.orders.all()[:10]
        if not orders:
            return 'Нет заказов'
        
        html = '<table style="width:100%; border-collapse: collapse;">'
        html += '<tr><th style="border: 1px solid #ddd; padding: 8px; background: #f2f2f2;">№</th>'
        html += '<th style="border: 1px solid #ddd; padding: 8px; background: #f2f2f2;">Дата</th>'
        html += '<th style="border: 1px solid #ddd; padding: 8px; background: #f2f2f2;">Статус</th>'
        html += '<th style="border: 1px solid #ddd; padding: 8px; background: #f2f2f2;">Сумма</th></tr>'
        
        for order in orders:
            html += f'<tr>'
            html += f'<td style="border: 1px solid #ddd; padding: 8px;">#{order.id}</td>'
            html += f'<td style="border: 1px solid #ddd; padding: 8px;">{order.created_at.strftime("%d.%m.%Y %H:%M")}</td>'
            html += f'<td style="border: 1px solid #ddd; padding: 8px;">{order.get_status_display()}</td>'
            html += f'<td style="border: 1px solid #ddd; padding: 8px;">{order.get_total_price()} ₸</td>'
            html += f'</tr>'
        
        total = sum(order.get_total_price() for order in obj.user.orders.all())
        html += f'<tr><td colspan="3" style="border: 1px solid #ddd; padding: 8px; text-align: right;"><strong>Всего за все время:</strong></td>'
        html += f'<td style="border: 1px solid #ddd; padding: 8px;"><strong>{total} ₸</strong></td></tr>'
        html += '</table>'
        
        return mark_safe(html)
    get_user_orders_info.short_description = 'История заказов пользователя'

    fieldsets = (
        ('Информация о корзине', {
            'fields': ('user', 'get_cart_details')
        }),
        ('История заказов пользователя', {
            'fields': ('get_user_orders_info',),
            'classes': ('collapse',)
        }),
    )


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    raw_id_fields = ['product']
    extra = 0
    readonly_fields = ['product', 'price', 'quantity', 'get_total_price', 'get_product_category']

    def get_total_price(self, obj):
        if obj.price is not None:
            return f'{obj.get_total_price()} ₸'
        return '-'
    get_total_price.short_description = 'Сумма'

    def get_product_category(self, obj):
        if obj.product:
            return obj.product.category.name
        return '-'
    get_product_category.short_description = 'Категория'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'first_name', 'last_name', 'email', 'city', 'status', 'paid', 'get_total_price', 'created_at']
    list_filter = ['status', 'paid', 'created_at', 'city']
    search_fields = ['first_name', 'last_name', 'email', 'address', 'user__username']
    inlines = [OrderItemInline]
    readonly_fields = ['user', 'created_at', 'updated_at', 'paid_at', 'get_order_details']

    def get_total_price(self, obj):
        return f'{obj.get_total_price()} ₸'
    get_total_price.short_description = 'Сумма'

    def get_order_details(self, obj):
        """Показывает детали заказа: товары и их категории"""
        items_html = '<table style="width:100%; border-collapse: collapse;">'
        items_html += '<tr><th style="border: 1px solid #ddd; padding: 8px; background: #f2f2f2;">Товар</th>'
        items_html += '<th style="border: 1px solid #ddd; padding: 8px; background: #f2f2f2;">Категория</th>'
        items_html += '<th style="border: 1px solid #ddd; padding: 8px; background: #f2f2f2;">Кол-во</th>'
        items_html += '<th style="border: 1px solid #ddd; padding: 8px; background: #f2f2f2;">Цена</th>'
        items_html += '<th style="border: 1px solid #ddd; padding: 8px; background: #f2f2f2;">Сумма</th></tr>'
        
        for item in obj.items.all():
            items_html += f'<tr>'
            items_html += f'<td style="border: 1px solid #ddd; padding: 8px;">{item.product.name}</td>'
            items_html += f'<td style="border: 1px solid #ddd; padding: 8px;">{item.product.category.name}</td>'
            items_html += f'<td style="border: 1px solid #ddd; padding: 8px;">{item.quantity}</td>'
            items_html += f'<td style="border: 1px solid #ddd; padding: 8px;">{item.price} ₸</td>'
            items_html += f'<td style="border: 1px solid #ddd; padding: 8px;">{item.get_total_price()} ₸</td>'
            items_html += f'</tr>'
        
        items_html += f'<tr><td colspan="4" style="border: 1px solid #ddd; padding: 8px; text-align: right;"><strong>Итого:</strong></td>'
        items_html += f'<td style="border: 1px solid #ddd; padding: 8px;"><strong>{obj.get_total_price()} ₸</strong></td></tr>'
        items_html += '</table>'
        
        return mark_safe(items_html)
    get_order_details.short_description = 'Детали заказа'

    def get_payment_info(self, obj):
        """Показывает информацию о платежах"""
        payments = obj.payments.all()
        if not payments:
            return 'Платеж не найден'
        
        html = '<table style="width:100%; border-collapse: collapse;">'
        html += '<tr><th style="border: 1px solid #ddd; padding: 8px; background: #f2f2f2;">Номер карты</th>'
        html += '<th style="border: 1px solid #ddd; padding: 8px; background: #f2f2f2;">Держатель</th>'
        html += '<th style="border: 1px solid #ddd; padding: 8px; background: #f2f2f2;">Сумма</th>'
        html += '<th style="border: 1px solid #ddd; padding: 8px; background: #f2f2f2;">Статус</th>'
        html += '<th style="border: 1px solid #ddd; padding: 8px; background: #f2f2f2;">Дата</th></tr>'
        
        for payment in payments:
            status_color = '#28a745' if payment.status == 'completed' else '#dc3545' if payment.status == 'refund' else '#6c757d'
            html += f'<tr>'
            html += f'<td style="border: 1px solid #ddd; padding: 8px;">**** **** **** {payment.card_number[-4:]}</td>'
            html += f'<td style="border: 1px solid #ddd; padding: 8px;">{payment.card_holder}</td>'
            html += f'<td style="border: 1px solid #ddd; padding: 8px;">{payment.amount} ₸</td>'
            html += f'<td style="border: 1px solid #ddd; padding: 8px; color: {status_color};"><strong>{payment.get_status_display()}</strong></td>'
            html += f'<td style="border: 1px solid #ddd; padding: 8px;">{payment.created_at.strftime("%d.%m.%Y %H:%M")}</td>'
            html += f'</tr>'
        
        html += '</table>'
        return mark_safe(html)
    get_payment_info.short_description = 'Данные платежей'

    fieldsets = (
        ('Информация о заказе', {
            'fields': ('user', 'status', 'paid', 'paid_at', 'created_at', 'updated_at')
        }),
        ('Данные получателя', {
            'fields': ('first_name', 'last_name', 'email', 'phone')
        }),
        ('Адрес доставки', {
            'fields': ('address', 'city', 'postal_code')
        }),
        ('Товары в заказе', {
            'fields': ('get_order_details',)
        }),
        ('Платежная информация', {
            'fields': ('get_payment_info',),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ['user', 'created_at', 'updated_at', 'paid_at', 'get_order_details', 'get_payment_info']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['order', 'card_number_masked', 'card_holder', 'amount', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['order__id', 'card_holder']
    readonly_fields = ['order', 'card_number', 'card_holder', 'expiry_date', 'amount', 'status', 'created_at']

    def card_number_masked(self, obj):
        return f'**** **** **** {obj.card_number[-4:]}'
    card_number_masked.short_description = 'Номер карты'


class ReviewMediaInline(admin.TabularInline):
    model = ReviewMedia
    extra = 0
    readonly_fields = ['get_preview']

    def get_preview(self, obj):
        if obj.is_image and obj.file:
            return format_html('<img src="{}" style="max-height: 50px;"/>', obj.file.url)
        return 'Видео'
    get_preview.short_description = 'Превью'


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['product', 'user', 'rating', 'title', 'get_media_count', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['product__name', 'user__username', 'title', 'text']
    readonly_fields = ['product', 'user', 'created_at', 'updated_at']
    inlines = [ReviewMediaInline]

    def get_media_count(self, obj):
        count = obj.media.count()
        return f'{count} файл(ов)' if count else '-'
    get_media_count.short_description = 'Медиа'

    fieldsets = (
        ('Основная информация', {
            'fields': ('product', 'user', 'rating', 'title')
        }),
        ('Текст отзыва', {
            'fields': ('text', 'advantages', 'disadvantages')
        }),
        ('Даты', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(ReviewMedia)
class ReviewMediaAdmin(admin.ModelAdmin):
    list_display = ['review', 'get_preview', 'is_image', 'created_at']
    list_filter = ['is_image', 'created_at']
    readonly_fields = ['get_preview_large']

    def get_preview(self, obj):
        if obj.is_image and obj.file:
            return format_html('<img src="{}" style="max-height: 50px;"/>', obj.file.url)
        elif obj.file:
            return 'Видео'
        return '-'
    get_preview.short_description = 'Превью'

    def get_preview_large(self, obj):
        if obj.is_image and obj.file:
            return format_html('<img src="{}" style="max-height: 300px;"/>', obj.file.url)
        elif obj.file:
            return format_html('<video src="{}" style="max-height: 300px;" controls></video>', obj.file.url)
        return 'Нет файла'
    get_preview_large.short_description = 'Превью файла'

