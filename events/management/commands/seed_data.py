"""
CU Event Centre — Database Seed Command
========================================
Populates the database with:
  • 8  EventCentre venues  (from requirements doc)
  • 6  VendorCategories
  • 17 Vendors  (photographers, decorators, entertainment, MC, coordinators, catering)
  • 6  GalleryImage placeholder records
  • 3  demo User accounts  (admin / staff / regular user)
  • 5  demo Bookings in various statuses

Run:
    python manage.py seed_data
    python manage.py seed_data --clear      # wipe and re-seed
    python manage.py seed_data --no-users   # skip demo users
"""

import random
from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from events.models import (
    Booking,
    BookingVendor,
    EventCentre,
    GalleryImage,
    Vendor,
    VendorCategory,
)


# ─── Colour helpers ─────────────────────────────────────────────────────────
class C:
    BOLD  = "\033[1m"
    OK    = "\033[92m"
    WARN  = "\033[93m"
    ERR   = "\033[91m"
    CYAN  = "\033[96m"
    RESET = "\033[0m"


def ok(msg):    return f"{C.OK}✔  {msg}{C.RESET}"
def warn(msg):  return f"{C.WARN}⚠  {msg}{C.RESET}"
def info(msg):  return f"{C.CYAN}   {msg}{C.RESET}"
def head(msg):  return f"\n{C.BOLD}{C.CYAN}{'─'*55}\n   {msg}\n{'─'*55}{C.RESET}"


# ─── Fixture data ────────────────────────────────────────────────────────────

VENUES = [
    {
        "name": "Integrity Hall (Hall 1)",
        "slug": "hall1",
        "capacity": 2500,
        "price_per_day": Decimal("500000"),
        "description": (
            "Covenant University's flagship grand hall. Seats up to 2,500 guests "
            "in a fully air-conditioned, acoustically treated space with a professional "
            "PA system, LED stage lighting, and high-definition projection screens. "
            "Perfect for large conferences, award ceremonies, concerts, and mega weddings."
        ),
    },
    {
        "name": "Dilecta Hall (Hall 2)",
        "slug": "hall2",
        "capacity": 300,
        "price_per_day": Decimal("150000"),
        "description": (
            "An elegant mid-size hall finished in warm tones with crystal chandeliers. "
            "Accommodates 300 guests and features built-in AV equipment, a raised stage, "
            "and a spacious foyer for cocktail receptions. Ideal for weddings, corporate "
            "dinners, and graduation parties."
        ),
    },
    {
        "name": "Gentleness Hall (Hall 3)",
        "slug": "hall3",
        "capacity": 30,
        "price_per_day": Decimal("50000"),
        "description": (
            "An intimate, board-room-style hall seating up to 30 people. Equipped with "
            "a projector, whiteboard, and video-conferencing tools. Great for executive "
            "meetings, private seminars, and exclusive private dinners."
        ),
    },
    {
        "name": "Goodness Field",
        "slug": "field",
        "capacity": 500,
        "price_per_day": Decimal("200000"),
        "description": (
            "A sprawling open-air field framed by Covenant University's lush landscape. "
            "Accommodates up to 500 guests with a large covered stage, festival-grade "
            "lighting rigs, and generator backup. Perfect for outdoor concerts, cultural "
            "festivals, garden weddings, and sporting events."
        ),
    },
    {
        "name": "Swimming Pool Area",
        "slug": "pool",
        "capacity": 20,
        "price_per_day": Decimal("80000"),
        "description": (
            "An exclusive poolside venue for intimate celebrations. The Olympic-standard "
            "pool is surrounded by a tiled deck with sun loungers, a shaded bar counter, "
            "and ambient underwater lighting. Perfect for pool parties, product launches, "
            "and private social events of up to 20 people."
        ),
    },
    {
        "name": "Café 2",
        "slug": "cafe2",
        "capacity": 100,
        "price_per_day": Decimal("75000"),
        "description": (
            "A modern, café-style event space on the university campus. Features stylish "
            "furniture, natural lighting, a barista station, and a small stage area. "
            "Ideal for casual networking events, book launches, team retreats, and "
            "mid-size birthday celebrations."
        ),
    },
    {
        "name": "Open Garden",
        "slug": "open_garden",
        "capacity": 200,
        "price_per_day": Decimal("120000"),
        "description": (
            "A beautifully landscaped open garden with manicured lawns, tropical flower "
            "beds, and decorative gazebos. Accommodates 200 guests. The natural canopy "
            "provides shade during the day and fairy-light drapery creates a magical "
            "atmosphere at night. A favourite for garden weddings and engagement parties."
        ),
    },
    {
        "name": "Pall Mall Dining",
        "slug": "pall_mall",
        "capacity": 150,
        "price_per_day": Decimal("180000"),
        "description": (
            "An upscale banquet dining hall with polished marble floors, high ceilings, "
            "and floor-to-ceiling windows. Seats 150 guests in a formal layout and "
            "features an in-house kitchen, wine cellar, and dedicated serving staff. "
            "Ideal for formal dinners, award banquets, and gala receptions."
        ),
    },
]


CATEGORIES = [
    # (name, icon, vendors)
    (
        "Photography",
        "bi-camera",
        [
            {
                "name": "Daisy Photography",
                "price": Decimal("80000"),
                "description": (
                    "Award-winning event photography studio specialising in candid and "
                    "editorial-style coverage. Delivers full-resolution galleries within 72 hrs."
                ),
                "contact_email": "daisy@cuevents.com",
                "contact_phone": "08012345678",
            },
            {
                "name": "Nc Lauren Photography",
                "price": Decimal("70000"),
                "description": (
                    "Creative photographer known for dramatic lighting and cinematic "
                    "compositions. Includes 300+ edited images and a printed photo-book."
                ),
                "contact_email": "nclauren@cuevents.com",
                "contact_phone": "08023456789",
            },
            {
                "name": "Chukwuemeka Studios",
                "price": Decimal("55000"),
                "description": (
                    "Affordable documentary-style photography covering all key moments. "
                    "Package includes photo slideshow and digital album delivery."
                ),
                "contact_email": "emeka@cuevents.com",
                "contact_phone": "08034567890",
            },
        ],
    ),
    (
        "Decoration",
        "bi-palette",
        [
            {
                "name": "Phillips Decorations",
                "price": Decimal("120000"),
                "description": (
                    "Full-service event décor company offering bespoke floral arrangements, "
                    "draping, centrepiece design, and lighting installation."
                ),
                "contact_email": "phillips@cuevents.com",
                "contact_phone": "08045678901",
            },
            {
                "name": "Bloom & Style Décor",
                "price": Decimal("95000"),
                "description": (
                    "Specialists in contemporary and rustic event styling. "
                    "Services include balloon art, table-scaping, and themed décor."
                ),
                "contact_email": "bloom@cuevents.com",
                "contact_phone": "08056789012",
            },
            {
                "name": "Adunni Elegance",
                "price": Decimal("150000"),
                "description": (
                    "Premium luxury décor brand transforming venues with crystal "
                    "installations, Swarovski-inspired centrepieces, and bespoke archways."
                ),
                "contact_email": "adunni@cuevents.com",
                "contact_phone": "08067890123",
            },
        ],
    ),
    (
        "Entertainment",
        "bi-music-note-beamed",
        [
            {
                "name": "CU Live Band",
                "price": Decimal("100000"),
                "description": (
                    "8-piece live band performing Afrobeats, highlife, R&B, and gospel. "
                    "Includes sound engineer and full backline equipment."
                ),
                "contact_email": "liveband@cu.edu.ng",
                "contact_phone": "08078901234",
            },
            {
                "name": "CU Contemporary Choir",
                "price": Decimal("60000"),
                "description": (
                    "50-voice contemporary gospel choir delivering powerful, "
                    "spirit-filled performances tailored to your event theme."
                ),
                "contact_email": "contemp@cu.edu.ng",
                "contact_phone": "08089012345",
            },
            {
                "name": "CU Classical Choir",
                "price": Decimal("60000"),
                "description": (
                    "The university's acclaimed classical choir performing choral "
                    "masterworks. Perfect for formal graduation and award ceremonies."
                ),
                "contact_email": "classical@cu.edu.ng",
                "contact_phone": "08090123456",
            },
            {
                "name": "Covenant University Choir (Main)",
                "price": Decimal("80000"),
                "description": (
                    "The flagship CU Choir combining all voice parts for major "
                    "institutional events and grand celebrations."
                ),
                "contact_email": "choir@cu.edu.ng",
                "contact_phone": "08001234567",
            },
        ],
    ),
    (
        "MC / Emcee",
        "bi-mic",
        [
            {
                "name": "Miss Anita",
                "price": Decimal("50000"),
                "description": (
                    "Veteran bilingual (English/Yoruba) emcee with 10+ years experience "
                    "hosting weddings, corporate galas, and award nights."
                ),
                "contact_email": "anita@cuevents.com",
                "contact_phone": "08012378456",
            },
            {
                "name": "Phillips (MC)",
                "price": Decimal("45000"),
                "description": (
                    "High-energy MC known for crowd engagement, witty commentary, "
                    "and smooth transitions between programme segments."
                ),
                "contact_email": "mcp@cuevents.com",
                "contact_phone": "08056712390",
            },
        ],
    ),
    (
        "Event Coordination",
        "bi-clipboard-check",
        [
            {
                "name": "Miss Gift — Event Coordinator",
                "price": Decimal("150000"),
                "description": (
                    "Lead coordinator offering end-to-end planning: vendor liaison, "
                    "timeline management, on-the-day coordination, and post-event reporting."
                ),
                "contact_email": "gift@cuevents.com",
                "contact_phone": "08034567812",
            },
            {
                "name": "Miss Cindy — Assistant Coordinator",
                "price": Decimal("75000"),
                "description": (
                    "Detail-oriented assistant coordinator handling guest management, "
                    "seating charts, and supplier communication."
                ),
                "contact_email": "cindy@cuevents.com",
                "contact_phone": "08045671234",
            },
        ],
    ),
    (
        "Catering",
        "bi-cup-hot",
        [
            {
                "name": "CU Catering — Full Package",
                "price": Decimal("200000"),
                "description": (
                    "Complete catering service for up to 100 guests including buffet, "
                    "drinks, small chops, and dessert. Additional guests billed at ₦1,500/head."
                ),
                "contact_email": "catering@cu.edu.ng",
                "contact_phone": "08023456781",
            },
            {
                "name": "CU Catering — Drinks & Beverages",
                "price": Decimal("50000"),
                "description": (
                    "Full bar service including soft drinks, juices, water, and "
                    "mocktails for up to 100 guests. Serving staff included."
                ),
                "contact_email": "drinks@cu.edu.ng",
                "contact_phone": "08034561234",
            },
            {
                "name": "CU Catering — Event Cake",
                "price": Decimal("30000"),
                "description": (
                    "Custom-designed event cakes baked in-house. Flavours include "
                    "vanilla, red velvet, chocolate fudge, and fruit. Delivery included."
                ),
                "contact_email": "cakes@cu.edu.ng",
                "contact_phone": "08045123456",
            },
        ],
    ),
]


GALLERY_RECORDS = [
    {"title": "Integrity Hall — Annual Gala 2023",       "caption": "The grand hall dressed for 1,500 guests"},
    {"title": "Open Garden — Garden Wedding",            "caption": "A sunset ceremony in the university gardens"},
    {"title": "Goodness Field — CU Cultural Night",     "caption": "Outdoor stage performance under the stars"},
    {"title": "Dilecta Hall — Corporate Awards Dinner", "caption": "Black-tie awards ceremony for 280 guests"},
    {"title": "Pall Mall — Graduation Banquet",          "caption": "Formal dinner for graduating class of 2023"},
    {"title": "Café 2 — Alumni Networking",              "caption": "Casual networking evening for CU alumni"},
]


DEMO_USERS = [
    # (username, password, first, last, email, is_staff, is_superuser)
    ("admin",      "Admin@1234",    "Admin",   "CUEvents",  "admin@cuevents.com",       True,  True),
    ("staff_user", "Staff@1234",    "Chiamaka", "Okonkwo",  "chiamaka@cuevents.com",    True,  False),
    ("demo_user",  "Demo@1234",     "Emeka",   "Adeyemi",   "emeka.adeyemi@gmail.com",  False, False),
]


# ─── Command ─────────────────────────────────────────────────────────────────

class Command(BaseCommand):
    help = "Seed CU Event Centre database with fixtures"

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Delete existing data before seeding",
        )
        parser.add_argument(
            "--no-users",
            action="store_true",
            help="Skip creating demo user accounts",
        )

    # ── main ──────────────────────────────────────────────────────────────
    def handle(self, *args, **options):
        self.stdout.write(head("CU Event Centre — Database Seeder"))

        if options["clear"]:
            self._clear()

        venues   = self._seed_venues()
        cats     = self._seed_categories_and_vendors()
        self._seed_gallery(venues)

        users = {}
        if not options["no_users"]:
            users = self._seed_users()
            self._seed_bookings(venues, cats, users)

        self._summary(venues, cats, users)

    # ── clear ─────────────────────────────────────────────────────────────
    def _clear(self):
        self.stdout.write(head("Clearing existing data"))
        models = [BookingVendor, Booking, GalleryImage, Vendor, VendorCategory, EventCentre]
        for m in models:
            count, _ = m.objects.all().delete()
            self.stdout.write(ok(f"Deleted {count:>3} {m.__name__} records"))
        # also remove non-superuser demo accounts by username pattern
        User.objects.filter(username__in=["staff_user", "demo_user"]).delete()
        self.stdout.write(ok("Removed demo users"))

    # ── venues ────────────────────────────────────────────────────────────
    def _seed_venues(self):
        self.stdout.write(head("Seeding Venues"))
        created = []
        for v in VENUES:
            obj, new = EventCentre.objects.get_or_create(slug=v["slug"], defaults=v)
            if not new:
                # update price/description in case they changed
                for field in ("name", "capacity", "price_per_day", "description"):
                    setattr(obj, field, v[field])
                obj.save()
            status = "created" if new else "updated"
            self.stdout.write(ok(f"{status:7s}  {obj.name}  (₦{obj.price_per_day:,.0f}/day  ·  cap {obj.capacity})"))
            created.append(obj)
        return created

    # ── categories + vendors ──────────────────────────────────────────────
    def _seed_categories_and_vendors(self):
        self.stdout.write(head("Seeding Vendor Categories & Vendors"))
        cat_objects = []
        for (cat_name, icon, vendors) in CATEGORIES:
            cat, _ = VendorCategory.objects.get_or_create(name=cat_name, defaults={"icon": icon})
            cat_objects.append(cat)
            self.stdout.write(info(f"Category: {cat_name}"))
            for vdata in vendors:
                v, new = Vendor.objects.get_or_create(
                    contact_email=vdata["contact_email"],
                    defaults={**vdata, "category": cat},
                )
                if not new:
                    v.category = cat
                    v.price = vdata["price"]
                    v.description = vdata["description"]
                    v.save()
                status = "+" if new else "~"
                self.stdout.write(ok(f"  [{status}] {v.name}  →  ₦{v.price:,.0f}"))
        return cat_objects

    # ── gallery ───────────────────────────────────────────────────────────
    def _seed_gallery(self, venues):
        self.stdout.write(head("Seeding Gallery Records"))
        venue_cycle = venues[:]
        for i, rec in enumerate(GALLERY_RECORDS):
            venue = venue_cycle[i % len(venue_cycle)]
            g, new = GalleryImage.objects.get_or_create(
                title=rec["title"],
                defaults={"caption": rec["caption"], "event_centre": venue, "is_featured": i < 3},
            )
            status = "created" if new else "exists"
            self.stdout.write(ok(f"{status:7s}  {g.title}"))

    # ── demo users ────────────────────────────────────────────────────────
    def _seed_users(self):
        self.stdout.write(head("Seeding Demo Users"))
        user_map = {}
        for username, password, first, last, email, is_staff, is_su in DEMO_USERS:
            user, new = User.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": first,
                    "last_name":  last,
                    "email":      email,
                    "is_staff":   is_staff,
                    "is_superuser": is_su,
                },
            )
            if new:
                user.set_password(password)
                user.save()
            label = "superuser" if is_su else ("staff" if is_staff else "user")
            status = "created" if new else "exists"
            self.stdout.write(ok(f"  [{label:9s}]  {username:12s}  pw={password}  — {status}"))
            user_map[username] = user
        return user_map

    # ── demo bookings ─────────────────────────────────────────────────────
    def _seed_bookings(self, venues, cats, users):
        self.stdout.write(head("Seeding Demo Bookings"))
        if "demo_user" not in users:
            self.stdout.write(warn("No demo_user found — skipping bookings"))
            return

        demo = users["demo_user"]

        # Gather a couple of vendors for demo bookings
        try:
            daisy   = Vendor.objects.get(contact_email="daisy@cuevents.com")
            phillips_decor = Vendor.objects.get(contact_email="phillips@cuevents.com")
            miss_gift      = Vendor.objects.get(contact_email="gift@cuevents.com")
            catering       = Vendor.objects.get(contact_email="catering@cu.edu.ng")
            miss_anita     = Vendor.objects.get(contact_email="anita@cuevents.com")
        except Vendor.DoesNotExist as exc:
            self.stdout.write(warn(f"Vendor lookup failed ({exc}) — skipping bookings"))
            return

        hall1   = EventCentre.objects.get(slug="hall1")
        hall2   = EventCentre.objects.get(slug="hall2")
        garden  = EventCentre.objects.get(slug="open_garden")
        pool    = EventCentre.objects.get(slug="pool")
        pall    = EventCentre.objects.get(slug="pall_mall")

        today = date.today()

        bookings_data = [
            {
                "event_name":      "Annual Staff Awards Gala",
                "event_centre":    hall1,
                "event_date":      today + timedelta(days=30),
                "expected_guests": 800,
                "status":          "confirmed",
                "total_price":     Decimal("950000"),
                "special_requests": "VIP section required near the stage for 50 executives.",
                "vendors":         [daisy, phillips_decor, miss_gift, miss_anita],
            },
            {
                "event_name":      "Adeyemi–Okonkwo Wedding Reception",
                "event_centre":    hall2,
                "event_date":      today + timedelta(days=60),
                "expected_guests": 250,
                "status":          "pending",
                "total_price":     Decimal("595000"),
                "special_requests": "Bride requests ivory and gold colour scheme throughout.",
                "vendors":         [daisy, phillips_decor, catering],
            },
            {
                "event_name":      "CU Alumni Networking Night",
                "event_centre":    garden,
                "event_date":      today + timedelta(days=14),
                "expected_guests": 150,
                "status":          "confirmed",
                "total_price":     Decimal("320000"),
                "special_requests": "Cocktail tables only — no formal seating arrangement.",
                "vendors":         [miss_anita],
            },
            {
                "event_name":      "Executive Pool Party",
                "event_centre":    pool,
                "event_date":      today - timedelta(days=10),   # past
                "expected_guests": 18,
                "status":          "completed",
                "total_price":     Decimal("180000"),
                "special_requests": "",
                "vendors":         [catering],
            },
            {
                "event_name":      "Year-End Graduation Banquet",
                "event_centre":    pall,
                "event_date":      today - timedelta(days=3),
                "expected_guests": 120,
                "status":          "cancelled",
                "total_price":     Decimal("380000"),
                "special_requests": "Cancelled by client — full refund requested.",
                "vendors":         [daisy, catering],
            },
        ]

        for b in bookings_data:
            vendors = b.pop("vendors")
            # avoid duplicate bookings per venue/date
            existing = Booking.objects.filter(
                event_centre=b["event_centre"],
                event_date=b["event_date"],
                event_name=b["event_name"],
            ).first()
            if existing:
                self.stdout.write(warn(f"  Skip (already exists): {b['event_name']}"))
                continue

            booking = Booking.objects.create(user=demo, **b)
            for vendor in vendors:
                BookingVendor.objects.get_or_create(booking=booking, vendor=vendor)
            self.stdout.write(
                ok(f"  [{booking.status:9s}]  {booking.event_name}  ·  {booking.event_date}  ·  ₦{booking.total_price:,.0f}")
            )

    # ── summary ───────────────────────────────────────────────────────────
    def _summary(self, venues, cats, users):
        self.stdout.write(head("Seed Complete — Summary"))
        self.stdout.write(ok(f"Venues   : {EventCentre.objects.count()}"))
        self.stdout.write(ok(f"Categories: {VendorCategory.objects.count()}"))
        self.stdout.write(ok(f"Vendors  : {Vendor.objects.count()}"))
        self.stdout.write(ok(f"Gallery  : {GalleryImage.objects.count()}"))
        self.stdout.write(ok(f"Users    : {User.objects.count()}"))
        self.stdout.write(ok(f"Bookings : {Booking.objects.count()}"))

        if users:
            self.stdout.write(f"\n{C.BOLD}Demo Login Credentials{C.RESET}")
            rows = [
                ("admin",      "Admin@1234",  "Superuser — full admin access"),
                ("staff_user", "Staff@1234",  "Staff — admin panel read access"),
                ("demo_user",  "Demo@1234",   "Regular user — demo bookings"),
            ]
            for username, pw, role in rows:
                self.stdout.write(f"  {C.CYAN}{username:12s}{C.RESET}  {pw:14s}  {role}")

        self.stdout.write(f"\n{C.OK}{C.BOLD}  All done! Run: python manage.py runserver{C.RESET}\n")
