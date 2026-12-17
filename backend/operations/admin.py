from django.contrib import admin
from .models import *
for model in [Hotel, Branch, StaffProfile, DiningTable, Category, MenuItem, Ingredient,
              RecipeLine, Customer, HotelRoom, RoomStay, Order, OrderItem, KitchenTicket,
              Invoice, Payment, StockMovement, Supplier, PurchaseOrder, PurchaseLine,
              Review, DemandPrediction, AuditLog]:
    admin.site.register(model)
