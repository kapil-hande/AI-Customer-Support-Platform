from django.db.models import Count
from django.db.models.functions import TruncDate
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from tickets.models import Ticket


class AnalyticsPermission(IsAuthenticated):
    pass


class OverviewAnalyticsView(APIView):
    permission_classes = [AnalyticsPermission]

    def get(self, request):
        qs = Ticket.objects.filter(deleted_at__isnull=True)
        if request.user.role == "customer":
            qs = qs.filter(customer=request.user)
        elif request.user.role == "agent":
            qs = qs.filter(assigned_agent=request.user)
        return Response({
            "total": qs.count(),
            "open": qs.filter(status=Ticket.Status.OPEN).count(),
            "pending": qs.filter(status=Ticket.Status.PENDING).count(),
            "resolved": qs.filter(status=Ticket.Status.RESOLVED).count(),
            "closed": qs.filter(status=Ticket.Status.CLOSED).count(),
        })


class AnalyticsBreakdownView(APIView):
    permission_classes = [AnalyticsPermission]

    def get(self, request, breakdown):
        qs = Ticket.objects.filter(deleted_at__isnull=True)
        if request.user.role == "customer":
            qs = qs.filter(customer=request.user)
        elif request.user.role == "agent":
            qs = qs.filter(assigned_agent=request.user)
        field_map = {
            "priority": "priority",
            "status": "status",
            "category": "category__name",
            "agent": "assigned_agent__email",
            "timeline": None,
        }
        if breakdown not in field_map:
            return Response({"detail": "Unknown analytics breakdown."}, status=400)
        rows = qs.values(field_map[breakdown]).annotate(count=Count("id")).order_by("-count")
        if breakdown == "timeline":
            rows = qs.annotate(date=TruncDate("created_at")).values("date").annotate(count=Count("id")).order_by("date")
        return Response({"breakdown": breakdown, "data": list(rows)})
