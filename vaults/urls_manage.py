from django.urls import path

from vaults import views_manage

app_name = "manage"

urlpatterns = [
    path("", views_manage.grid, name="grid"),
]
