from config import __version__


def app_version(request):
    """Show the running version to signed-in users only.

    Anonymous visitors don't get it: a version number helps attackers match known flaws.
    """
    user = getattr(request, "user", None)
    if user is not None and user.is_authenticated:
        return {"app_version": __version__}
    return {}
