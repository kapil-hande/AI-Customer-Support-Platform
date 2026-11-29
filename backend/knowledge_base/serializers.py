from django.utils import timezone
from rest_framework import serializers
from .models import KnowledgeArticle


class KnowledgeArticleSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    created_by_email = serializers.CharField(source="created_by.email", read_only=True)

    class Meta:
        model = KnowledgeArticle
        fields = (
            "id", "title", "slug", "summary", "content", "category", "category_name",
            "tags", "status", "created_by", "created_by_email", "created_at",
            "updated_at", "published_at",
        )
        read_only_fields = ("id", "slug", "created_by", "created_by_email",
                           "created_at", "updated_at", "published_at")

    def validate_title(self, value):
        value = value.strip()
        if len(value) < 3:
            raise serializers.ValidationError("Title must be at least 3 characters.")
        return value

    def validate_content(self, value):
        value = value.strip()
        if len(value) < 20:
            raise serializers.ValidationError("Content must be at least 20 characters.")
        return value

    def validate_tags(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError("Tags must be a list.")
        if len(value) > 20:
            raise serializers.ValidationError("A maximum of 20 tags is allowed.")
        if any(not isinstance(tag, str) or not tag.strip() for tag in value):
            raise serializers.ValidationError("Each tag must be a non-empty string.")
        return [tag.strip() for tag in value]

    def create(self, validated_data):
        published_at = timezone.now() if validated_data.get("status") == KnowledgeArticle.Status.PUBLISHED else None
        return KnowledgeArticle.objects.create(
            created_by=self.context["request"].user,
            published_at=published_at,
            **validated_data,
        )

    def update(self, instance, validated_data):
        status = validated_data.get("status", instance.status)
        if status == KnowledgeArticle.Status.PUBLISHED and instance.published_at is None:
            validated_data["published_at"] = timezone.now()
        if status == KnowledgeArticle.Status.DRAFT:
            validated_data["published_at"] = None
        return super().update(instance, validated_data)
