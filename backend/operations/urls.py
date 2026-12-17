from django.urls import path
from . import views
urlpatterns = [
    path("dashboard/", views.dashboard),
    path("menu/", views.menu_list),
    path("tables/", views.table_list),
    path("orders/", views.order_list),
    path("orders/<int:pk>/status/", views.order_status),
    path("inventory/", views.inventory_list),
    path("analytics/", views.analytics),
    path("ai/review-analyze/", views.review_analyze),
    path("ai/forecast/<int:item_id>/", views.ai_forecast),
    path("ai/preparation/<int:item_id>/", views.ai_prep_estimate),
]
