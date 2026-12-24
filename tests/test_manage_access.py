"""Who sees what (#15), PK's layout: USERS down the side, VAULTS across the top (a vault
tick), and below, the clicked person's BOXES with a Permission tick each. Owner-only.

Made-up test data only.
"""

import pytest
from django.test import Client
from django.urls import reverse

from vaults.models import Box, BoxAccess, Vault, VaultAccess, VaultBox

pytestmark = pytest.mark.django_db

GRID = "/manage/access/"


@pytest.fixture
def world(django_user_model, password):
    """Family = [Recipes, Garden], Office = [Secrets].
    Alice may see Family and open Recipes in it. Bob has no ticks."""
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
    VaultAccess.objects.create(user=alice, vault=family, granted_by=owner)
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


def tick(user, thing):
    """The value of one checkbox: "<person id>:<vault id>" or "<person id>:<box-in-vault id>"."""
    return f"{user.pk}:{thing.pk}"


def vault_ticks(user):
    return sorted(a.vault.name for a in VaultAccess.objects.filter(user=user))


def box_ticks(user):
    return sorted(str(a.entry) for a in BoxAccess.objects.filter(user=user))


def page(client, query=""):
    return client.get(GRID + query).content.decode()


# --- owner only ----------------------------------------------------------------------


def test_the_grid_lives_at_manage_access():
    assert reverse("manage:grid") == GRID


@pytest.mark.parametrize("method", ["get", "post"])
def test_a_person_gets_not_found_and_changes_nothing(client, world, password, method):
    as_user(client, world["alice"], password)
    data = {"vault": [tick(world["alice"], world["office"])], "user": world["alice"].pk}
    assert getattr(client, method)(GRID, data).status_code == 404
    assert vault_ticks(world["alice"]) == ["Family"]
    assert box_ticks(world["alice"]) == ["Family › Recipes"]


def test_the_grid_needs_a_login(client, world):
    response = client.get(GRID)
    assert response.status_code == 302
    assert reverse("login") in response.url


def test_only_owners_see_the_header_link(client, world, password):
    as_user(client, world["alice"], password)
    assert b'data-test="who-sees-what-link"' not in client.get(reverse("dashboard")).content
    as_user(client, world["owner"], password)
    assert b'data-test="who-sees-what-link"' in client.get(reverse("dashboard")).content


# --- the top grid: USERS x VAULTS ----------------------------------------------------


def test_users_down_the_side_and_vaults_across_the_top(client, world, password):
    as_user(client, world["owner"], password)
    html = page(client)
    assert ">USERS</th>" in html and ">VAULTS</th>" in html
    assert html.count('data-test="user-row"') == 2  # alice and bob, never the owner
    assert ">alice</button>" in html and ">bob</button>" in html and ">owner<" not in html
    assert html.count('data-test="vault-column"') == 2
    assert html.count('name="vault"') == 2 * 2


def test_vault_cells_show_current_ticks_and_say_who_and_what(client, world, password):
    as_user(client, world["owner"], password)
    html = page(client)
    alice_family = tick(world["alice"], world["family"])
    bob_family = tick(world["bob"], world["family"])
    assert f'value="{alice_family}" aria-label="alice may see the Family vault" checked' in html
    assert f'value="{bob_family}" aria-label="bob may see the Family vault">' in html


def test_no_box_sections_until_a_name_is_clicked(client, world, password):
    as_user(client, world["owner"], password)
    html = page(client)
    assert 'data-test="pick-a-user"' in html
    assert 'name="box"' not in html


@pytest.mark.parametrize("query", ["?user=abc", "?user=99999", "?user=-1", "?user="])
def test_a_junk_name_in_the_address_opens_nothing(client, world, password, query):
    as_user(client, world["owner"], password)
    assert 'data-test="pick-a-user"' in page(client, query)


def test_an_owner_has_no_box_sections(client, world, password):
    as_user(client, world["owner"], password)
    assert 'data-test="pick-a-user"' in page(client, f"?user={world['owner'].pk}")


def test_a_grid_with_no_people_says_so(client, world, password):
    world["alice"].delete()
    world["bob"].delete()
    as_user(client, world["owner"], password)
    html = page(client)
    assert 'data-test="no-people"' in html and 'data-test="vault-grid"' not in html


def test_names_in_the_grid_are_escaped(client, world, password):
    Vault.objects.filter(slug="family").update(name='<script>alert("x")</script>')
    as_user(client, world["owner"], password)
    html = page(client, f"?user={world['alice'].pk}")
    assert '<script>alert("x")</script>' not in html
    assert "&lt;script&gt;" in html


# --- the BOXES sections --------------------------------------------------------------


def test_a_clicked_name_shows_one_box_section_per_vault_they_can_see(client, world, password):
    as_user(client, world["owner"], password)
    html = page(client, f"?user={world['alice'].pk}")
    assert html.count('data-test="box-section"') == 1  # Family only; Office isn't ticked
    assert ">alice : Family</th>" in html
    assert 'aria-current="true">alice</button>' in html
    recipes, garden = tick(world["alice"], world["recipes"]), tick(world["alice"], world["garden"])
    assert f'value="{recipes}" aria-label="alice may open Recipes in Family" checked' in html
    assert f'value="{garden}" aria-label="alice may open Garden in Family">' in html
    assert "Secrets" not in html


def test_a_person_with_no_vaults_gets_a_hint_instead(client, world, password):
    as_user(client, world["owner"], password)
    assert 'data-test="no-vault-ticks"' in page(client, f"?user={world['bob'].pk}")


# --- saving --------------------------------------------------------------------------


def test_a_vault_tick_shows_the_door_with_nothing_inside(client, world, password):
    as_user(client, world["owner"], password)
    client.post(
        GRID,
        {"vault": [tick(world["alice"], world["family"]), tick(world["bob"], world["office"])]},
    )
    assert vault_ticks(world["bob"]) == ["Office"]
    assert box_ticks(world["bob"]) == []
    bob = as_user(Client(), world["bob"], password)
    assert b'data-test="no-boxes"' in bob.get(reverse("vaults:vault", args=["office"])).content
    assert bob.get(reverse("vaults:box", args=["office", "secrets"])).status_code == 404


def test_saving_boxes_for_the_open_person(client, world, password):
    as_user(client, world["owner"], password)
    response = client.post(
        GRID,
        {
            "user": world["alice"].pk,
            "vault": [tick(world["alice"], world["family"])],
            "box": [tick(world["alice"], world["garden"])],
        },
        follow=True,
    )
    assert box_ticks(world["alice"]) == ["Family › Garden"]
    assert BoxAccess.objects.get(user=world["alice"]).granted_by == world["owner"]
    assert "Saved. Vaults: 0 opened, 0 closed. Boxes: 1 opened, 1 closed." in (
        response.content.decode()
    )


def test_unticking_a_vault_removes_their_box_ticks_in_it(client, world, password):
    as_user(client, world["owner"], password)
    response = client.post(GRID, {"user": world["alice"].pk}, follow=True)
    assert vault_ticks(world["alice"]) == []
    assert box_ticks(world["alice"]) == []
    assert "Vaults: 0 opened, 1 closed. Boxes: 0 opened, 1 closed." in response.content.decode()


def test_a_new_vault_tick_records_who_granted_it(client, world, password):
    as_user(client, world["owner"], password)
    client.post(
        GRID,
        {"vault": [tick(world["alice"], world["family"]), tick(world["bob"], world["family"])]},
    )
    assert VaultAccess.objects.get(user=world["bob"]).granted_by == world["owner"]


def test_box_ticks_are_saved_only_for_the_open_person(client, world, password):
    """A forged box tick for someone else (bob) is ignored while alice's boxes are open."""
    VaultAccess.objects.create(user=world["bob"], vault=world["family"])
    as_user(client, world["owner"], password)
    client.post(
        GRID,
        {
            "user": world["alice"].pk,
            "vault": [tick(world["alice"], world["family"]), tick(world["bob"], world["family"])],
            "box": [tick(world["alice"], world["recipes"]), tick(world["bob"], world["garden"])],
        },
    )
    assert box_ticks(world["bob"]) == []
    assert box_ticks(world["alice"]) == ["Family › Recipes"]  # and it didn't land on alice


def test_saving_leaves_other_peoples_box_ticks_alone(client, world, password):
    VaultAccess.objects.create(user=world["bob"], vault=world["office"])
    BoxAccess.objects.create(user=world["bob"], entry=world["secrets"])
    as_user(client, world["owner"], password)
    client.post(
        GRID,
        {
            "user": world["alice"].pk,
            "vault": [tick(world["alice"], world["family"]), tick(world["bob"], world["office"])],
        },
    )
    assert box_ticks(world["bob"]) == ["Office › Secrets"]


def test_a_box_tick_outside_the_persons_vaults_is_ignored(client, world, password):
    as_user(client, world["owner"], password)
    client.post(
        GRID,
        {
            "user": world["alice"].pk,
            "vault": [tick(world["alice"], world["family"])],
            "box": [tick(world["alice"], world["recipes"]), tick(world["alice"], world["secrets"])],
        },
    )
    assert box_ticks(world["alice"]) == ["Family › Recipes"]


def test_boxes_in_a_vault_ticked_in_the_same_save_are_not_opened(client, world, password):
    """Box sections appear only after the vault tick is saved, so nothing opens by surprise."""
    as_user(client, world["owner"], password)
    client.post(
        GRID,
        {
            "user": world["bob"].pk,
            "vault": [tick(world["alice"], world["family"]), tick(world["bob"], world["office"])],
            "box": [tick(world["bob"], world["secrets"])],
        },
    )
    assert vault_ticks(world["bob"]) == ["Office"]
    assert box_ticks(world["bob"]) == []


def test_clicking_a_name_saves_and_opens_that_persons_boxes(client, world, password):
    as_user(client, world["owner"], password)
    response = client.post(
        GRID,
        {
            "user": world["alice"].pk,
            "open": world["bob"].pk,
            "vault": [tick(world["alice"], world["family"]), tick(world["bob"], world["office"])],
        },
    )
    assert response.status_code == 302
    assert response.url == f"{GRID}?user={world['bob'].pk}"
    assert vault_ticks(world["bob"]) == ["Office"]


def test_save_keeps_the_open_person_open(client, world, password):
    as_user(client, world["owner"], password)
    response = client.post(
        GRID, {"user": world["alice"].pk, "vault": [tick(world["alice"], world["family"])]}
    )
    assert response.status_code == 302
    assert response.url == f"{GRID}?user={world['alice'].pk}"


@pytest.mark.parametrize(
    "field,junk",
    [("vault", v) for v in ["abc", "1", ":", "x:y", "-1:2", "99999:1", "1:99999", "", "1:2:3"]]
    + [("box", "1:99999"), ("user", "abc"), ("open", "99999")],
)
def test_junk_is_ignored(client, world, password, field, junk):
    as_user(client, world["owner"], password)
    data = {"user": world["alice"].pk, "vault": [tick(world["alice"], world["family"])]}
    data["box"] = [tick(world["alice"], world["recipes"])]
    data[field] = [junk] + ([] if field in ("user", "open") else data.get(field, []))
    response = client.post(GRID, data)
    assert response.status_code == 302
    assert VaultAccess.objects.count() == 1
    assert BoxAccess.objects.count() == 1


def test_a_forged_tick_cannot_give_an_owner_anything(client, world, password):
    as_user(client, world["owner"], password)
    client.post(
        GRID,
        {
            "user": world["owner"].pk,
            "vault": [tick(world["owner"], world["office"])],
            "box": [tick(world["owner"], world["secrets"])],
        },
    )
    assert vault_ticks(world["owner"]) == [] and box_ticks(world["owner"]) == []


def test_revoking_takes_effect_on_the_persons_next_click(world, password):
    alice = as_user(Client(), world["alice"], password)
    assert alice.get(reverse("vaults:box", args=["family", "recipes"])).status_code == 200
    owner = as_user(Client(), world["owner"], password)
    owner.post(GRID, {})  # nothing ticked = close everything
    assert alice.get(reverse("vaults:box", args=["family", "recipes"])).status_code == 404
    assert b'data-test="no-vaults"' in alice.get(reverse("dashboard")).content


def test_saving_needs_the_csrf_token(world, password):
    owner = as_user(Client(enforce_csrf_checks=True), world["owner"], password)
    response = owner.post(GRID, {"vault": [tick(world["bob"], world["office"])]})
    assert response.status_code == 403
    assert vault_ticks(world["bob"]) == []


def test_only_get_and_post_are_allowed(client, world, password):
    as_user(client, world["owner"], password)
    assert client.put(GRID).status_code == 405
