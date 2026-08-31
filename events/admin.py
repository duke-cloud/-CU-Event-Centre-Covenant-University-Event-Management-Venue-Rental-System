from django.contrib import admin
from .models import EventCentre, VendorCategory, Vendor, Booking, BookingVendor, GalleryImage


@admin.register(EventCentre)
class EventCentreAdmin(admin.ModelAdmin):
    list_display = ['name', 'capacity', 'price_per_day', 'is_available']
    list_editable = ['is_available', 'price_per_day']


@admin.register(VendorCategory)
class VendorCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon']


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'is_available', 'contact_email']
    list_filter = ['category', 'is_available']
    list_editable = ['is_available']


class BookingVendorInline(admin.TabularInline):
    model = BookingVendor
    extra = 0


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['event_name', 'user', 'event_centre', 'event_date', 'total_price', 'status']
    list_filter = ['status', 'event_date']
    list_editable = ['status']
    inlines = [BookingVendorInline]
    readonly_fields = ['created_at', 'updated_at']


@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ['title', 'event_centre', 'is_featured', 'created_at']
    list_editable = ['is_featured']
