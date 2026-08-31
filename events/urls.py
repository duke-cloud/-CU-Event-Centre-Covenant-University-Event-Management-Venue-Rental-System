from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('gallery/', views.gallery, name='gallery'),
    path('venues/', views.venues, name='venues'),
    path('venues/<int:pk>/', views.venue_detail, name='venue_detail'),
    path('book/', views.book_us, name='book_us'),
    path('book/create/', views.create_booking, name='create_booking'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('my-bookings/cancel/<int:pk>/', views.cancel_booking, name='cancel_booking'),
    path('api/venue/<int:venue_id>/availability/', views.get_venue_availability, name='venue_availability'),
    path('api/price-summary/', views.get_price_summary, name='price_summary'),
    path('vendor/dashboard/', views.vendor_dashboard, name='vendor_dashboard'),
]
