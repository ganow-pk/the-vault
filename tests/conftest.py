import pytest

PASSWORD = "a-long-test-passphrase-42"


@pytest.fixture
def password():
    return PASSWORD


@pytest.fixture
def user(django_user_model):
    return django_user_model.objects.create_user(username="pk", password=PASSWORD)
