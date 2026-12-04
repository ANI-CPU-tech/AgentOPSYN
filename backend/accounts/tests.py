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
