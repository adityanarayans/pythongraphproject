from django.urls import path
from . import views

urlpatterns = [
    path("revenue/", views.get_revenue),
    path("top-customers/", views.get_top_customers),
    path("categories/", views.get_categories),
    path("regions/", views.get_regions),
    path("health/", views.health),
]