from django.http import JsonResponse
from django.db import models
from django.db.models import Sum, Count
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import *
from .serializers import *
from .services import create_order, transition_order
from .ai_engine import classify_sentiment, forecast_item_demand, estimate_preparation_minutes

def health(request):
    return JsonResponse({"status":"ok","application":"DineFlow","mode":"local"})

@api_view(["GET"])
def dashboard(request):
    return Response({
        "orders_today": Order.objects.filter(created_at__date=timezone.now().date()).count(),
        "active_orders": Order.objects.exclude(status__in=["completed","cancelled","rejected"]).count(),
        "menu_items": MenuItem.objects.count(),
        "low_stock": Ingredient.objects.filter(current_stock__lte=models.F("reorder_level")).count(),
    })

@api_view(["GET"])
def menu_list(request):
    qs = MenuItem.objects.filter(available=True).select_related("category")
    branch = request.query_params.get("branch")
    if branch: qs = qs.filter(branch_id=branch)
    return Response(MenuItemSerializer(qs, many=True).data)

@api_view(["GET","POST"])
def table_list(request):
    if request.method == "GET":
        qs = DiningTable.objects.all()
        branch = request.query_params.get("branch")
        if branch: qs = qs.filter(branch_id=branch)
        return Response(TableSerializer(qs, many=True).data)
    serializer = TableSerializer(data=request.data)
    serializer.is_valid(raise_exception=True); serializer.save()
    return Response(serializer.data, status=201)

@api_view(["GET","POST"])
def order_list(request):
    if request.method == "GET":
        qs = Order.objects.prefetch_related("items").order_by("-created_at")[:100]
        return Response(OrderSerializer(qs, many=True).data)
    try:
        branch = Branch.objects.get(pk=request.data["branch"])
        order = create_order(branch=branch, items=request.data.get("items", []),
            order_type=request.data.get("order_type","dine_in"))
        return Response(OrderSerializer(order).data, status=201)
    except (KeyError, Branch.DoesNotExist, ValueError) as exc:
        return Response({"error":str(exc)}, status=400)

@api_view(["PATCH"])
def order_status(request, pk):
    try:
        order = Order.objects.get(pk=pk)
        updated = transition_order(order, request.data.get("status",""), request.user if request.user.is_authenticated else None)
        return Response(OrderSerializer(updated).data)
    except Order.DoesNotExist:
        return Response({"error":"Order not found"}, status=404)
    except ValueError as exc:
        return Response({"error":str(exc)}, status=400)

@api_view(["GET"])
def inventory_list(request):
    qs = Ingredient.objects.all().order_by("name")
    return Response(IngredientSerializer(qs, many=True).data)

@api_view(["GET"])
def analytics(request):
    completed = Order.objects.filter(status="completed")
    return Response({
        "completed_orders": completed.count(),
        "gross_sales": str(sum((i.unit_price*i.quantity for i in OrderItem.objects.filter(order__in=completed)), start=0)),
        "top_items": list(OrderItem.objects.filter(order__status="completed").values("item_name_snapshot").annotate(quantity=Sum("quantity")).order_by("-quantity")[:5]),
    })

@api_view(["POST"])
def review_analyze(request):
    text = request.data.get("text","")
    if not text.strip(): return Response({"error":"Review text is required"}, status=400)
    return Response(classify_sentiment(text))

@api_view(["GET"])
def ai_forecast(request, item_id):
    try: item = MenuItem.objects.get(pk=item_id)
    except MenuItem.DoesNotExist: return Response({"error":"Menu item not found"}, status=404)
    return Response({"item":item.name, **forecast_item_demand(item)})

@api_view(["GET"])
def ai_prep_estimate(request, item_id):
    try: item = MenuItem.objects.get(pk=item_id)
    except MenuItem.DoesNotExist: return Response({"error":"Menu item not found"}, status=404)
    active = Order.objects.exclude(status__in=["completed","cancelled","rejected"]).count()
    return Response({"item":item.name,"estimated_minutes":estimate_preparation_minutes(item, active)})
