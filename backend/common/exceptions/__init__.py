from django.conf import settings
from rest_framework import status
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return response

    message = "Something went wrong"
    if isinstance(response.data, dict):
        detail = response.data.get("detail")
        if isinstance(detail, str):
            message = detail
    if not settings.DEBUG and response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR:
        message = "Something went wrong"

    return response.__class__(
        {
            "success": False,
            "message": message,
            "errors": response.data,
        },
        status=response.status_code,
        headers=getattr(response, "headers", None),
    )
