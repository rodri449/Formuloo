from django.urls import path
from .views import RegistrationScoreView

urlpatterns = [
    path('internal/risk/registration-score/', RegistrationScoreView.as_view(), name='registration-score'),
]