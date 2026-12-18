from rest_framework import serializers

MAX_DESCRIPTION_LENGTH = 1500

class IntakeParseSerializer(serializers.Serializer[dict[str, str]]):
    """
    Validate plain-English AI workload intake requests.
    """
    description = serializers.CharField(
        required=True,
        allow_blank=False,
        trim_whitespace=True,
        max_length=MAX_DESCRIPTION_LENGTH,
        error_messages={
            "required": "Description is required.",
            "blank": "Description cannot be empty.",
            "max_length": (
                "Description must not exceed 1500 characters."
            ),
            "invalid": "Description must be a valid string.",
        },
    )
