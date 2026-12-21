"""The admin pages the benchmark and the identity test request."""

PAGES = {
    "index": "/admin/",
    "book changelist (100 rows, list_editable)": "/admin/shop/book/",
    "book changelist filtered + search": "/admin/shop/book/?in_print__exact=1&q=Book&published__year=2010",
    "book change form (10 inline reviews)": "/admin/shop/book/1/change/",
    "book add form": "/admin/shop/book/add/",
    "author changelist (100 rows)": "/admin/shop/author/",
    "user changelist": "/admin/auth/user/",
    "user change form": "/admin/auth/user/1/change/",
}
