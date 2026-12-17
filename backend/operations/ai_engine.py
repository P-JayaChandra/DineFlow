from collections import defaultdict
from statistics import mean
from datetime import timedelta
from django.utils import timezone
from django.db import models
from .models import Order, OrderItem, Review, Ingredient, StockMovement

def forecast_item_demand(menu_item, days=7):
    """Local baseline forecast from completed order history; no external AI service."""
    cutoff = timezone.now() - timedelta(days=56)
    rows = OrderItem.objects.filter(menu_item=menu_item, order__created_at__gte=cutoff,
                                    order__status="completed").values_list("quantity","order__created_at")
    daily = defaultdict(int)
    for quantity, created in rows:
        daily[created.date()] += quantity
    values = list(daily.values())
    if not values:
        return {"predicted_daily_quantity": 0.0, "method":"no-history"}
    recent = values[-14:]
    return {"predicted_daily_quantity": round(mean(recent),2), "method":"moving-average-baseline"}

def classify_sentiment(text):
    """Transparent keyword baseline. Replace with a trained local NLP model when labeled data exists."""
    positive = {"good","great","excellent","tasty","delicious","friendly","fast","clean","fresh"}
    negative = {"bad","slow","cold","late","rude","dirty","poor","stale","wrong","delay"}
    words = {w.strip(".,!?;:").lower() for w in text.split()}
    score = len(words & positive) - len(words & negative)
    label = "positive" if score > 0 else "negative" if score < 0 else "neutral"
    return {"sentiment":label,"score":score,"method":"keyword-baseline"}

def recommend_items(menu_items, preferred_types=None, limit=5):
    preferred_types = set(preferred_types or [])
    available = [m for m in menu_items if m.available]
    ranked = sorted(available, key=lambda m: (m.food_type in preferred_types, -float(m.price)), reverse=True)
    return ranked[:limit]

def detect_low_stock():
    return list(Ingredient.objects.filter(current_stock__lte=models.F("reorder_level")).values(
        "id","name","current_stock","reorder_level"))

def estimate_preparation_minutes(menu_item, active_order_count=0):
    base = menu_item.preparation_minutes
    return max(1, round(base * (1 + min(active_order_count, 20) * 0.035), 1))
