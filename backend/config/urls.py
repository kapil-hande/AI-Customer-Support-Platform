from django.contrib import admin
from django.urls import path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response({
            "success": True,
            "message": "LMS API is running",
        })


class AreaTestView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response({"success": True, "message": "LMS API area is ready"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/health/", HealthView.as_view(), name="health"),
    path("api/v1/auth/", AreaTestView.as_view()),
    path("api/v1/users/", AreaTestView.as_view()),
    path("api/v1/courses/", AreaTestView.as_view()),
    path("api/v1/enrollments/", AreaTestView.as_view()),
    path("api/v1/progress/", AreaTestView.as_view()),
    path("api/v1/quizzes/", AreaTestView.as_view()),
    path("api/v1/assignments/", AreaTestView.as_view()),
    path("api/v1/certificates/", AreaTestView.as_view()),
    path("api/v1/payments/", AreaTestView.as_view()),
    path("api/v1/reviews/", AreaTestView.as_view()),
    path("api/v1/notifications/", AreaTestView.as_view()),
    path("api/v1/analytics/", AreaTestView.as_view()),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
]
