from rest_framework import routers
from . import api_views
from django.urls import path, include

app_name = 'market_api'

router = routers.DefaultRouter()
router.register('numbers', api_views.NumberViewSet, basename='number')
router.register('payments', api_views.PaymentViewSet, basename='payment')

urlpatterns = [
    path('', include(router.urls)),
]