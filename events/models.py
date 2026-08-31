from django.db import models
from django.contrib.auth.models import User


class EventCentre(models.Model):
    HALL_CHOICES = [
        ('hall1', 'Integrity Hall (Hall 1)'),
        ('hall2', 'Dilecta Hall (Hall 2)'),
        ('hall3', 'Gentleness Hall (Hall 3)'),
        ('field', 'Goodness Field'),
        ('pool', 'Swimming Pool'),
        ('cafe2', 'Cafe 2'),
        ('open_garden', 'Open Garden'),
        ('pall_mall', 'Pall Mall Dining'),
    ]

    name = models.CharField(max_length=200)
    slug = models.CharField(max_length=50, choices=HALL_CHOICES, unique=True)
    capacity = models.IntegerField()
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    image = models.ImageField(upload_to='venues/', blank=True, null=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class VendorCategory(models.Model):
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=50, default='bi-star')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = 'Vendor Categories'


class Vendor(models.Model):
    name = models.CharField(max_length=200)
    category = models.ForeignKey(VendorCategory, on_delete=models.CASCADE, related_name='vendors')
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=20, blank=True)
    image = models.ImageField(upload_to='vendors/', blank=True, null=True)
    is_available = models.BooleanField(default=True)
    is_vendor_account = models.BooleanField(default=False)
    user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='vendor_profile')

    def __str__(self):
        return f"{self.name} ({self.category})"


class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    event_centre = models.ForeignKey(EventCentre, on_delete=models.CASCADE, related_name='bookings')
    event_date = models.DateField()
    event_end_date = models.DateField(null=True, blank=True)
    event_name = models.CharField(max_length=300)
    expected_guests = models.IntegerField()
    vendors = models.ManyToManyField(Vendor, blank=True, through='BookingVendor')
    total_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    special_requests = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.event_name} - {self.event_date} ({self.user.username})"

    def calculate_total(self):
        total = self.event_centre.price_per_day
        for bv in self.bookingvendor_set.all():
            total += bv.vendor.price
        self.total_price = total
        self.save()
        return total


class BookingVendor(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE)
    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE)
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ('booking', 'vendor')


class GalleryImage(models.Model):
    title = models.CharField(max_length=200)
    image = models.ImageField(upload_to='gallery/')
    event_centre = models.ForeignKey(EventCentre, on_delete=models.SET_NULL, null=True, blank=True)
    caption = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_featured = models.BooleanField(default=False)

    def __str__(self):
        return self.title
