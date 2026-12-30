"""Vaults and boxes (#13, ADR 0006): who sees what, and hidden things look like missing things.

Made-up test data only. The real vault list is private (vault-dev-planning/seed/vaults.json).
"""

import json

import pytest
from django.core.management import CommandError, call_command
from django.http import Http404
from django.urls import reverse

from vaults import access
from vaults.models import Box, BoxAccess, Vault, VaultAccess, VaultBox

pytestmark = pytest.mark.django_db


@pytest.fixture
def world(django_user_model, password):
    """Family = [Recipes, Garden], Office = [Secrets (sensitive), Recipes].
    Alice may see the Family vault and open Recipes in it. Bob has no ticks.
    Owner is a superuser."""
    recipes = Box.objects.create(name="Recipes", slug="recipes", kind="cooking")
    garden = Box.objects.create(name="Garden", slug="garden", kind="collection")
    secrets = Box.objects.create(name="Secrets", slug="secrets", kind="tickets", sensitive=True)
    family = Vault.objects.create(name="Family", slug="family")
    office = Vault.objects.create(name="Office", slug="office")
    fam_recipes = VaultBox.objects.create(vault=family, box=recipes, position=0)
    VaultBox.objects.create(vault=family, box=garden, position=1)
    VaultBox.objects.create(vault=office, box=secrets, position=0)
    VaultBox.objects.create(vault=office, box=recipes, position=1)
    alice = django_user_model.objects.create_user(username="alice", password=password)
    bob = django_user_model.objects.create_user(username="bob", password=password)
    owner = django_user_model.objects.create_superuser(username="owner", password=password)
    VaultAccess.objects.create(user=alice, vault=family, granted_by=owner)
    BoxAccess.objects.create(user=alice, entry=fam_recipes, granted_by=owner)
    return {
        "alice": alice,
        "bob": bob,
        "owner": owner,
        "family": family,
        "office": office,
        "recipes": recipes,
        "garden": garden,
    }


def names(queryset):
    return sorted(str(x) for x in queryset)


# --- the scoped helper -----------------------------------------------------------------


def test_owner_sees_every_vault_and_box(world):
    assert names(access.visible_vaults(world["owner"])) == ["Family", "Office"]
    entries = access.visible_entries(world["owner"], world["office"])
    assert [e.box.name for e in entries] == ["Secrets", "Recipes"]


def test_a_person_sees_only_ticked_vaults_and_only_ticked_boxes(world):
    assert names(access.visible_vaults(world["alice"])) == ["Family"]
    assert [e.box.name for e in access.visible_entries(world["alice"], world["family"])] == [
        "Recipes"
    ]


def test_a_vault_tick_alone_shows_the_door_with_nothing_inside(world, client, password):
    VaultAccess.objects.create(user=world["bob"], vault=world["office"])
    assert names(access.visible_vaults(world["bob"])) == ["Office"]
    assert list(access.visible_entries(world["bob"], world["office"])) == []
    login(client, world["bob"], password)
    page = client.get(reverse("vaults:vault", args=["office"])).content.decode()
    assert 'data-test="no-boxes"' in page
    assert client.get(reverse("vaults:box", args=["office", "secrets"])).status_code == 404


def test_a_box_tick_without_its_vault_tick_opens_nothing(world):
    """Two ticks are needed: a box tick on its own (e.g. made in the admin) shows nothing."""
    in_office = VaultBox.objects.get(vault=world["office"], box__slug="secrets")
    BoxAccess.objects.create(user=world["bob"], entry=in_office)
    assert list(access.visible_vaults(world["bob"])) == []
    assert list(access.visible_entries(world["bob"], world["office"])) == []
    with pytest.raises(Http404):
        access.get_entry_or_404(world["bob"], "office", "secrets")


def test_no_ticks_means_no_vaults(world):
    assert list(access.visible_vaults(world["bob"])) == []


def test_anonymous_sees_nothing(world):
    from django.contrib.auth.models import AnonymousUser

    assert list(access.visible_vaults(AnonymousUser())) == []
    assert list(access.visible_entries(AnonymousUser(), world["family"])) == []


def test_a_box_added_later_stays_hidden_until_ticked(world):
    new_box = Box.objects.create(name="New box", slug="new-box", kind="collection")
    VaultBox.objects.create(vault=world["family"], box=new_box, position=2)
    visible = [e.box.name for e in access.visible_entries(world["alice"], world["family"])]
    assert visible == ["Recipes"]


def test_one_box_sits_in_many_vaults_and_is_edited_once(world):
    world["recipes"].name = "Family recipes"
    world["recipes"].save()
    in_family = VaultBox.objects.get(vault=world["family"], box=world["recipes"])
    in_office = VaultBox.objects.get(vault=world["office"], box=world["recipes"])
    assert in_family.box.name == in_office.box.name == "Family recipes"


def test_a_tick_opens_a_box_in_one_vault_only(world):
    """Alice may open Recipes in Family, but not the same box inside Office."""
    access.get_entry_or_404(world["alice"], "family", "recipes")
    with pytest.raises(Http404):
        access.get_entry_or_404(world["alice"], "office", "recipes")


def test_hidden_and_missing_raise_the_same_404(world):
    with pytest.raises(Http404) as hidden:
        access.get_vault_or_404(world["alice"], "office")
    with pytest.raises(Http404) as missing:
        access.get_vault_or_404(world["alice"], "no-such-vault")
    assert str(hidden.value) == str(missing.value)


# --- the pages ---------------------------------------------------------------------------


def login(client, user, password):
    assert client.login(username=user.username, password=password)


def test_dashboard_shows_only_my_vault_doors(client, world, password):
    login(client, world["alice"], password)
    page = client.get(reverse("dashboard")).content.decode()
    assert page.count('data-test="vault-card"') == 1
    assert "Family" in page
    assert "Office" not in page


def test_dashboard_says_so_when_nothing_is_shared(client, world, password):
    login(client, world["bob"], password)
    page = client.get(reverse("dashboard")).content.decode()
    assert 'data-test="no-vaults"' in page
    assert 'data-test="vault-card"' not in page


def test_vault_page_lists_only_ticked_boxes(client, world, password):
    login(client, world["alice"], password)
    response = client.get(reverse("vaults:vault", args=["family"]))
    page = response.content.decode()
    assert response.status_code == 200
    assert "Recipes" in page
    assert "Garden" not in page


@pytest.mark.parametrize(
    "url_args",
    [("vaults:vault", ["office"]), ("vaults:box", ["family", "garden"])],
    ids=["hidden-vault", "unticked-box"],
)
def test_hidden_pages_look_exactly_like_missing_pages(client, world, password, url_args):
    login(client, world["alice"], password)
    name, args = url_args
    hidden = client.get(reverse(name, args=args))
    missing = client.get(reverse(name, args=[a + "-nope" for a in args]))
    assert hidden.status_code == missing.status_code == 404
    assert hidden.content == missing.content


def test_box_page_opens_for_a_ticked_box(client, world, password):
    login(client, world["alice"], password)
    response = client.get(reverse("vaults:box", args=["family", "recipes"]))
    assert response.status_code == 200
    assert 'data-test="box-name">Recipes<' in response.content.decode()


def test_sensitive_boxes_are_labelled(client, world, password):
    login(client, world["owner"], password)
    page = client.get(reverse("vaults:box", args=["office", "secrets"])).content.decode()
    assert "a code sent to your email" in page


def test_vault_pages_need_a_login(client, world):
    response = client.get(reverse("vaults:vault", args=["family"]))
    assert response.status_code == 302
    assert reverse("login") in response.url


def test_vault_pages_only_answer_get(client, world, password):
    login(client, world["owner"], password)
    assert client.post(reverse("vaults:vault", args=["family"])).status_code == 405


def test_names_are_escaped_not_run(client, world, password):
    world["family"].name = '<script>alert("x")</script>'
    world["family"].save()
    login(client, world["alice"], password)
    page = client.get(reverse("dashboard")).content.decode()
    assert '<script>alert("x")</script>' not in page
    assert "&lt;script&gt;" in page


# --- load_vaults -------------------------------------------------------------------------

SEED = {
    "boxes": [
        {"name": "Recipes", "kind": "cooking"},
        {"name": "Secrets", "kind": "tickets", "sensitive": True},
    ],
    "vaults": [
        {"name": "Family", "boxes": ["Recipes"]},
        {"name": "Office", "boxes": ["Secrets", "Recipes"]},
    ],
}


def write(tmp_path, data):
    path = tmp_path / "seed.json"
    path.write_text(json.dumps(data))
    return str(path)


def test_load_vaults_creates_the_list_in_order(tmp_path):
    call_command("load_vaults", write(tmp_path, SEED), verbosity=0)
    office = Vault.objects.get(name="Office")
    assert [e.box.name for e in office.entries.all()] == ["Secrets", "Recipes"]
    assert Box.objects.get(name="Secrets").sensitive is True
    assert Vault.objects.get(name="Family").slug == "family"


def test_load_vaults_can_run_again_safely(tmp_path):
    path = write(tmp_path, SEED)
    call_command("load_vaults", path, verbosity=0)
    call_command("load_vaults", path, verbosity=0)
    assert (Box.objects.count(), Vault.objects.count(), VaultBox.objects.count()) == (2, 2, 3)


def test_load_vaults_never_touches_ticks(tmp_path, django_user_model, password):
    path = write(tmp_path, SEED)
    call_command("load_vaults", path, verbosity=0)
    alice = django_user_model.objects.create_user(username="alice", password=password)
    BoxAccess.objects.create(user=alice, entry=VaultBox.objects.get(vault__name="Family"))
    VaultAccess.objects.create(user=alice, vault=Vault.objects.get(name="Family"))
    call_command("load_vaults", path, verbosity=0)
    assert BoxAccess.objects.filter(user=alice).count() == 1
    assert VaultAccess.objects.filter(user=alice).count() == 1


def test_load_vaults_rejects_an_unknown_kind(tmp_path):
    bad = {"boxes": [{"name": "Oops", "kind": "spaceship"}]}
    with pytest.raises(CommandError, match="unknown kind"):
        call_command("load_vaults", write(tmp_path, bad), verbosity=0)


def test_load_vaults_rejects_a_vault_listing_an_unknown_box(tmp_path):
    bad = {"boxes": [], "vaults": [{"name": "Family", "boxes": ["Nope"]}]}
    with pytest.raises(CommandError, match="unknown boxes"):
        call_command("load_vaults", write(tmp_path, bad), verbosity=0)
    assert Vault.objects.count() == 0  # all or nothing


def test_load_vaults_reports_a_box_left_out_but_keeps_it(tmp_path, capsys):
    call_command("load_vaults", write(tmp_path, SEED), verbosity=0)
    smaller = {"boxes": SEED["boxes"], "vaults": [{"name": "Office", "boxes": ["Secrets"]}]}
    call_command("load_vaults", write(tmp_path, smaller))
    assert "Left in place: Office › Recipes" in capsys.readouterr().out
    assert VaultBox.objects.filter(vault__name="Office").count() == 2


def test_load_vaults_explains_an_unreadable_file(tmp_path):
    with pytest.raises(CommandError, match="Can't read"):
        call_command("load_vaults", str(tmp_path / "missing.json"), verbosity=0)


# --- the admin (a back door for the owner; the normal way is #15's page) ----------------


def test_ticking_a_box_in_the_admin_records_who_ticked_it(client, world, password):
    login(client, world["owner"], password)
    garden_in_family = VaultBox.objects.get(vault=world["family"], box=world["garden"])
    response = client.post(
        reverse("admin:vaults_boxaccess_add"),
        {"user": world["alice"].pk, "entry": garden_in_family.pk},
    )
    assert response.status_code == 302, response.content[:500]
    tick = BoxAccess.objects.get(user=world["alice"], entry=garden_in_family)
    assert tick.granted_by == world["owner"]
    assert str(tick) == "alice → Family › Garden"
