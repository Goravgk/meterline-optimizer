import logging
from typing import Any
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from intake.serializers import IntakeParseSerializer
from intake.throttles import IntakeIPThrottle
from intake.services.parser import parse_intake_description


logger = logging.getLogger(__name__)

class IntakeParseView(APIView):
    """
    Parse plain-English AI workload descriptions.

    POST /api/intake/parse/

    - Maximum description length: 1500 characters.
    - Rate limit: 10 requests per hour per IP.
    - Daily API budget: $4.80 operational cap.
    - Graceful fallback on LLM or validation failures.
    """

    permission_classes = [AllowAny]
    throttle_classes = [IntakeIPThrottle]

    def post(self, request: Any) -> Response:

        serializer = IntakeParseSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        description = serializer.validated_data["description"]

        try:
            result = parse_intake_description(
                description=description
            )

        except Exception:
            logger.exception(
                "Unexpected error during AI intake parsing."
            )

            result = {
                "fallback": True,
                "reason": "parse_failed",
                "lines": [],
            }

        return Response(
            result,
            status=status.HTTP_200_OK,
        )
