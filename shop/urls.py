from django.urls import path
from . import views

app_name = 'shop'

urlpatterns = [
    # Главная
    path('', views.home, name='home'),
    
    # Каталог
    path('categories/', views.category_list, name='category_list'),
    path('category/<slug:slug>/', views.category_detail, name='category_detail'),
    path('products/', views.product_list, name='product_list'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    
    # Авторизация
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Корзина
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:product_id>/', views.cart_add, name='cart_add'),
    path('cart/remove/<int:item_id>/', views.cart_remove, name='cart_remove'),
    path('cart/update/<int:item_id>/', views.cart_update, name='cart_update'),
    path('cart/clear/', views.cart_clear, name='cart_clear'),
    
    # Заказы
    path('buy-now/<int:product_id>/', views.buy_now, name='buy_now'),
    path('checkout/', views.checkout, name='checkout'),
    path('checkout/buy-now/', views.checkout_buy_now, name='checkout_buy_now'),
    path('orders/', views.order_list, name='order_list'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('order/<int:order_id>/edit/', views.order_edit, name='order_edit'),
    path('order/<int:order_id>/cancel/', views.order_cancel, name='order_cancel'),
    path('order/<int:order_id>/refund/', views.order_refund, name='order_refund'),
    
    # Оплата
    path('payment/<int:order_id>/', views.payment, name='payment'),
    path('payment/<int:order_id>/success/', views.payment_success, name='payment_success'),
    
    # Профиль
    path('profile/', views.profile, name='profile'),
    
    # Отзывы
    path('review/add/<int:product_id>/', views.add_review, name='add_review'),
    path('review/<int:review_id>/edit/', views.edit_review, name='edit_review'),
    path('review/<int:review_id>/delete/', views.delete_review, name='delete_review'),
    path('review/media/<int:media_id>/delete/', views.delete_review_media, name='delete_review_media'),
]
