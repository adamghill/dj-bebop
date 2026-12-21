from django.contrib import admin

from .models import Author, Book, Publisher, Review


class ReviewInline(admin.TabularInline):
    model = Review
    extra = 3


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = [
        "title",
        "isbn",
        "author",
        "publisher",
        "pages",
        "price",
        "rating",
        "in_print",
        "published",
        "updated",
    ]
    list_select_related = ["author", "publisher"]
    list_filter = ["in_print", "publisher", "published"]
    search_fields = ["title", "isbn"]
    date_hierarchy = "published"
    list_per_page = 100
    list_editable = ["pages", "price", "in_print"]
    inlines = [ReviewInline]


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ["name", "email", "born"]
    list_per_page = 100


admin.site.register(Publisher)
