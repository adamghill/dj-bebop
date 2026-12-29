"""JSON views for bench/json_bench.py, written as an app would, with nothing about dj-encore."""

from django.http import HttpResponse, JsonResponse
from django.template import engines

from project.shop.models import Order

FIELDS = ("id", "uuid", "number", "customer", "quantity", "total", "created", "updated")

PAGE = engines["django"].from_string(
    "<html><body><h1>Orders</h1>{{ orders|json_script:'orders-data' }}</body></html>"
)


def rows(request):
    return list(Order.objects.values(*FIELDS)[: int(request.GET["limit"])])


def order_detail(request, pk):
    return JsonResponse(Order.objects.values(*FIELDS, "details").get(pk=pk))


def order_list(request):
    orders = rows(request)
    return JsonResponse({"count": len(orders), "results": orders})


def order_page(request):
    return HttpResponse(PAGE.render({"orders": rows(request)}))
