from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from tickets.models import Category, Ticket

User = get_user_model()


class AnalyticsApiTests(APITestCase):
    def setUp(self):
        self.customer = User.objects.create_user(email="analytics@qa.test", password="Long!SecurePassword51")
        self.category = Category.objects.create(name="Billing", slug="billing")

    def test_overview_counts_actual_database_records(self):
        Ticket.objects.create(title="Open billing", description="Open billing ticket", category=self.category, customer=self.customer, status="open")
        Ticket.objects.create(title="Closed billing", description="Closed billing ticket", category=self.category, customer=self.customer, status="closed")
        self.client.force_authenticate(self.customer)
        response = self.client.get("/api/analytics/overview/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total"], 2)
        self.assertEqual(response.data["open"], 1)
        self.assertEqual(response.data["closed"], 1)

    def test_priority_breakdown(self):
        Ticket.objects.create(title="Urgent billing", description="Urgent billing ticket", category=self.category, customer=self.customer, priority="urgent")
        self.client.force_authenticate(self.customer)
        response = self.client.get("/api/analytics/priority/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["breakdown"], "priority")
        self.assertTrue(any(row["priority"] == "urgent" and row["count"] == 1 for row in response.data["data"]))
