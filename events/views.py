from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.core.mail import send_mail
from django.conf import settings
import json
from decimal import Decimal
from .models import EventCentre, Vendor, VendorCategory, Booking, BookingVendor, GalleryImage
from datetime import date


# def home(request):
#     venues = EventCentre.objects.filter(is_available=True)[:4]
#     gallery = GalleryImage.objects.filter(is_featured=True)[:6]
#     return render(request, 'events/home.html', {'venues': venues, 'gallery': gallery})


# AFTER
def home(request):
    venues = EventCentre.objects.filter(is_available=True)[:4]
    gallery = GalleryImage.objects.filter(is_featured=True).exclude(image='')[:6]
    return render(request, 'events/home.html', {'venues': venues, 'gallery': gallery})


def about(request):
    return render(request, 'events/about.html')


def gallery(request):
#     images = GalleryImage.objects.all().order_by('-created_at')
      images = GalleryImage.objects.exclude(image='').order_by('-created_at')
      venues = EventCentre.objects.all()
      venue_filter = request.GET.get('venue')
      if venue_filter:
          images = images.filter(event_centre__id=venue_filter)
      return render(request, 'events/gallery.html', {
          'images': images,
          'venues': venues,
          'selected_venue': venue_filter,
      })


def venues(request):
    all_venues = EventCentre.objects.filter(is_available=True)
    return render(request, 'events/venues.html', {'venues': all_venues})


def venue_detail(request, pk):
    venue = get_object_or_404(EventCentre, pk=pk)
    gallery = GalleryImage.objects.filter(event_centre=venue)
    return render(request, 'events/venue_detail.html', {'venue': venue, 'gallery': gallery})


def book_us(request):
    venues = EventCentre.objects.filter(is_available=True)
    categories = VendorCategory.objects.prefetch_related('vendors').all()
    return render(request, 'events/book_us.html', {
        'venues': venues,
        'categories': categories,
    })


@login_required
def create_booking(request):
    if request.method == 'POST':
        venue_id = request.POST.get('venue')
        event_date = request.POST.get('event_date')
        event_end_date = request.POST.get('event_end_date') or None
        event_name = request.POST.get('event_name')
        expected_guests = request.POST.get('expected_guests')
        special_requests = request.POST.get('special_requests', '')
        vendor_ids = request.POST.getlist('vendors')

        venue = get_object_or_404(EventCentre, pk=venue_id)

        # Check if venue is already booked on that date
        existing = Booking.objects.filter(
            event_centre=venue,
            event_date=event_date,
            status__in=['pending', 'confirmed']
        ).exists()

        if existing:
            messages.error(request, f'{venue.name} is already booked on that date. Please choose another date.')
            return redirect('book_us')

        booking = Booking.objects.create(
            user=request.user,
            event_centre=venue,
            event_date=event_date,
            event_end_date=event_end_date,
            event_name=event_name,
            expected_guests=expected_guests,
            special_requests=special_requests,
            total_price=venue.price_per_day,
        )

        total = venue.price_per_day
        for vid in vendor_ids:
            try:
                vendor = Vendor.objects.get(pk=vid, is_available=True)
                BookingVendor.objects.create(booking=booking, vendor=vendor)
                total += vendor.price
            except Vendor.DoesNotExist:
                pass

        booking.total_price = total
        booking.save()

        # Notify vendors
        for bv in booking.bookingvendor_set.select_related('vendor').all():
            vendor = bv.vendor
            if vendor.contact_email:
                send_mail(
                    subject=f'New Booking: {event_name}',
                    message=f"""Hello {vendor.name},\n\nYou have been booked for:\n\nEvent: {event_name}\nDate: {event_date}\nVenue: {venue.name}\nClient: {request.user.get_full_name() or request.user.username}\nClient Email: {request.user.email}\n\nPlease log in to your dashboard for more details.\n\nCovent University Event Centre""",
                    from_email='noreply@cuevents.com',
                    recipient_list=[vendor.contact_email],
                    fail_silently=True,
                )

        # Notify user
        send_mail(
            subject=f'Booking Confirmation - {event_name}',
            message=f"""Hello {request.user.first_name or request.user.username},\n\nYour booking has been received!\n\nEvent: {event_name}\nDate: {event_date}\nVenue: {venue.name}\nTotal: ₦{total:,.2f}\nStatus: Pending\n\nWe will confirm your booking shortly.\n\nCovent University Event Centre""",
            from_email='noreply@cuevents.com',
            recipient_list=[request.user.email],
            fail_silently=True,
        )

        messages.success(request, f'Booking created successfully! Your booking ID is #{booking.id}. Total: ₦{total:,.2f}')
        return redirect('my_bookings')

    return redirect('book_us')


@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-created_at').prefetch_related('bookingvendor_set__vendor')
    return render(request, 'events/my_bookings.html', {'bookings': bookings})


@login_required
def cancel_booking(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    if booking.status in ['pending', 'confirmed']:
        booking.status = 'cancelled'
        booking.save()
        messages.success(request, 'Booking cancelled successfully.')
    else:
        messages.error(request, 'This booking cannot be cancelled.')
    return redirect('my_bookings')


def get_venue_availability(request, venue_id):
    venue = get_object_or_404(EventCentre, pk=venue_id)
    booked_dates = list(
        Booking.objects.filter(
            event_centre=venue,
            status__in=['pending', 'confirmed'],
            event_date__gte=date.today()
        ).values_list('event_date', flat=True)
    )
    return JsonResponse({
        'venue': venue.name,
        'price': str(venue.price_per_day),
        'capacity': venue.capacity,
        'booked_dates': [d.strftime('%Y-%m-%d') for d in booked_dates]
    })


def get_price_summary(request):
    venue_id = request.GET.get('venue')
    vendor_ids = request.GET.getlist('vendors[]')
    total = Decimal('0')
    breakdown = []

    if venue_id:
        try:
            venue = EventCentre.objects.get(pk=venue_id)
            total += venue.price_per_day
            breakdown.append({'name': venue.name, 'price': str(venue.price_per_day)})
        except EventCentre.DoesNotExist:
            pass

    for vid in vendor_ids:
        try:
            vendor = Vendor.objects.get(pk=vid)
            total += vendor.price
            breakdown.append({'name': vendor.name, 'price': str(vendor.price)})
        except Vendor.DoesNotExist:
            pass

    return JsonResponse({'total': str(total), 'breakdown': breakdown})


# Vendor dashboard (for vendors who registered)
@login_required
def vendor_dashboard(request):
    try:
        vendor = request.user.vendor_profile
        bookings = BookingVendor.objects.filter(vendor=vendor).select_related('booking__user', 'booking__event_centre').order_by('-booking__created_at')
        return render(request, 'events/vendor_dashboard.html', {'vendor': vendor, 'bookings': bookings})
    except Exception:
        messages.error(request, 'You do not have a vendor profile.')
        return redirect('home')
