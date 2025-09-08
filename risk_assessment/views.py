import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from .serializers import (
    RegistrationScoreRequestSerializer, 
    RegistrationScoreResponseSerializer
)
from .services.fraud_detector import FraudDetector
from .models import RegistrationAttempt

logger = logging.getLogger('risk_assessment')

@method_decorator(csrf_exempt, name='dispatch')
class RegistrationScoreView(APIView):
    """
    Endpoint POST /internal/risk/registration-score
    Calcule le score de risque pour une nouvelle inscription
    """
    
    def post(self, request):
        try:
            # Validation des données d'entrée
            serializer = RegistrationScoreRequestSerializer(data=request.data)
            
            if not serializer.is_valid():
                return Response(
                    {"error": "Invalid input", "details": serializer.errors},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Extraction des données validées
            registration_data = serializer.validated_data
            
            # Calcul du score de risque
            fraud_detector = FraudDetector()
            risk_score, labels = fraud_detector.calculate_risk_score(registration_data)
            
            # Enregistrement pour l'analyse
            RegistrationAttempt.objects.create(
                email=registration_data['email'],
                phone=registration_data['phone'],
                ip_address=registration_data['ip'],
                device_id=registration_data['device_id'],
                user_agent=registration_data['user_agent'],
                risk_score=risk_score,
                labels=labels
            )
            
            # Préparation de la réponse
            response_data = {
                'risk_score': risk_score,
                'labels': labels
            }
            
            response_serializer = RegistrationScoreResponseSerializer(response_data)
            
            return Response(
                response_serializer.data, 
                status=status.HTTP_200_OK
            )
            
        except Exception as e:
            logger.error(f"Error in registration score calculation: {str(e)}")
            
            # Fallback score en cas d'erreur
            return Response(
                {'risk_score': 0.2, 'labels': ['system_error']},
                status=status.HTTP_200_OK
            )