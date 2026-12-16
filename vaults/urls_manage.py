from django.urls import path

from vaults import views_manage

app_name = "manage"

urlpatterns = [
    path("", views_manage.people, name="people"),
    path("<int:user_id>/", views_manage.person, name="person"),
]
