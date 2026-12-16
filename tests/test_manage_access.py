"""Who sees what (#15): the owner ticks and un-ticks boxes for each person.

Made-up test data only.
"""

import pytest
from django.test import Client
from django.urls import reverse

from vaults.models import Box, BoxAccess, Vault, VaultBox

pytestmark = pytest.mark.django_db


@pytest.fixture
def world(django_user_model, password):
    """Family = [Recipes, Garden], Office = [Secrets]. Alice is ticked for Family › Recipes."""
    recipes = Box.objects.create(name="Recipes", slug="recipes", kind="cooking")
    garden = Box.objects.create(name="Garden", slug="garden", kind="collection")
    secrets = Box.objects.create(name="Secrets", slug="secrets", kind="tickets", sensitive=True)
    family = Vault.objects.create(name="Family", slug="family")
    office = Vault.objects.create(name="Office", slug="office")
    entries = {
        "recipes": VaultBox.objects.create(vault=family, box=recipes, position=0),
        "garden": VaultBox.objects.create(vault=family, box=garden, position=1),
        "secrets": VaultBox.objects.create(vault=office, box=secrets, position=0),
    }
    owner = django_user_model.objects.create_superuser(username="owner", password=password)
    alice = django_user_model.objects.create_user(username="alice", password=password)
    bob = django_user_model.objects.create_user(username="bob", password=password)
    BoxAccess.objects.create(user=alice, entry=entries["recipes"], granted_by=owner)
    return {
        "owner": owner,
        "alice": alice,
        "bob": bob,
        "family": family,
        "office": office,
        **entries,
    }


def as_user(client, user, password):
    assert client.login(username=user.username, password=password)
    return client


def person_url(user):
    return reverse("manage:person", args=[user.pk])


def ticks(user):
    return sorted(str(a.entry) for a in BoxAccess.objects.filter(user=user))


# --- owner only ----------------------------------------------------------------------


@pytest.mark.parametrize("page", ["people", "person"])
def test_a_person_gets_not_found_on_the_owner_pages(client, world, password, page):
    as_user(client, world["alice"], password)
    url = reverse("manage:people") if page == "people" else person_url(world["bob"])
    assert client.get(url).status_code == 404


def test_the_owner_pages_need_a_login(client, world):
    response = client.get(reverse("manage:people"))
    assert response.status_code == 302
    assert reverse("login") in response.url


def test_only_owners_see_the_header_link(client, world, password):
    as_user(client, world["alice"], password)
    assert b'data-test="who-sees-what-link"' not in client.get(reverse("dashboard")).content
    as_user(client, world["owner"], password)
    assert b'data-test="who-sees-what-link"' in client.get(reverse("dashboard")).content


# --- the people list -----------------------------------------------------------------


def test_people_list_shows_people_with_their_open_box_count_and_no_owners(client, world, password):
    as_user(client, world["owner"], password)
    page = client.get(reverse("manage:people")).content.decode()
    assert page.count('data-test="person-card"') == 2
    assert ">alice<" in page and ">bob<" in page and ">owner<" not in page
    assert "1 box open" in page and "0 boxes open" in page


def test_an_owner_has_no_tick_page_and_a_missing_person_is_not_found(client, world, password):
    as_user(client, world["owner"], password)
    assert client.get(person_url(world["owner"])).status_code == 404
    assert client.get(reverse("manage:person", args=[99999])).status_code == 404


# --- ticking and un-ticking ----------------------------------------------------------


def test_the_person_page_shows_every_vault_with_current_ticks(client, world, password):
    as_user(client, world["owner"], password)
    page = client.get(person_url(world["alice"])).content.decode()
    assert "<legend>Family vault</legend>" in page
    assert "<legend>Office vault</legend>" in page
    assert f'value="{world["recipes"].pk}" checked' in page
    assert f'value="{world["garden"].pk}">' in page  # not checked


def test_saving_opens_and_closes_boxes_and_records_who_granted(client, world, password):
    as_user(client, world["owner"], password)
    response = client.post(
        person_url(world["alice"]),
        {"entry": [world["garden"].pk, world["secrets"].pk], "save": ""},
        follow=True,
    )
    assert ticks(world["alice"]) == ["Family › Garden", "Office › Secrets"]
    assert (
        BoxAccess.objects.get(user=world["alice"], entry=world["garden"]).granted_by
        == (world["owner"])
    )
    assert "Saved for alice: 2 opened, 1 closed." in response.content.decode()


def test_saving_redirects_so_a_refresh_cannot_submit_twice(client, world, password):
    as_user(client, world["owner"], password)
    response = client.post(person_url(world["alice"]), {"entry": [world["garden"].pk]})
    assert response.status_code == 302
    assert response.url == person_url(world["alice"])


def test_tick_all_opens_every_box_in_that_vault(client, world, password):
    as_user(client, world["owner"], password)
    client.post(person_url(world["bob"]), {"tick_all": world["family"].pk})
    assert ticks(world["bob"]) == ["Family › Garden", "Family › Recipes"]


def test_junk_box_numbers_are_ignored(client, world, password):
    as_user(client, world["owner"], password)
    response = client.post(person_url(world["bob"]), {"entry": ["abc", "99999", "-1"]})
    assert response.status_code == 302
    assert ticks(world["bob"]) == []


def test_revoking_takes_effect_on_the_persons_next_click(world, password):
    alice = as_user(Client(), world["alice"], password)
    assert alice.get(reverse("vaults:box", args=["family", "recipes"])).status_code == 200
    owner = as_user(Client(), world["owner"], password)
    owner.post(person_url(world["alice"]), {"save": ""})  # nothing ticked = close everything
    assert alice.get(reverse("vaults:box", args=["family", "recipes"])).status_code == 404
    assert b'data-test="no-vaults"' in alice.get(reverse("dashboard")).content


def test_ticking_makes_the_door_appear_for_the_person(world, password):
    bob = as_user(Client(), world["bob"], password)
    assert b'data-test="vault-card"' not in bob.get(reverse("dashboard")).content
    owner = as_user(Client(), world["owner"], password)
    owner.post(person_url(world["bob"]), {"entry": [world["secrets"].pk]})
    page = bob.get(reverse("dashboard")).content.decode()
    assert page.count('data-test="vault-card"') == 1 and "Office" in page


def test_saving_needs_the_csrf_token(world, password):
    owner = Client(enforce_csrf_checks=True)
    as_user(owner, world["owner"], password)
    response = owner.post(person_url(world["bob"]), {"entry": [world["garden"].pk]})
    assert response.status_code == 403
    assert ticks(world["bob"]) == []


def test_only_get_and_post_are_allowed(client, world, password):
    as_user(client, world["owner"], password)
    assert client.put(person_url(world["bob"])).status_code == 405
    assert client.post(reverse("manage:people")).status_code == 405
