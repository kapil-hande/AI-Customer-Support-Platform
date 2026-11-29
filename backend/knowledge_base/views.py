from django.db.models import Q
from django.utils import timezone
from rest_framework import permissions, viewsets
from rest_framework.exceptions import PermissionDenied
from .models import KnowledgeArticle
from .serializers import KnowledgeArticleSerializer


class ArticleManagementPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if view.action in ("create", "update", "partial_update", "destroy"):
            return request.user.role in ("agent", "admin")
        return True


class KnowledgeArticleViewSet(viewsets.ModelViewSet):
    serializer_class = KnowledgeArticleSerializer
    permission_classes = [ArticleManagementPermission]

    def get_queryset(self):
        queryset = KnowledgeArticle.objects.filter(deleted_at__isnull=True).select_related("category", "created_by")
        user = self.request.user
        if not user.is_authenticated:
            return queryset.none()
        if user.role not in ("agent", "admin"):
            queryset = queryset.filter(status=KnowledgeArticle.Status.PUBLISHED)
        search = self.request.query_params.get("search")
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search)
                | Q(summary__icontains=search)
                | Q(content__icontains=search)
                | Q(slug__icontains=search)
            )
        category = self.request.query_params.get("category")
        if category:
            queryset = queryset.filter(category_id=category)
        status = self.request.query_params.get("status")
        if status:
            queryset = queryset.filter(status=status)
        tag = self.request.query_params.get("tag")
        if tag:
            queryset = queryset.filter(tags__icontains=tag)
        return queryset

    def perform_destroy(self, instance):
        instance.deleted_at = timezone.now()
        instance.save(update_fields=["deleted_at", "updated_at"])
