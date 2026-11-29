from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from tickets.models import Category
from .models import KnowledgeArticle

User = get_user_model()


class KnowledgeArticleApiTests(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Account", slug="account")
        self.customer = User.objects.create_user(email="kb-customer@qa.test", password="Long!SecurePassword51")
        self.agent = User.objects.create_user(email="kb-agent@qa.test", password="Long!SecurePassword51", role=User.Role.AGENT)

    def payload(self, **overrides):
        data = {
            "title": "Password reset guide",
            "summary": "How to reset your password",
            "content": "Open the login page and use the password reset link.",
            "category": self.category.id,
            "tags": ["password", "login"],
            "status": "published",
        }
        data.update(overrides)
        return data

    def test_agent_creates_published_article(self):
        self.client.force_authenticate(self.agent)
        response = self.client.post("/api/knowledge-base/", self.payload(), format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        article = KnowledgeArticle.objects.get(pk=response.data["id"])
        self.assertEqual(article.created_by, self.agent)
        self.assertIsNotNone(article.published_at)

    def test_customer_cannot_create_article(self):
        self.client.force_authenticate(self.customer)
        response = self.client.post("/api/knowledge-base/", self.payload(), format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_customer_only_sees_published_articles(self):
        draft = KnowledgeArticle.objects.create(title="Draft", summary="", content="Draft content that is long enough", category=self.category, tags=[], status="draft", created_by=self.agent)
        published = KnowledgeArticle.objects.create(title="Published", summary="", content="Published content that is long enough", category=self.category, tags=[], status="published", created_by=self.agent)
        self.client.force_authenticate(self.customer)
        response = self.client.get("/api/knowledge-base/")
        ids = [item["id"] for item in response.data["results"]]
        self.assertIn(published.id, ids)
        self.assertNotIn(draft.id, ids)

    def test_search_and_tag_filter(self):
        article = KnowledgeArticle.objects.create(title="Login recovery", summary="", content="Detailed login recovery article", category=self.category, tags=["login", "password"], status="published", created_by=self.agent)
        self.client.force_authenticate(self.customer)
        response = self.client.get("/api/knowledge-base/", {"search": "recovery", "tag": "login"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["id"], article.id)

    def test_soft_delete_hides_article(self):
        article = KnowledgeArticle.objects.create(title="Delete article", summary="", content="Article content that is long enough", category=self.category, tags=[], status="published", created_by=self.agent)
        self.client.force_authenticate(self.agent)
        response = self.client.delete(f"/api/knowledge-base/{article.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        article.refresh_from_db()
        self.assertIsNotNone(article.deleted_at)
