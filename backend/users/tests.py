from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .forms import AdminUserCreationForm


User = get_user_model()


class AdminUserCreationFormTests(APITestCase):
    def test_admin_can_create_an_agent_with_a_hashed_password(self):
        form = AdminUserCreationForm(
            data={
                "email": "agent@example.com",
                "first_name": "Ari",
                "last_name": "Agent",
                "role": User.Role.AGENT,
                "password1": "Long!SecurePassword51",
                "password2": "Long!SecurePassword51",
            }
        )

        self.assertTrue(form.is_valid(), form.errors)
        user = form.save()
        self.assertEqual(user.role, User.Role.AGENT)
        self.assertTrue(user.check_password("Long!SecurePassword51"))


class AuthenticationApiTests(APITestCase):
    register_url = "/api/auth/register/"
    token_url = "/api/auth/token/"
    refresh_url = "/api/auth/token/refresh/"
    me_url = "/api/auth/me/"

    def registration_payload(self, **overrides):
        payload = {
            "email": "customer@example.com",
            "first_name": "Casey",
            "last_name": "Customer",
            "password": "Long!SecurePassword51",
            "password_confirm": "Long!SecurePassword51",
        }
        payload.update(overrides)
        return payload

    def test_registration_creates_customer_with_hashed_password_and_profile(self):
        response = self.client.post(
            self.register_url,
            self.registration_payload(),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email="customer@example.com")
        self.assertEqual(user.role, User.Role.CUSTOMER)
        self.assertTrue(user.check_password("Long!SecurePassword51"))
        self.assertNotEqual(user.password, "Long!SecurePassword51")
        self.assertTrue(hasattr(user, "customer_profile"))

    def test_registration_cannot_escalate_role(self):
        response = self.client.post(
            self.register_url,
            self.registration_payload(role=User.Role.ADMIN),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email="customer@example.com")
        self.assertEqual(user.role, User.Role.CUSTOMER)
        self.assertFalse(user.is_staff)

    def test_registration_rejects_mismatched_passwords(self):
        response = self.client.post(
            self.register_url,
            self.registration_payload(password_confirm="Different!SecurePassword1"),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password_confirm", response.data)

    def test_registration_rejects_invalid_email(self):
        response = self.client.post(
            self.register_url,
            self.registration_payload(email="not-an-email"),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", response.data)

    def test_registration_requires_names(self):
        payload = self.registration_payload()
        payload.pop("first_name")
        payload.pop("last_name")
        response = self.client.post(
            self.register_url,
            payload,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("first_name", response.data)
        self.assertIn("last_name", response.data)

    def test_registration_rejects_weak_password(self):
        response = self.client.post(
            self.register_url,
            self.registration_payload(
                password="password",
                password_confirm="password",
            ),
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)

    def test_registration_rejects_duplicate_email_case_insensitively(self):
        first = self.client.post(
            self.register_url,
            self.registration_payload(),
            format="json",
        )
        duplicate = self.client.post(
            self.register_url,
            self.registration_payload(email="CUSTOMER@example.com"),
            format="json",
        )

        self.assertEqual(first.status_code, status.HTTP_201_CREATED)
        self.assertEqual(duplicate.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", duplicate.data)
        self.assertEqual(User.objects.filter(email__iexact="customer@example.com").count(), 1)

    def test_login_returns_access_token_and_httponly_refresh_cookie(self):
        User.objects.create_user(
            email="customer@example.com",
            password="Long!SecurePassword51",
        )

        response = self.client.post(
            self.token_url,
            {"email": "customer@example.com", "password": "Long!SecurePassword51"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertNotIn("refresh", response.data)
        cookie = response.cookies[settings.JWT_REFRESH_COOKIE_NAME]
        self.assertTrue(cookie["httponly"])

    def test_login_rejects_invalid_credentials(self):
        response = self.client.post(
            self.token_url,
            {"email": "missing@example.com", "password": "WrongPassword"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn("detail", response.data)

    def test_refresh_rotates_cookie_and_returns_new_access_token(self):
        user = User.objects.create_user(
            email="customer@example.com",
            password="Long!SecurePassword51",
        )
        self.client.force_authenticate(user=user)
        login = self.client.post(
            self.token_url,
            {"email": "customer@example.com", "password": "Long!SecurePassword51"},
            format="json",
        )
        self.client.force_authenticate(user=None)
        old_refresh = login.cookies[settings.JWT_REFRESH_COOKIE_NAME].value
        self.client.cookies[settings.JWT_REFRESH_COOKIE_NAME] = old_refresh

        response = self.client.post(self.refresh_url, {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn(settings.JWT_REFRESH_COOKIE_NAME, response.cookies)
        self.assertNotEqual(
            old_refresh,
            response.cookies[settings.JWT_REFRESH_COOKIE_NAME].value,
        )

    def test_refresh_rejects_missing_or_malformed_cookie(self):
        missing = self.client.post(self.refresh_url, {}, format="json")
        self.client.cookies[settings.JWT_REFRESH_COOKIE_NAME] = "not-a-token"
        malformed = self.client.post(self.refresh_url, {}, format="json")

        self.assertEqual(missing.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(malformed.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn("detail", malformed.data)

    def test_session_restore_returns_anonymous_without_cookie(self):
        response = self.client.post("/api/auth/session/", {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"authenticated": False})

    def test_session_restore_rotates_a_valid_refresh_cookie(self):
        User.objects.create_user(
            email="customer@example.com",
            password="Long!SecurePassword51",
        )
        login = self.client.post(
            self.token_url,
            {"email": "customer@example.com", "password": "Long!SecurePassword51"},
            format="json",
        )
        self.client.cookies[settings.JWT_REFRESH_COOKIE_NAME] = login.cookies[
            settings.JWT_REFRESH_COOKIE_NAME
        ].value

        response = self.client.post("/api/auth/session/", {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["authenticated"])
        self.assertIn("access", response.data)
        self.assertIn(settings.JWT_REFRESH_COOKIE_NAME, response.cookies)

    def test_session_restore_clears_an_invalid_refresh_cookie(self):
        self.client.cookies[settings.JWT_REFRESH_COOKIE_NAME] = "not-a-token"

        response = self.client.post("/api/auth/session/", {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"authenticated": False})
        self.assertEqual(
            response.cookies[settings.JWT_REFRESH_COOKIE_NAME]["max-age"],
            0,
        )

    def test_session_restore_clears_refresh_cookie_for_deleted_user(self):
        user = User.objects.create_user(
            email="deleted-customer@example.com",
            password="Long!SecurePassword51",
        )
        login = self.client.post(
            self.token_url,
            {"email": user.email, "password": "Long!SecurePassword51"},
            format="json",
        )
        refresh_token = login.cookies[settings.JWT_REFRESH_COOKIE_NAME].value
        user.delete()
        self.client.cookies[settings.JWT_REFRESH_COOKIE_NAME] = refresh_token

        response = self.client.post("/api/auth/session/", {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"authenticated": False})
        self.assertEqual(response.cookies[settings.JWT_REFRESH_COOKIE_NAME]["max-age"], 0)

    def test_refresh_rejects_refresh_cookie_for_deleted_user(self):
        user = User.objects.create_user(
            email="deleted-refresh@example.com",
            password="Long!SecurePassword51",
        )
        login = self.client.post(
            self.token_url,
            {"email": user.email, "password": "Long!SecurePassword51"},
            format="json",
        )
        refresh_token = login.cookies[settings.JWT_REFRESH_COOKIE_NAME].value
        user.delete()
        self.client.cookies[settings.JWT_REFRESH_COOKIE_NAME] = refresh_token

        response = self.client.post(self.refresh_url, {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn("detail", response.data)
        self.assertEqual(response.cookies[settings.JWT_REFRESH_COOKIE_NAME]["max-age"], 0)

    def test_current_user_requires_authentication_and_returns_user_role(self):
        denied = self.client.get(self.me_url)
        self.assertEqual(denied.status_code, status.HTTP_401_UNAUTHORIZED)

        user = User.objects.create_user(
            email="agent@example.com",
            password="Long!SecurePassword51",
            role=User.Role.AGENT,
        )
        self.client.force_authenticate(user=user)
        response = self.client.get(self.me_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["role"], User.Role.AGENT)
        self.assertEqual(response.data["email"], "agent@example.com")

    def test_logout_revokes_refresh_cookie(self):
        User.objects.create_user(
            email="customer@example.com",
            password="Long!SecurePassword51",
        )
        self.client.post(
            self.token_url,
            {"email": "customer@example.com", "password": "Long!SecurePassword51"},
            format="json",
        )

        response = self.client.post("/api/auth/logout/", {}, format="json")
        refresh_response = self.client.post(self.refresh_url, {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(refresh_response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_logout_clears_an_invalid_refresh_cookie(self):
        self.client.cookies[settings.JWT_REFRESH_COOKIE_NAME] = "not-a-token"

        response = self.client.post("/api/auth/logout/", {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(
            response.cookies[settings.JWT_REFRESH_COOKIE_NAME]["max-age"],
            0,
        )

    def test_health_endpoint_is_public(self):
        response = self.client.get("/api/health/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"status": "ok"})
        self.assertTrue(response["Content-Type"].startswith("application/json"))

    def test_cors_allows_configured_frontend_origin(self):
        response = self.client.get(
            "/api/health/",
            HTTP_ORIGIN="http://localhost:5173",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response["Access-Control-Allow-Origin"],
            "http://localhost:5173",
        )
