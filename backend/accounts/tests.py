from datetime import timedelta

from django.conf import settings
from django.core.cache import cache
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from .models import Invite, Organization, User

PASSWORD = "a-Long-pass-918"
HEADER = {"HTTP_X_REQUESTED_WITH": "XMLHttpRequest"}


class AccountTests(TestCase):
    def setUp(self):
        cache.clear()
        self.api = APIClient()

    def register(self, email="a@one.test", **extra):
        data = {"email": email, "password": PASSWORD, **(extra or {"org_name": "One"})}
        return self.api.post("/api/auth/register/", data, format="json")

    def login(self, email="a@one.test", password=PASSWORD):
        return self.api.post(
            "/api/auth/login/", {"email": email, "password": password}, format="json"
        )

    def as_user(self, email):
        client = APIClient()
        client.force_authenticate(User.objects.get(email=email))
        return client

    def invite(self, **data):
        return self.as_user("a@one.test").post("/api/auth/invites/", data, format="json")

    # Joining

    def test_organization_id_no_longer_lets_you_join(self):
        self.register()
        org = Organization.objects.get()
        reply = self.register("b@one.test", org_id=str(org.id))
        self.assertEqual(reply.status_code, 400)
        self.assertEqual(User.objects.count(), 1)

    def test_invite_works_once_with_its_role(self):
        self.register()
        code = self.invite(role="viewer").data["code"]
        self.assertNotIn(code, str(Invite.objects.values().get()))
        self.assertEqual(self.register("b@one.test", invite_code=code).status_code, 201)
        self.assertEqual(User.objects.get(email="b@one.test").role, "viewer")
        self.assertEqual(self.register("c@one.test", invite_code=code).status_code, 400)

    def test_failed_registration_does_not_use_up_the_invite(self):
        self.register()
        code = self.invite().data["code"]
        self.assertEqual(self.register("a@one.test", invite_code=code).status_code, 400)
        self.assertEqual(self.register("b@one.test", invite_code=code).status_code, 201)

    def test_expired_or_removed_invite_is_refused(self):
        self.register()
        code = self.invite().data["code"]
        Invite.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
        self.assertEqual(self.register("b@one.test", invite_code=code).status_code, 400)
        made = self.invite().data
        self.as_user("a@one.test").delete(f"/api/auth/invites/{made['id']}/")
        self.assertEqual(
            self.register("b@one.test", invite_code=made["code"]).status_code, 400
        )

    def test_only_admins_manage_invites_but_anyone_can_make_a_personal_key(self):
        self.register()
        self.register("b@one.test", invite_code=self.invite().data["code"])
        api = self.as_user("b@one.test")
        self.assertEqual(api.get("/api/auth/invites/").status_code, 403)
        self.assertEqual(
            api.post("/api/auth/invites/", {"label": "x"}).status_code, 403
        )
        made = api.post("/api/auth/api-keys/", {"label": "VS Code"}, format="json")
        self.assertEqual(made.status_code, 201)
        self.assertIn("raw_key", made.data)
        self.assertEqual(len(api.get("/api/auth/api-keys/").data), 1)

    def test_a_personal_key_keeps_the_persons_role(self):
        self.register()
        code = self.invite(role="viewer").data["code"]
        self.register("b@one.test", invite_code=code)
        made = self.as_user("b@one.test").post(
            "/api/auth/api-keys/", {"label": "VS Code"}, format="json"
        )
        client = APIClient()
        client.credentials(HTTP_X_API_KEY=made.data["raw_key"])
        me = client.get("/api/auth/me/")
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.data["role"], "viewer")
        self.assertEqual(me.data["email"], "b@one.test")

    def test_a_person_cannot_revoke_someone_elses_key(self):
        self.register()
        self.register("b@one.test", invite_code=self.invite().data["code"])
        admin_key = self.as_user("a@one.test").post(
            "/api/auth/api-keys/", {"label": "admin"}, format="json"
        )
        reply = self.as_user("b@one.test").delete(
            f"/api/auth/api-keys/{admin_key.data['id']}/"
        )
        self.assertEqual(reply.status_code, 404)

    def test_other_organization_cannot_remove_invite(self):
        self.register()
        made = self.invite().data
        self.register("z@two.test", org_name="Two")
        reply = self.as_user("z@two.test").delete(f"/api/auth/invites/{made['id']}/")
        self.assertEqual(reply.status_code, 404)

    def test_long_organization_name_works(self):
        self.assertEqual(self.register(org_name="n" * 255).status_code, 201)
        self.assertEqual(self.register("b@x.test", org_name="n" * 255).status_code, 201)

    def test_weak_password_is_refused(self):
        reply = self.api.post(
            "/api/auth/register/",
            {"email": "a@one.test", "password": "password", "org_name": "One"},
            format="json",
        )
        self.assertEqual(reply.status_code, 400)

    # Login and session

    def test_capital_letters_in_email(self):
        self.register("Mixed@One.test")
        self.assertEqual(self.login("mIXED@one.TEST").status_code, 200)
        self.assertEqual(self.register("MIXED@one.test").status_code, 400)
        User.objects.filter(email="mixed@one.test").update(email="Mixed@one.test")
        self.assertEqual(self.login("mixed@one.test").status_code, 200)

    def test_wrong_login_gives_one_message(self):
        self.register()
        unknown = self.login("nobody@one.test")
        wrong = self.login(password="nope")
        User.objects.update(is_active=False)
        inactive = self.login()
        self.assertEqual(
            [unknown.data, wrong.data], [inactive.data, inactive.data]
        )
        self.assertEqual({r.status_code for r in (unknown, wrong, inactive)}, {401})

    def test_refresh_token_is_only_in_a_safe_cookie(self):
        self.register()
        reply = self.login()
        self.assertNotIn("refresh", reply.data)
        cookie = reply.cookies[settings.REFRESH_COOKIE_NAME]
        self.assertTrue(cookie["httponly"])
        self.assertEqual((cookie["samesite"], cookie["path"]), ("Strict", "/api/auth/"))

    def test_refresh_rotates_and_old_one_stops(self):
        self.register()
        old = self.login().cookies[settings.REFRESH_COOKIE_NAME].value
        reply = self.api.post("/api/auth/token/refresh/", **HEADER)
        self.assertEqual(reply.status_code, 200)
        self.assertIn("access", reply.data)
        self.api.cookies[settings.REFRESH_COOKIE_NAME] = old
        self.assertEqual(
            self.api.post("/api/auth/token/refresh/", **HEADER).status_code, 401
        )

    def test_refresh_needs_the_header(self):
        self.register()
        self.assertEqual(self.api.post("/api/auth/token/refresh/").status_code, 403)
        self.assertEqual(self.api.post("/api/auth/logout/").status_code, 403)

    def test_logout_cancels_the_session(self):
        self.register()
        token = self.login().cookies[settings.REFRESH_COOKIE_NAME].value
        self.assertEqual(self.api.post("/api/auth/logout/", **HEADER).status_code, 204)
        self.api.cookies[settings.REFRESH_COOKIE_NAME] = token
        self.assertEqual(
            self.api.post("/api/auth/token/refresh/", **HEADER).status_code, 401
        )

    def test_logout_ends_the_access_token_at_once(self):
        # 4.8 (S15): before, the access token worked for 15 more minutes.
        self.register()
        access = self.login().data["access"]
        bearer = {"HTTP_AUTHORIZATION": f"Bearer {access}", **HEADER}
        client = APIClient()
        self.assertEqual(client.get("/api/auth/me/", **bearer).status_code, 200)
        self.assertEqual(client.post("/api/auth/logout/", **bearer).status_code, 204)
        self.assertEqual(client.get("/api/auth/me/", **bearer).status_code, 401)

    def test_deleted_or_inactive_user_cannot_refresh(self):
        self.register()
        User.objects.update(is_active=False)
        self.assertEqual(
            self.api.post("/api/auth/token/refresh/", **HEADER).status_code, 401
        )

    def test_login_is_limited_per_email(self):
        codes = [self.login("x@one.test", "bad").status_code for _ in range(11)]
        self.assertEqual(codes[:10], [401] * 10)
        self.assertEqual(codes[10], 429)


class TeamTests(TestCase):
    def setUp(self):
        from accounts.models import Organization

        self.org = Organization.objects.create(name="T", slug="teams-t")
        self.admin = User.objects.create_user(email="ad@t.test", password=PASSWORD, org=self.org, role="admin")
        self.viewer = User.objects.create_user(email="vi@t.test", password=PASSWORD, org=self.org, role="viewer")

    def client_for(self, user):
        client = APIClient()
        client.force_authenticate(user)
        return client

    def test_duplicate_team_is_a_clear_400(self):
        # 4.2: before, the second one was a 500.
        body = {"name": "Web", "repo_full_name": "acme/web"}
        self.assertEqual(self.client_for(self.admin).post("/api/auth/teams/", body).status_code, 201)
        reply = self.client_for(self.admin).post("/api/auth/teams/", body)
        self.assertEqual(reply.status_code, 400)
        self.assertIn("already exists", reply.data["detail"])

    def test_members_pick_their_own_team_only(self):
        # B18: any member picks their own team; only admins create or move others.
        team = self.client_for(self.admin).post(
            "/api/auth/teams/", {"name": "Web", "repo_full_name": "acme/web"}
        ).data
        viewer = self.client_for(self.viewer)
        self.assertEqual(len(viewer.get("/api/auth/teams/").data), 1)
        self.assertEqual(viewer.post("/api/auth/teams/", {"name": "X", "repo_full_name": "a/x"}).status_code, 403)
        mine = viewer.post(f"/api/auth/users/{self.viewer.id}/team/", {"team_id": team["id"]})
        self.assertEqual(mine.status_code, 200)
        other = viewer.post(f"/api/auth/users/{self.admin.id}/team/", {"team_id": team["id"]})
        self.assertEqual(other.status_code, 403)
        moved = self.client_for(self.admin).post(f"/api/auth/users/{self.viewer.id}/team/", {"team_id": ""})
        self.assertEqual(moved.status_code, 200)
        bad = viewer.post(f"/api/auth/users/{self.viewer.id}/team/", {"team_id": "abc"})
        self.assertEqual(bad.status_code, 400)


class MemberTests(TestCase):
    """4.1: members, roles, removal, password change and reset links."""

    def setUp(self):
        cache.clear()
        self.org = Organization.objects.create(name="One", slug="one")
        self.admin = User.objects.create_user("a@one.test", PASSWORD, org=self.org, role="admin")
        self.eng = User.objects.create_user("e@one.test", PASSWORD, org=self.org, role="engineer")
        other = Organization.objects.create(name="Two", slug="two")
        self.stranger = User.objects.create_user("x@two.test", PASSWORD, org=other, role="admin")

    def client_for(self, user):
        client = APIClient()
        client.force_authenticate(user)
        return client

    def bearer(self, email):
        access = APIClient().post(
            "/api/auth/login/", {"email": email, "password": PASSWORD}, format="json"
        ).data["access"]
        return {"HTTP_AUTHORIZATION": f"Bearer {access}", **HEADER}

    def test_admin_lists_only_their_company(self):
        emails = {m["email"] for m in self.client_for(self.admin).get("/api/auth/users/").data}
        self.assertEqual(emails, {"a@one.test", "e@one.test"})
        self.assertEqual(self.client_for(self.eng).get("/api/auth/users/").status_code, 403)

    def test_last_admin_is_protected(self):
        admin = self.client_for(self.admin)
        url = f"/api/auth/users/{self.admin.pk}/"
        self.assertEqual(admin.patch(url, {"role": "viewer"}, format="json").status_code, 400)
        self.assertEqual(admin.delete(url).status_code, 400)
        self.assertEqual(admin.patch(f"/api/auth/users/{self.eng.pk}/", {"role": "admin"}, format="json").status_code, 200)
        self.assertEqual(admin.patch(url, {"role": "viewer"}, format="json").status_code, 200)

    def test_other_company_cannot_be_changed(self):
        admin = self.client_for(self.admin)
        self.assertEqual(admin.delete(f"/api/auth/users/{self.stranger.pk}/").status_code, 404)
        self.assertEqual(admin.post(f"/api/auth/users/{self.stranger.pk}/reset-link/").status_code, 404)

    def test_removal_ends_sessions_and_keys_at_once(self):
        from .models import APIKey

        bearer = self.bearer("e@one.test")
        APIKey.objects.create(label="k", key_hash="h1", user=self.eng, org=self.org)
        client = APIClient()
        self.assertEqual(client.get("/api/auth/me/", **bearer).status_code, 200)
        self.assertEqual(self.client_for(self.admin).delete(f"/api/auth/users/{self.eng.pk}/").status_code, 204)
        self.assertEqual(client.get("/api/auth/me/", **bearer).status_code, 401)
        self.assertFalse(APIKey.objects.filter(user=self.eng, revoked_at__isnull=True).exists())
        self.assertTrue(User.objects.filter(pk=self.eng.pk).exists())  # History kept.

    def test_change_password_signs_out_other_devices(self):
        old = self.bearer("e@one.test")
        client = APIClient()
        wrong = client.post("/api/auth/password/", {"current_password": "nope", "new_password": "N3w-long-pass-77"}, format="json", **old)
        self.assertEqual(wrong.status_code, 400)
        weak = client.post("/api/auth/password/", {"current_password": PASSWORD, "new_password": "123"}, format="json", **old)
        self.assertEqual(weak.status_code, 400)
        # The old token's issue second must be before the cut-off.
        import time
        time.sleep(1.1)
        ok = client.post("/api/auth/password/", {"current_password": PASSWORD, "new_password": "N3w-long-pass-77"}, format="json", **old)
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(client.get("/api/auth/me/", **old).status_code, 401)
        fresh = {"HTTP_AUTHORIZATION": f"Bearer {ok.data['access']}", **HEADER}
        self.assertEqual(client.get("/api/auth/me/", **fresh).status_code, 200)

    def test_reset_link_works_once(self):
        link = self.client_for(self.admin).post(f"/api/auth/users/{self.eng.pk}/reset-link/").data["link"]
        query = dict(part.split("=", 1) for part in link.split("?", 1)[1].split("&"))
        body = {**query, "new_password": "R3set-long-pass-55"}
        self.assertEqual(APIClient().post("/api/auth/password/reset/", body, format="json").status_code, 204)
        self.assertEqual(APIClient().post("/api/auth/password/reset/", body, format="json").status_code, 400)
        self.eng.refresh_from_db()
        self.assertTrue(self.eng.check_password("R3set-long-pass-55"))
