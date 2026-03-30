from rest_framework.response import Response


def api_response(*, success: bool, data, message: str = "", errors=None, status_code: int = 200):
    return Response(
        {
            "success": success,
            "data": data,
            "message": message,
            "errors": errors or {},
        },
        status=status_code,
    )
