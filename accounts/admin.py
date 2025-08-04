from django.contrib import admin
from .models import Member
from .models import Customer

class MemberAdmin(admin.ModelAdmin):
    list_display=("username","email")

admin.site.register(Member,MemberAdmin)

class CustomerAdmin(admin.ModelAdmin):
    list_display=("name", "location", "city", "mobile", "pincode", "state", "user")

admin.site.register(Customer,CustomerAdmin)