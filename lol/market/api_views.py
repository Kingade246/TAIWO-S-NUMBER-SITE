from rest_framework import viewsets, permissions
from django.contrib.auth.models import User
from .models import Number, Payment
from rest_framework import serializers


class NumberSerializer(serializers.ModelSerializer):
    class Meta:
        model = Number
        fields = ['id', 'value', 'price', 'is_sold', 'created_at']


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['id', 'user', 'amount', 'status', 'reference', 'gateway', 'timestamp']


class NumberViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Number.objects.all()
    serializer_class = NumberSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        # Add filters similar to the view
        prefix = self.request.query_params.get('prefix')
        if prefix:
            qs = qs.filter(value__startswith=prefix)
        return qs


class PaymentViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Payment.objects.filter(user=self.request.user)