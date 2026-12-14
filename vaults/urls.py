from django.urls import path

from vaults import views

app_name = "vaults"

urlpatterns = [
    path("<slug:vault_slug>/", views.vault_detail, name="vault"),
    path("<slug:vault_slug>/<slug:box_slug>/", views.box_detail, name="box"),
]
