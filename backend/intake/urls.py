
from django.urls import path

from intake.views import IntakeParseView


app_name = "intake"

urlpatterns = [
    path(
        "parse/",
        IntakeParseView.as_view(),
        name="parse",
    ),
]
