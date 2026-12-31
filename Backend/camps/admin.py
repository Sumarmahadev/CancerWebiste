from django.contrib import admin

from .models import Booking, Camp


@admin.register(Camp)
class CampAdmin(admin.ModelAdmin):
    list_display = ["title", "city", "date", "capacity", "is_verified", "is_sample"]
    list_filter = ["is_verified", "is_sample", "district"]
    search_fields = ["title", "city"]


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ["camp", "user", "status", "created_at"]
    list_filter = ["status"]