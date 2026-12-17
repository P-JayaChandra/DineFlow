from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import uuid

def generate_order_number():
    return "DF-" + uuid.uuid4().hex[:10].upper()

class Timestamped(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        abstract = True

class Hotel(Timestamped):
    name = models.CharField(max_length=160)
    address = models.TextField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    class Meta: ordering = ["name"]
    def __str__(self): return self.name

class Branch(Timestamped):
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name="branches")
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=24, unique=True)
    is_active = models.BooleanField(default=True)
    def __str__(self): return f"{self.hotel.name} / {self.name}"

class StaffProfile(Timestamped):
    ROLE_CHOICES = [(x, x.title()) for x in ["admin","manager","receptionist","waiter","kitchen","cashier"]]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="waiter")
    employee_code = models.CharField(max_length=30, unique=True)
    active = models.BooleanField(default=True)

class DiningTable(Timestamped):
    STATUS = [("available","Available"),("occupied","Occupied"),("reserved","Reserved"),("cleaning","Cleaning")]
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name="tables")
    number = models.CharField(max_length=16)
    capacity = models.PositiveSmallIntegerField(default=2)
    status = models.CharField(max_length=16, choices=STATUS, default="available")
    qr_token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    class Meta:
        unique_together = ("branch","number")
        ordering = ["number"]
    def __str__(self): return f"Table {self.number}"

class Category(Timestamped):
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE)
    name = models.CharField(max_length=80)
    active = models.BooleanField(default=True)
    def __str__(self): return self.name

class MenuItem(Timestamped):
    FOOD_TYPES = [("veg","Vegetarian"),("non_veg","Non-vegetarian"),("vegan","Vegan")]
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="items")
    name = models.CharField(max_length=140)
    description = models.TextField(blank=True)
    food_type = models.CharField(max_length=12, choices=FOOD_TYPES, default="veg")
    price = models.DecimalField(max_digits=10, decimal_places=2)
    available = models.BooleanField(default=True)
    preparation_minutes = models.PositiveSmallIntegerField(default=15)
    def __str__(self): return self.name

class Ingredient(Timestamped):
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE)
    name = models.CharField(max_length=120)
    unit = models.CharField(max_length=20, default="g")
    current_stock = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    reorder_level = models.DecimalField(max_digits=12, decimal_places=3, default=0)
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    expiry_date = models.DateField(null=True, blank=True)
    def __str__(self): return self.name

class RecipeLine(Timestamped):
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE, related_name="recipe_lines")
    ingredient = models.ForeignKey(Ingredient, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=12, decimal_places=3)
    class Meta: unique_together = ("menu_item","ingredient")

class Customer(Timestamped):
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    def __str__(self): return self.name

class HotelRoom(Timestamped):
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE)
    room_number = models.CharField(max_length=16)
    active = models.BooleanField(default=True)
    class Meta: unique_together = ("branch","room_number")

class RoomStay(Timestamped):
    guest = models.ForeignKey(Customer, on_delete=models.PROTECT)
    room = models.ForeignKey(HotelRoom, on_delete=models.PROTECT)
    check_in = models.DateTimeField(default=timezone.now)
    check_out = models.DateTimeField(null=True, blank=True)
    active = models.BooleanField(default=True)

class Order(Timestamped):
    TYPES = [("dine_in","Dine-in"),("takeaway","Takeaway"),("room_service","Room service")]
    STATUSES = [(x,x.replace("_"," ").title()) for x in ["placed","confirmed","preparing","ready","served","completed","cancelled","rejected"]]
    number = models.CharField(max_length=32, unique=True, default=generate_order_number)
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, null=True, blank=True)
    table = models.ForeignKey(DiningTable, on_delete=models.PROTECT, null=True, blank=True)
    room_stay = models.ForeignKey(RoomStay, on_delete=models.PROTECT, null=True, blank=True)
    order_type = models.CharField(max_length=16, choices=TYPES, default="dine_in")
    status = models.CharField(max_length=16, choices=STATUSES, default="placed")
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    def __str__(self): return self.number

class OrderItem(Timestamped):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    menu_item = models.ForeignKey(MenuItem, on_delete=models.PROTECT)
    item_name_snapshot = models.CharField(max_length=140)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveSmallIntegerField(default=1)
    notes = models.CharField(max_length=255, blank=True)
    @property
    def line_total(self): return self.unit_price * self.quantity

class KitchenTicket(Timestamped):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="tickets")
    station = models.CharField(max_length=80, default="Main Kitchen")
    status = models.CharField(max_length=16, default="pending")
    started_at = models.DateTimeField(null=True, blank=True)
    ready_at = models.DateTimeField(null=True, blank=True)

class Invoice(Timestamped):
    order = models.OneToOneField(Order, on_delete=models.PROTECT, related_name="invoice")
    invoice_number = models.CharField(max_length=32, unique=True)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=12, decimal_places=2)

class Payment(Timestamped):
    METHODS = [("cash","Cash"),("card","Card - recorded"),("upi","UPI - recorded"),("room_folio","Room folio")]
    invoice = models.ForeignKey(Invoice, on_delete=models.PROTECT, related_name="payments")
    method = models.CharField(max_length=20, choices=METHODS)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    reference = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=16, default="recorded")

class StockMovement(Timestamped):
    TYPES = [("purchase","Purchase"),("consumption","Consumption"),("waste","Waste"),("adjustment","Adjustment"),("reservation","Reservation"),("release","Release")]
    ingredient = models.ForeignKey(Ingredient, on_delete=models.PROTECT)
    movement_type = models.CharField(max_length=16, choices=TYPES)
    quantity = models.DecimalField(max_digits=12, decimal_places=3)
    note = models.CharField(max_length=255, blank=True)
    order = models.ForeignKey(Order, null=True, blank=True, on_delete=models.SET_NULL)

class Supplier(Timestamped):
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE)
    name = models.CharField(max_length=140)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)

class PurchaseOrder(Timestamped):
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT)
    status = models.CharField(max_length=16, default="draft")
    expected_date = models.DateField(null=True, blank=True)

class PurchaseLine(Timestamped):
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.CASCADE, related_name="lines")
    ingredient = models.ForeignKey(Ingredient, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=12, decimal_places=3)
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2)

class Review(Timestamped):
    customer = models.ForeignKey(Customer, null=True, blank=True, on_delete=models.SET_NULL)
    order = models.ForeignKey(Order, null=True, blank=True, on_delete=models.SET_NULL)
    rating = models.PositiveSmallIntegerField(default=5)
    text = models.TextField()
    sentiment = models.CharField(max_length=16, blank=True)

class DemandPrediction(Timestamped):
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE)
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    prediction_date = models.DateField()
    predicted_quantity = models.DecimalField(max_digits=10, decimal_places=2)
    model_name = models.CharField(max_length=80, default="moving-average-baseline")

class AuditLog(Timestamped):
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=80)
    entity = models.CharField(max_length=80)
    entity_id = models.CharField(max_length=64, blank=True)
    detail = models.JSONField(default=dict, blank=True)
