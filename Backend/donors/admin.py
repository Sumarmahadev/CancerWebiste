from django.contrib import admin

# Register your models here.
from django.contrib import admin

from .models import BloodRequest, Donor


@admin.register(BloodRequest)
class BloodRequestAdmin(admin.ModelAdmin):
    list_display = ["hospital", "city", "blood_group", "component", "needed_by", "is_verified", "is_open"]
    list_filter = ["is_verified", "is_open", "blood_group"]


@admin.register(Donor)
class DonorAdmin(admin.ModelAdmin):
    list_display = ["user", "blood_group", "city", "available"]