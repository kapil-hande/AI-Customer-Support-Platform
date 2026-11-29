from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from tickets.models import Ticket
from knowledge_base.models import KnowledgeArticle
from .provider import AIProvider, ProviderUnavailable


class AnalyzeTicketView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if request.user.role not in ("agent", "admin"):
            return Response({"detail": "Only agents and admins can use AI analysis."}, status=403)
        ticket_id = request.data.get("ticket")
        if not ticket_id:
            return Response({"ticket": ["This field is required."]}, status=400)
        try:
            ticket = Ticket.objects.get(pk=ticket_id, deleted_at__isnull=True)
        except (Ticket.DoesNotExist, TypeError, ValueError):
            return Response({"detail": "Ticket not found."}, status=404)
        try:
            result = AIProvider().analyze(ticket.title, ticket.description)
        except ProviderUnavailable as exc:
            return Response({"detail": str(exc), "fallback": None}, status=503)
        return Response(result)


class ArticleRecommendationsView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        title = str(request.data.get("title", "")).strip()
        description = str(request.data.get("description", "")).strip()
        if len(title) < 3 or len(description) < 10:
            return Response({"detail": "Title and description are required."}, status=400)
        terms = set((title + " " + description).lower().split())
        articles = KnowledgeArticle.objects.filter(status="published", deleted_at__isnull=True)
        matches = []
        for article in articles[:100]:
            score = len(terms.intersection(set((article.title + " " + article.summary).lower().split())))
            if score:
                matches.append({"id": article.id, "title": article.title, "slug": article.slug, "score": score})
        matches.sort(key=lambda item: item["score"], reverse=True)
        return Response({"recommendations": matches[:5]})
