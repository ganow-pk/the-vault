from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """The site's user model.

    Defined on day one even though it adds nothing yet: Django recommends a custom user
    model for every new project because swapping it in later is a painful migration.
    Vaults, boxes and per-box access (v0.3) and invites (v0.5) will hang off this model.
    """
