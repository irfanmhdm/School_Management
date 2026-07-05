from django.contrib import admin
from .models import User

class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'role', 'is_approved')  # 👀 visible
    list_filter = ('role', 'is_approved')
    fields = ('username', 'password', 'role', 'is_approved', 'is_staff', 'is_superuser')

admin.site.register(User, UserAdmin) 
from .models import Subject

admin.site.register(Subject)
