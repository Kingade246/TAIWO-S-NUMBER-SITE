from django.urls import path
from . import views

app_name = 'market'

urlpatterns = [
    path('', views.home, name='home'),
    path('numbers/', views.number_list, name='number_list'),
    path('numbers/<int:pk>/', views.number_detail, name='number_detail'),
    path('cart/add/<int:number_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/', views.view_cart, name='view_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('payments/verify/', views.verify_payment, name='verify_payment'),
    path('profile/', views.profile, name='profile'),
    path('auth/register/', views.register_view, name='register'),
    path('auth/login/', views.login_view, name='login'),
    path('auth/logout/', views.logout_view, name='logout'),
    # webhooks
    path('webhooks/paystack/', views.paystack_webhook, name='paystack_webhook'),
    path('webhooks/flutterwave/', views.flutterwave_webhook, name='flutterwave_webhook'),
    path('upload/', views.upload_numbers, name='upload_numbers'),
]
