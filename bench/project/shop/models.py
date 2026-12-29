from django.core.serializers.json import DjangoJSONEncoder
from django.db import models


class Publisher(models.Model):
    name = models.CharField(max_length=100)
    country = models.CharField(max_length=2)

    def __str__(self):
        return self.name


class Author(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    born = models.DateField()

    def __str__(self):
        return self.name


class Book(models.Model):
    title = models.CharField(max_length=200)
    isbn = models.CharField(max_length=13)
    author = models.ForeignKey(Author, on_delete=models.CASCADE)
    publisher = models.ForeignKey(Publisher, on_delete=models.CASCADE)
    pages = models.IntegerField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    rating = models.FloatField()
    in_print = models.BooleanField(default=True)
    published = models.DateField()
    updated = models.DateTimeField()
    website = models.URLField(blank=True)

    def __str__(self):
        return self.title


class Review(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="reviews")
    reviewer = models.CharField(max_length=100)
    stars = models.PositiveSmallIntegerField()
    created = models.DateTimeField()
    verified = models.BooleanField(default=False)


class Order(models.Model):
    """bench/json_bench.py's rows, with the types a JSON API sends. Not in the admin."""

    uuid = models.UUIDField()
    number = models.CharField(max_length=20)
    customer = models.CharField(max_length=100)
    quantity = models.IntegerField()
    total = models.DecimalField(max_digits=10, decimal_places=2)
    created = models.DateTimeField()
    updated = models.DateTimeField()
    details = models.JSONField(encoder=DjangoJSONEncoder, default=dict)
