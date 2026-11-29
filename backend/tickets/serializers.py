from django.utils import timezone
from rest_framework import serializers
from .models import Category, Ticket


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug", "is_active")
        read_only_fields = ("id",)


class TicketSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    customer_email = serializers.CharField(source="customer.email", read_only=True)
    assigned_agent_email = serializers.CharField(source="assigned_agent.email", read_only=True)

    class Meta:
        model = Ticket
        fields = (
            "id", "ticket_number", "title", "description", "category", "category_name",
            "priority", "status", "customer", "customer_email", "assigned_agent",
            "assigned_agent_email", "created_at", "updated_at", "resolved_at",
        )
        read_only_fields = ("id", "ticket_number", "customer", "customer_email",
                           "created_at", "updated_at", "resolved_at")

    def validate_title(self, value):
        value = value.strip()
        if len(value) < 3:
            raise serializers.ValidationError("Title must be at least 3 characters.")
        return value

    def validate_description(self, value):
        value = value.strip()
        if len(value) < 10:
            raise serializers.ValidationError("Description must be at least 10 characters.")
        return value

    def validate_assigned_agent(self, value):
        if value is not None and value.role not in ("agent", "admin"):
            raise serializers.ValidationError("Assigned user must be an agent or admin.")
        return value

    def validate(self, attrs):
        request = self.context["request"]
        if not request.user.is_authenticated:
            raise serializers.ValidationError("Authentication is required.")
        if self.instance is None:
            attrs.pop("assigned_agent", None)
            attrs.pop("status", None)
        elif request.user.role == "customer" and request.user != self.instance.customer:
            raise serializers.ValidationError("Customers can only update their own tickets.")
        return attrs

    def create(self, validated_data):
        return Ticket.objects.create(
            customer=self.context["request"].user,
            status=Ticket.Status.OPEN,
            **validated_data,
        )

    def update(self, instance, validated_data):
        status = validated_data.get("status")
        if status in (Ticket.Status.RESOLVED, Ticket.Status.CLOSED):
            validated_data.setdefault("resolved_at", timezone.now())
        elif "status" in validated_data:
            validated_data["resolved_at"] = None
        return super().update(instance, validated_data)
