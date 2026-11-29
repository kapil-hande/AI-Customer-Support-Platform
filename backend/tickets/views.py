from django.db.models import Q
from django.utils import timezone
from rest_framework import permissions, viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Category, Ticket
from .serializers import CategorySerializer, TicketSerializer


class IsAdminOrAgent(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "admin"


class TicketViewSet(viewsets.ModelViewSet):
    serializer_class = TicketSerializer

    def get_queryset(self):
        queryset = Ticket.objects.filter(deleted_at__isnull=True).select_related(
            "category", "customer", "assigned_agent"
        )
        user = self.request.user
        if user.role == "customer":
            queryset = queryset.filter(customer=user)
        search = self.request.query_params.get("search")
        if search:
            queryset = queryset.filter(
                Q(ticket_number__icontains=search)
                | Q(title__icontains=search)
                | Q(description__icontains=search)
                | Q(customer__email__icontains=search)
                | Q(assigned_agent__email__icontains=search)
            )
        for field in ("status", "priority", "category", "assigned_agent"):
            value = self.request.query_params.get(field)
            if value:
                queryset = queryset.filter(**{field: value})
        start = self.request.query_params.get("start_date")
        end = self.request.query_params.get("end_date")
        if start:
            queryset = queryset.filter(created_at__date__gte=start)
        if end:
            queryset = queryset.filter(created_at__date__lte=end)
        ordering = self.request.query_params.get("ordering")
        allowed = {"created_at", "-created_at", "updated_at", "-updated_at", "priority", "-priority"}
        if ordering in allowed:
            queryset = queryset.order_by(ordering)
        return queryset

    def perform_create(self, serializer):
        serializer.save()

    def perform_destroy(self, instance):
        user = self.request.user
        if user.role == "customer" and instance.customer != user:
            raise PermissionDenied("You cannot delete another customer's ticket.")
        instance.deleted_at = timezone.now()
        instance.save(update_fields=["deleted_at", "updated_at"])

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        if request.user.role == "customer" and request.user != instance.customer:
            raise PermissionDenied("Customers can only update their own tickets.")
        if request.user.role == "customer":
            mutable = {"title", "description", "category", "priority"}
            unsupported = set(request.data.keys()) - mutable
            if unsupported:
                raise PermissionDenied("Customers cannot change this ticket field.")
        return super().update(request, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        kwargs["partial"] = True
        return self.update(request, *args, **kwargs)

    @action(detail=False, methods=["get"])
    def mine(self, request):
        tickets = self.get_queryset().filter(customer=request.user)
        page = self.paginate_queryset(tickets)
        serializer = self.get_serializer(page or tickets, many=True)
        return self.get_paginated_response(serializer.data) if page is not None else Response(serializer.data)


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAdminOrAgent()]
        return [permissions.IsAuthenticated()]
