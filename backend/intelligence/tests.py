import os
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from tickets.models import Category, Ticket

User = get_user_model()


class IntelligenceApiTests(APITestCase):
    def setUp(self):
        self.agent = User.objects.create_user(email="ai-agent@qa.test", password="Long!SecurePassword51", role=User.Role.AGENT)
        self.category = Category.objects.create(name="AI", slug="ai")
        self.ticket = Ticket.objects.create(title="Unable to print", description="The printer stops after the first page.", category=self.category, customer=self.agent)

    def test_customer_is_forbidden_from_ai_analysis(self):
        customer = User.objects.create_user(email="ai-customer@qa.test", password="Long!SecurePassword51")
        self.client.force_authenticate(customer)
        response = self.client.post("/api/intelligence/analyze/", {"ticket": self.ticket.id}, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_unconfigured_provider_returns_structured_service_unavailable(self):
        os.environ.pop("AI_API_KEY", None)
        os.environ.pop("AI_API_BASE_URL", None)
        self.client.force_authenticate(self.agent)
        response = self.client.post("/api/intelligence/analyze/", {"ticket": self.ticket.id}, format="json")
        self.assertEqual(response.status_code, status.HTTP_503_SERVICE_UNAVAILABLE)
        self.assertIn("detail", response.data)
        self.assertIsNone(response.data["fallback"])

    def test_missing_ticket_returns_field_or_not_found_validation(self):
        self.client.force_authenticate(self.agent)
        missing = self.client.post("/api/intelligence/analyze/", {}, format="json")
        self.assertEqual(missing.status_code, status.HTTP_400_BAD_REQUEST)
        invalid = self.client.post("/api/intelligence/analyze/", {"ticket": 999999}, format="json")
        self.assertEqual(invalid.status_code, status.HTTP_404_NOT_FOUND)
