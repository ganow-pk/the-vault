from django.contrib.auth.decorators import login_not_required
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from vaults.access import visible_vaults

# Every view needs a logged-in user (LoginRequiredMiddleware) unless it is marked
# @login_not_required here. Public views are listed and justified in
# tests/test_access_control.py; adding one without updating that list fails CI.


@login_not_required
@require_GET
def landing(request):
    """Public front door: says what the site is and offers the login button. No data."""
    return render(request, "core/landing.html")


@require_GET
def dashboard(request):
    """The signed-in home page: one door per vault this person may open."""
    return render(request, "core/dashboard.html", {"vaults": visible_vaults(request.user)})


@login_not_required
@require_GET
@never_cache
def healthz(request):
    """Liveness check for the host. Deliberately reveals nothing (no version, no config)."""
    return JsonResponse({"status": "ok"})
