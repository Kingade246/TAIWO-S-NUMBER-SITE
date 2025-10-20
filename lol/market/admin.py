from django.contrib import admin
from .models import Number, Cart, CartItem, Payment, Country
from django import forms
import csv
from django.http import HttpResponse
from django.utils.html import format_html


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ('flag_display', 'name', 'phone_code', 'code', 'number_count')
    search_fields = ('name', 'code', 'phone_code')
    ordering = ('name',)

    def flag_display(self, obj):
        return format_html('<span style="font-size: 1.5em;">{}</span>', obj.flag_emoji)
    flag_display.short_description = 'Flag'

    def number_count(self, obj):
        return obj.numbers.count()
    number_count.short_description = 'Numbers'


@admin.register(Number)
class NumberAdmin(admin.ModelAdmin):
    list_display = ('full_number', 'country_flag', 'price', 'is_sold', 'created_at')
    list_filter = ('is_sold', 'country', 'created_at')
    search_fields = ('value', 'country__name')
    autocomplete_fields = ['country']
    actions = ['export_csv']

    def country_flag(self, obj):
        return format_html('<span style="font-size: 1.5em;">{}</span>', obj.country.flag_emoji)
    country_flag.short_description = 'Country'

    def full_number(self, obj):
        return f"{obj.country.phone_code}{obj.value}"
    full_number.short_description = 'Number'

    def export_csv(self, request, queryset):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename=numbers.csv'
        writer = csv.writer(response)
        writer.writerow(['value', 'price', 'is_sold', 'created_at'])
        for n in queryset:
            writer.writerow([n.value, n.price, n.is_sold, n.created_at])
        return response
    export_csv.short_description = 'Export selected to CSV'


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'created_at')


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('cart', 'number', 'quantity')


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('reference', 'user', 'amount', 'gateway', 'status', 'timestamp')
    list_filter = ('gateway', 'status')
