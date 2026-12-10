from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.db.models import Q

from .models import Category, Product, Cart, CartItem, Order, OrderItem, Payment, Review, ReviewMedia
from .forms import RegisterForm, LoginForm, OrderForm, OrderEditForm, PaymentForm, CartAddForm, ReviewForm


def home(request):
    """Главная страница"""
    categories = Category.objects.all()[:6]
    products = Product.objects.filter(available=True)[:8]
    return render(request, 'shop/home.html', {
        'categories': categories,
        'products': products,
    })


def category_list(request):
    """Список категорий"""
    categories = Category.objects.all()
    return render(request, 'shop/category_list.html', {'categories': categories})


def category_detail(request, slug):
    """Страница категории с товарами"""
    category = get_object_or_404(Category, slug=slug)
    products = category.products.filter(available=True)
    
    # Фильтрация
    sort = request.GET.get('sort', 'default')
    if sort == 'popular':
        products = products.order_by('-views')
    elif sort == 'new':
        products = products.order_by('-created_at')
    elif sort == 'updated':
        products = products.order_by('-updated_at')
    elif sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')
    
    return render(request, 'shop/category_detail.html', {
        'category': category,
        'products': products,
        'current_sort': sort,
    })


def product_list(request):
    """Список всех товаров"""
    products = Product.objects.filter(available=True)
    query = request.GET.get('q')
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )
    
    # Фильтрация
    sort = request.GET.get('sort', 'default')
    if sort == 'popular':
        products = products.order_by('-views')
    elif sort == 'new':
        products = products.order_by('-created_at')
    elif sort == 'updated':
        products = products.order_by('-updated_at')
    elif sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')
    
    return render(request, 'shop/product_list.html', {
        'products': products,
        'query': query,
        'current_sort': sort,
    })


def product_detail(request, slug):
    """Страница товара"""
    product = get_object_or_404(Product, slug=slug, available=True)
    
    # Увеличиваем счетчик просмотров
    product.views += 1
    product.save(update_fields=['views'])
    
    form = CartAddForm()
    reviews = product.reviews.all()
    
    # Проверяем, может ли пользователь оставить отзыв (купил ли товар)
    can_review = False
    user_review = None
    if request.user.is_authenticated:
        # Проверяем, есть ли у пользователя оплаченный заказ с этим товаром
        purchased = OrderItem.objects.filter(
            order__user=request.user,
            order__paid=True,
            product=product
        ).exists()
        can_review = purchased
        # Проверяем, не оставлял ли уже отзыв
        user_review = Review.objects.filter(product=product, user=request.user).first()
        if user_review:
            can_review = False
    
    return render(request, 'shop/product_detail.html', {
        'product': product,
        'form': form,
        'reviews': reviews,
        'can_review': can_review,
        'user_review': user_review,
    })


# ========== Авторизация ==========

def register_view(request):
    """Регистрация"""
    if request.user.is_authenticated:
        return redirect('shop:home')
    
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            Cart.objects.create(user=user)
            messages.success(request, 'Регистрация прошла успешно!')
            return redirect('shop:home')
    else:
        form = RegisterForm()
    return render(request, 'shop/register.html', {'form': form})


def login_view(request):
    """Вход"""
    if request.user.is_authenticated:
        return redirect('shop:home')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            Cart.objects.get_or_create(user=user)
            messages.success(request, f'Добро пожаловать, {user.username}!')
            next_url = request.GET.get('next', 'shop:home')
            return redirect(next_url)
    else:
        form = LoginForm()
    return render(request, 'shop/login.html', {'form': form})


def logout_view(request):
    """Выход"""
    logout(request)
    messages.info(request, 'Вы вышли из системы')
    return redirect('shop:home')


# ========== Корзина ==========

@login_required
def cart_view(request):
    """Просмотр корзины"""
    cart, created = Cart.objects.get_or_create(user=request.user)
    return render(request, 'shop/cart.html', {'cart': cart})


@login_required
@require_POST
def cart_add(request, product_id):
    """Добавление товара в корзину"""
    cart, created = Cart.objects.get_or_create(user=request.user)
    product = get_object_or_404(Product, id=product_id)
    form = CartAddForm(request.POST)
    
    if form.is_valid():
        quantity = form.cleaned_data['quantity']
        update = form.cleaned_data['update']
        
        cart_item, item_created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity}
        )
        
        if not item_created:
            if update:
                cart_item.quantity = quantity
            else:
                cart_item.quantity += quantity
            cart_item.save()
        
        messages.success(request, f'Товар "{product.name}" добавлен в корзину')
    
    return redirect('shop:cart')


@login_required
@require_POST
def cart_remove(request, item_id):
    """Удаление товара из корзины"""
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    product_name = cart_item.product.name
    cart_item.delete()
    messages.info(request, f'Товар "{product_name}" удален из корзины')
    return redirect('shop:cart')


@login_required
@require_POST
def cart_update(request, item_id):
    """Обновление количества товара в корзине"""
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    quantity = int(request.POST.get('quantity', 1))
    
    if quantity > 0:
        cart_item.quantity = quantity
        cart_item.save()
        messages.success(request, 'Корзина обновлена')
    else:
        cart_item.delete()
        messages.info(request, 'Товар удален из корзины')
    
    return redirect('shop:cart')


@login_required
def cart_clear(request):
    """Очистка корзины"""
    cart = get_object_or_404(Cart, user=request.user)
    cart.items.all().delete()
    messages.info(request, 'Корзина очищена')
    return redirect('shop:cart')


# ========== Заказы ==========

@login_required
def buy_now(request, product_id):
    """Купить сейчас - создаёт заказ напрямую, не трогая корзину"""
    product = get_object_or_404(Product, id=product_id, available=True)
    
    if product.stock <= 0:
        messages.warning(request, 'Товар закончился')
        return redirect('shop:product_detail', slug=product.slug)
    
    # Сохраняем товар в сессии для быстрой покупки
    request.session['buy_now_product'] = {
        'product_id': product.id,
        'quantity': 1
    }
    
    return redirect('shop:checkout_buy_now')


@login_required
def checkout_buy_now(request):
    """Оформление заказа для 'Купить сейчас'"""
    buy_now_data = request.session.get('buy_now_product')
    
    if not buy_now_data:
        messages.warning(request, 'Товар не выбран')
        return redirect('shop:product_list')
    
    product = get_object_or_404(Product, id=buy_now_data['product_id'])
    quantity = buy_now_data.get('quantity', 1)
    
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.save()
            
            # Создаём только один товар в заказе
            OrderItem.objects.create(
                order=order,
                product=product,
                price=product.price,
                quantity=quantity
            )
            
            # Очищаем сессию
            del request.session['buy_now_product']
            
            messages.success(request, f'Заказ #{order.id} создан. Перейдите к оплате.')
            return redirect('shop:payment', order_id=order.id)
    else:
        initial = {
            'email': request.user.email,
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
        }
        form = OrderForm(initial=initial)
    
    return render(request, 'shop/checkout_buy_now.html', {
        'form': form,
        'product': product,
        'quantity': quantity,
        'total': product.price * quantity
    })


@login_required
def checkout(request):
    """Оформление заказа"""
    cart = get_object_or_404(Cart, user=request.user)
    
    if not cart.items.exists():
        messages.warning(request, 'Корзина пуста')
        return redirect('shop:cart')
    
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.save()
            
            # Переносим товары из корзины в заказ
            for item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    price=item.product.price,
                    quantity=item.quantity
                )
            
            # Очищаем корзину
            cart.items.all().delete()
            
            messages.success(request, f'Заказ #{order.id} создан. Перейдите к оплате.')
            return redirect('shop:payment', order_id=order.id)
    else:
        initial = {
            'email': request.user.email,
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
        }
        form = OrderForm(initial=initial)
    
    return render(request, 'shop/checkout.html', {
        'cart': cart,
        'form': form,
    })


@login_required
def order_list(request):
    """Список заказов пользователя"""
    orders = Order.objects.filter(user=request.user)
    return render(request, 'shop/order_list.html', {'orders': orders})


@login_required
def order_detail(request, order_id):
    """Детали заказа"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'shop/order_detail.html', {'order': order})


@login_required
def order_edit(request, order_id):
    """Редактирование заказа (только непоплаченные)"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    if order.paid:
        messages.error(request, 'Нельзя редактировать оплаченный заказ')
        return redirect('shop:order_detail', order_id=order.id)
    
    if request.method == 'POST':
        form = OrderEditForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            messages.success(request, 'Заказ обновлен')
            return redirect('shop:order_detail', order_id=order.id)
    else:
        form = OrderEditForm(instance=order)
    
    return render(request, 'shop/order_edit.html', {
        'form': form,
        'order': order,
    })


@login_required
def order_cancel(request, order_id):
    """Отмена заказа"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    if order.status in ['shipping', 'delivered', 'refunded']:
        messages.error(request, 'Нельзя отменить заказ в текущем статусе')
    elif order.paid:
        messages.error(request, 'Нельзя отменить оплаченный заказ. Оформите возврат.')
    else:
        order.status = 'cancelled'
        order.save()
        messages.info(request, f'Заказ #{order.id} отменен')
    
    return redirect('shop:order_list')


@login_required
def order_refund(request, order_id):
    """Возврат заказа"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    if not order.can_refund():
        messages.error(request, 'Возврат невозможен для данного заказа')
        return redirect('shop:order_detail', order_id=order.id)
    
    # Возвращаем товары на склад
    for item in order.items.all():
        product = item.product
        product.stock += item.quantity
        product.save()
    
    # Создаём копию платежа со статусом refund
    original_payment = order.payments.filter(status='completed').first()
    if original_payment:
        Payment.objects.create(
            order=order,
            card_number=original_payment.card_number,
            card_holder=original_payment.card_holder,
            expiry_date=original_payment.expiry_date,
            amount=original_payment.amount,
            status='refund'
        )
        # Обновляем статус оригинального платежа
        original_payment.status = 'refunded'
        original_payment.save()
    
    order.status = 'refunded'
    order.save()
    
    messages.success(request, f'Возврат заказа #{order.id} оформлен. Средства будут возвращены на карту.')
    return redirect('shop:order_detail', order_id=order.id)


# ========== Оплата ==========

@login_required
def payment(request, order_id):
    """Страница оплаты"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    if order.paid:
        messages.info(request, 'Заказ уже оплачен')
        return redirect('shop:order_detail', order_id=order.id)
    
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            # Создаем запись о платеже
            Payment.objects.create(
                order=order,
                card_number=form.cleaned_data['card_number'],
                card_holder=form.cleaned_data['card_holder'],
                expiry_date=form.cleaned_data['expiry_date'],
                cvv=form.cleaned_data['cvv'],
                amount=order.get_total_price(),
                status='success'
            )
            
            # Уменьшаем количество на складе
            for item in order.items.all():
                product = item.product
                if product.stock >= item.quantity:
                    product.stock -= item.quantity
                    product.save()
            
            # Обновляем статус заказа
            order.paid = True
            order.paid_at = timezone.now()
            order.status = 'paid'
            order.save()
            
            messages.success(request, f'Оплата прошла успешно! Заказ #{order.id} оплачен.')
            return redirect('shop:payment_success', order_id=order.id)
    else:
        form = PaymentForm()
    
    return render(request, 'shop/payment.html', {
        'order': order,
        'form': form,
    })


@login_required
def payment_success(request, order_id):
    """Страница успешной оплаты"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'shop/payment_success.html', {'order': order})


# ========== Профиль ==========

@login_required
def profile(request):
    """Профиль пользователя"""
    orders = Order.objects.filter(user=request.user)[:5]
    reviews = Review.objects.filter(user=request.user)[:5]
    return render(request, 'shop/profile.html', {'orders': orders, 'reviews': reviews})


# ========== Отзывы ==========

@login_required
def add_review(request, product_id):
    """Добавление отзыва"""
    product = get_object_or_404(Product, id=product_id)
    
    # Проверяем, купил ли пользователь товар
    purchased = OrderItem.objects.filter(
        order__user=request.user,
        order__paid=True,
        product=product
    ).exists()
    
    if not purchased:
        messages.error(request, 'Вы можете оставить отзыв только на купленные товары')
        return redirect('shop:product_detail', slug=product.slug)
    
    # Проверяем, не оставлял ли уже отзыв
    if Review.objects.filter(product=product, user=request.user).exists():
        messages.error(request, 'Вы уже оставили отзыв на этот товар')
        return redirect('shop:product_detail', slug=product.slug)
    
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.user = request.user
            review.save()
            
            # Сохраняем медиафайлы
            files = request.FILES.getlist('media')
            for f in files:
                is_image = f.content_type.startswith('image/')
                ReviewMedia.objects.create(
                    review=review,
                    file=f,
                    is_image=is_image
                )
            
            messages.success(request, 'Спасибо за ваш отзыв!')
            return redirect('shop:product_detail', slug=product.slug)
    else:
        form = ReviewForm()
    
    return render(request, 'shop/add_review.html', {
        'form': form,
        'product': product,
    })


@login_required
def edit_review(request, review_id):
    """Редактирование отзыва"""
    review = get_object_or_404(Review, id=review_id, user=request.user)
    
    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=review)
        if form.is_valid():
            form.save()
            
            # Добавляем новые медиафайлы
            files = request.FILES.getlist('media')
            for f in files:
                is_image = f.content_type.startswith('image/')
                ReviewMedia.objects.create(
                    review=review,
                    file=f,
                    is_image=is_image
                )
            
            messages.success(request, 'Отзыв обновлен!')
            return redirect('shop:product_detail', slug=review.product.slug)
    else:
        form = ReviewForm(instance=review)
    
    return render(request, 'shop/edit_review.html', {
        'form': form,
        'review': review,
    })


@login_required
def delete_review(request, review_id):
    """Удаление отзыва"""
    review = get_object_or_404(Review, id=review_id, user=request.user)
    product_slug = review.product.slug
    review.delete()
    messages.info(request, 'Отзыв удален')
    return redirect('shop:product_detail', slug=product_slug)


@login_required
def delete_review_media(request, media_id):
    """Удаление медиафайла отзыва"""
    media = get_object_or_404(ReviewMedia, id=media_id, review__user=request.user)
    product_slug = media.review.product.slug
    media.delete()
    messages.info(request, 'Файл удален')
    return redirect('shop:edit_review', review_id=media.review.id)
