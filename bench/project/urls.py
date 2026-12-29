from django.contrib import admin
from django.urls import path

from project.shop import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("orders/<int:pk>.json", views.order_detail),
    path("orders.json", views.order_list),
    path("orders", views.order_page),
]
