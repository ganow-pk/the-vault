from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """The site's user model.

    Defined on day one even though it adds nothing yet: Django recommends a custom user
    model for every new project because swapping it in later is a painful migration.
    Invites and vault memberships (v0.3) will hang off this model.
    """
