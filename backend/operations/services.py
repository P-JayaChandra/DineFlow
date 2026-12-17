from decimal import Decimal
from django.db import transaction
from django.utils import timezone
from .models import Order, OrderItem, MenuItem, Invoice, KitchenTicket, StockMovement, Ingredient, AuditLog

ALLOWED_TRANSITIONS = {
    "placed": {"confirmed","rejected","cancelled"},
    "confirmed": {"preparing","cancelled"},
    "preparing": {"ready","cancelled"},
    "ready": {"served"},
    "served": {"completed"},
    "completed": set(), "cancelled": set(), "rejected": set(),
}

@transaction.atomic
def create_order(*, branch, items, order_type="dine_in", customer=None, table=None, room_stay=None, user=None):
    order = Order.objects.create(branch=branch, order_type=order_type, customer=customer,
                                 table=table, room_stay=room_stay, created_by=user)
    for row in items:
        menu = MenuItem.objects.select_for_update().get(pk=row["menu_item_id"], branch=branch, available=True)
        quantity = int(row.get("quantity", 1))
        if quantity < 1 or quantity > 50:
            raise ValueError("Quantity must be between 1 and 50.")
        OrderItem.objects.create(order=order, menu_item=menu, item_name_snapshot=menu.name,
                                 unit_price=menu.price, quantity=quantity, notes=row.get("notes",""))
    KitchenTicket.objects.create(order=order)
    return order

@transaction.atomic
def transition_order(order, new_status, user=None):
    if new_status not in ALLOWED_TRANSITIONS.get(order.status, set()):
        raise ValueError(f"Invalid transition: {order.status} -> {new_status}")
    old = order.status
    order.status = new_status
    order.save(update_fields=["status","updated_at"])
    AuditLog.objects.create(user=user, action="order_status_changed", entity="Order",
                            entity_id=str(order.pk), detail={"from":old,"to":new_status})
    if new_status == "completed":
        consume_recipe_stock(order)
    return order

@transaction.atomic
def consume_recipe_stock(order):
    for line in OrderItem.objects.filter(order=order).select_related("menu_item"):
        for recipe in line.menu_item.recipe_lines.select_related("ingredient"):
            ingredient = Ingredient.objects.select_for_update().get(pk=recipe.ingredient_id)
            amount = recipe.quantity * line.quantity
            if ingredient.current_stock < amount:
                raise ValueError(f"Insufficient stock for {ingredient.name}")
            ingredient.current_stock -= amount
            ingredient.save(update_fields=["current_stock","updated_at"])
            StockMovement.objects.create(ingredient=ingredient, movement_type="consumption",
                                         quantity=amount, order=order, note="Recipe consumption")
