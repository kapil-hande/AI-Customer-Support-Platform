from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Category, Ticket

User = get_user_model()


class TicketApiTests(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Technical", slug="technical")
        self.customer = User.objects.create_user(email="customer@qa.test", password="Long!SecurePassword51")
        self.agent = User.objects.create_user(email="agent@qa.test", password="Long!SecurePassword51", role=User.Role.AGENT)
        self.admin = User.objects.create_user(email="admin@qa.test", password="Long!SecurePassword51", role=User.Role.ADMIN)

    def payload(self, **overrides):
        data = {
            "title": "Cannot log in",
            "description": "The login page shows an unexpected error.",
            "category": self.category.id,
            "priority": "high",
        }
        data.update(overrides)
        return data

    def test_customer_creates_and_views_own_ticket(self):
        self.client.force_authenticate(self.customer)
        created = self.client.post("/api/tickets/", self.payload(), format="json")
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)
        ticket = Ticket.objects.get(pk=created.data["id"])
        self.assertEqual(ticket.customer, self.customer)
        listed = self.client.get("/api/tickets/")
        self.assertEqual(listed.status_code, status.HTTP_200_OK)
        self.assertEqual(listed.data["count"], 1)

    def test_customer_cannot_view_another_customer_ticket(self):
        other = User.objects.create_user(email="other@qa.test", password="Long!SecurePassword51")
        ticket = Ticket.objects.create(title="Private", description="Private ticket details", category=self.category, customer=other)
        self.client.force_authenticate(self.customer)
        response = self.client.get(f"/api/tickets/{ticket.id}/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_search_and_filter(self):
        Ticket.objects.create(title="Network outage", description="No internet connection", category=self.category, customer=self.customer, priority="urgent", status="open")
        Ticket.objects.create(title="Password reset", description="Cannot reset password", category=self.category, customer=self.customer, priority="low", status="closed")
        self.client.force_authenticate(self.customer)
        response = self.client.get("/api/tickets/", {"search": "Network", "status": "open", "priority": "urgent"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_validation_rejects_short_fields(self):
        self.client.force_authenticate(self.customer)
        response = self.client.post("/api/tickets/", self.payload(title="x", description="short"), format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("title", response.data)
        self.assertIn("description", response.data)

    def test_admin_can_assign_agent_and_update_status(self):
        ticket = Ticket.objects.create(title="Assigned ticket", description="Needs an assigned agent", category=self.category, customer=self.customer)
        self.client.force_authenticate(self.admin)
        response = self.client.patch(f"/api/tickets/{ticket.id}/", {"assigned_agent": self.agent.id, "status": "resolved"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        ticket.refresh_from_db()
        self.assertEqual(ticket.assigned_agent, self.agent)
        self.assertEqual(ticket.status, "resolved")
        self.assertIsNotNone(ticket.resolved_at)

    def test_soft_delete_preserves_record_and_hides_it(self):
        ticket = Ticket.objects.create(title="Delete me", description="Delete this test ticket", category=self.category, customer=self.customer)
        self.client.force_authenticate(self.customer)
        response = self.client.delete(f"/api/tickets/{ticket.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        ticket.refresh_from_db()
        self.assertIsNotNone(ticket.deleted_at)
        detail = self.client.get(f"/api/tickets/{ticket.id}/")
        self.assertEqual(detail.status_code, status.HTTP_404_NOT_FOUND)

    def test_unauthorized_ticket_access(self):
        response = self.client.get("/api/tickets/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
