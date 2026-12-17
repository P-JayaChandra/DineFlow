from django.test import TestCase
from django.contrib.auth.models import User
from .models import Hotel, Branch, Category, MenuItem, Order
from .services import create_order, transition_order

class OrderWorkflowTests(TestCase):
    def setUp(self):
        self.hotel = Hotel.objects.create(name="Test Hotel")
        self.branch = Branch.objects.create(hotel=self.hotel, name="Main", code="TEST")
        category = Category.objects.create(branch=self.branch, name="Main Course")
        self.item = MenuItem.objects.create(branch=self.branch, category=category, name="Veg Pulao", price="120.00")
    def test_create_order(self):
        order = create_order(branch=self.branch, items=[{"menu_item_id":self.item.id,"quantity":2}])
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(order.items.first().unit_price, self.item.price)
    def test_status_transition(self):
        order = create_order(branch=self.branch, items=[{"menu_item_id":self.item.id}])
        transition_order(order, "confirmed")
        self.assertEqual(order.status, "confirmed")
