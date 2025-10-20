from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.conf import settings
from .models import Number, Cart, CartItem, Payment
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse, HttpResponse
from .forms import NumberUploadForm, SingleNumberForm
import csv
import io
import uuid
import logging

logger = logging.getLogger(__name__)


def home(request):
    return render(request, 'market/home.html')


@login_required
def number_list(request):
    q = request.GET.get('q', '')
    prefix = request.GET.get('prefix')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    numbers = Number.objects.filter(is_sold=False)
    if q:
        numbers = numbers.filter(value__icontains=q)
    if prefix:
        numbers = numbers.filter(value__startswith=prefix)
    if min_price:
        numbers = numbers.filter(price__gte=min_price)
    if max_price:
        numbers = numbers.filter(price__lte=max_price)
    return render(request, 'market/number_list.html', {'numbers': numbers})


@login_required
def number_detail(request, pk):
    number = get_object_or_404(Number, pk=pk)
    return render(request, 'market/number_detail.html', {'number': number})


@login_required
def add_to_cart(request, number_id):
    number = get_object_or_404(Number, pk=number_id, is_sold=False)
    cart, _ = Cart.objects.get_or_create(user=request.user)
    item, created = CartItem.objects.get_or_create(cart=cart, number=number)
    if not created:
        item.quantity += 1
        item.save()
    messages.success(request, f"Added {number.value} to cart")
    return redirect('market:view_cart')


@login_required
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, pk=item_id, cart__user=request.user)
    item.delete()
    messages.info(request, "Item removed")
    return redirect('market:view_cart')


@login_required
def view_cart(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    items = cart.items.select_related('number').all()
    total = sum(item.number.price * item.quantity for item in items)
    return render(request, 'market/cart.html', {'items': items, 'total': total})


@login_required
def checkout(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    items = cart.items.select_related('number').all()
    if not items:
        messages.warning(request, 'Your cart is empty')
        return redirect('market:number_list')

    total = sum(item.number.price * item.quantity for item in items)
    if request.method == 'POST':
        gateway = request.POST.get('gateway')
        reference = str(uuid.uuid4()).replace('-', '')
        payment = Payment.objects.create(
            user=request.user,
            amount=total,
            reference=reference,
            gateway=gateway,
            status='pending'
        )
        # For demo: return a simple page with fake redirect info
        if gateway == 'paystack':
            return render(request, 'market/paystack_init.html', {'payment': payment, 'paystack_pk': settings.PAYSTACK_PUBLIC_KEY})
        else:
            return render(request, 'market/flutterwave_init.html', {'payment': payment, 'flutter_pk': settings.FLUTTERWAVE_PUBLIC_KEY})

    return render(request, 'market/checkout.html', {'items': items, 'total': total})


@csrf_exempt
def verify_payment(request):
    # simple verification endpoint for both providers (demo)
    if request.method != 'POST':
        return JsonResponse({'detail': 'Method not allowed'}, status=405)
    data = request.POST or request.body
    # In production we'd call the provider verify API. Here we accept a reference param.
    ref = request.POST.get('reference') or request.GET.get('reference')
    status = request.POST.get('status', 'success')
    try:
        payment = Payment.objects.get(reference=ref)
    except Payment.DoesNotExist:
        return JsonResponse({'detail': 'Payment not found'}, status=404)
    if status == 'success':
        payment.status = 'success'
        payment.save()
        # mark numbers as sold and clear cart
        cart = Cart.objects.filter(user=payment.user).first()
        if cart:
            for item in cart.items.all():
                number = item.number
                number.is_sold = True
                number.save()
            cart.items.all().delete()
        return JsonResponse({'detail': 'Payment verified'})
    else:
        payment.status = 'failed'
        payment.save()
        return JsonResponse({'detail': 'Payment failed'}, status=400)


@login_required
def profile(request):
    purchased = Number.objects.filter(is_sold=True, cartitem__isnull=True)  # rough
    # Better: link purchased numbers to payments in a real app
    return render(request, 'market/profile.html', {'purchased': purchased})


# Simple auth views using Django auth forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm


def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('market:home')
    else:
        form = UserCreationForm()
    return render(request, 'market/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('market:home')
    else:
        form = AuthenticationForm()
    return render(request, 'market/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('market:home')


@login_required
@user_passes_test(lambda u: u.is_staff)
def upload_numbers(request):
    if request.method == 'POST':
        if 'csv_submit' in request.POST:
            form = NumberUploadForm(request.POST, request.FILES)
            if form.is_valid():
                csv_file = request.FILES['csv_file']
                decoded_file = csv_file.read().decode('utf-8')
                csv_data = csv.DictReader(io.StringIO(decoded_file))
                
                numbers_created = 0
                for row in csv_data:
                    try:
                        Number.objects.create(
                            value=row['value'].strip(),
                            price=float(row['price'].strip())
                        )
                        numbers_created += 1
                    except Exception as e:
                        messages.error(request, f"Error with row {row}: {str(e)}")
                
                if numbers_created:
                    messages.success(request, f"Successfully added {numbers_created} numbers")
                return redirect('market:upload_numbers')
        else:
            form = SingleNumberForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Number added successfully")
                return redirect('market:upload_numbers')
    else:
        form = NumberUploadForm()
        single_form = SingleNumberForm()

    recent_numbers = Number.objects.all().order_by('-created_at')[:10]
    return render(request, 'market/upload_numbers.html', {
        'csv_form': form,
        'single_form': single_form,
        'recent_numbers': recent_numbers
    })


@csrf_exempt
def paystack_webhook(request):
    # For demo we'll log and accept
    logger.info('Received paystack webhook: %s', request.body[:200])
    return HttpResponse(status=200)


@csrf_exempt
def flutterwave_webhook(request):
    logger.info('Received flutterwave webhook: %s', request.body[:200])
    return HttpResponse(status=200)
