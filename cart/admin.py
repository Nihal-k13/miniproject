from django.contrib import admin
from .models import Order

# Register your models here.
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id", "user", "product", "customer", "quantity",
        "address", "phone", "payment_method", "total_amount",
        "order_status", "cancellation_requested", "date"
    )
    list_filter = ("order_status", "payment_method", "date")
    search_fields = ("user__username", "product__name", "customer__name", "phone")
    readonly_fields = ("date",)

admin.site.register(Order, OrderAdmin)