import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from ..services.risk_client import RiskAssessmentClient, RegistrationDecisionEngine
from ..serializers import RegistrationRequestSerializer

logger = logging.getLogger('risk_assessment')

@method_decorator(csrf_exempt, name='dispatch')
class RegisterView(APIView):
    """
    Endpoint mockup POST /register
    Simule le processus d'inscription avec intégration du scoring de risque
    """
    
    def post(self, request):
        try:
            # Validation des données d'inscription
            serializer = RegistrationRequestSerializer(data=request.data)
            
            if not serializer.is_valid():
                return Response(
                    {"success": False, "error": "Invalid registration data", 
                     "details": serializer.errors},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            registration_data = serializer.validated_data
            
            # Extraction des métadonnées de la requête
            risk_data = {
                'email': registration_data['email'],
                'phone': registration_data.get('phone', ''),
                'ip': self._get_client_ip(request),
                'device_id': registration_data.get('device_id', ''),
                'user_agent': request.META.get('HTTP_USER_AGENT', '')
            }
            
            # Appel du service de scoring (avec gestion des timeouts)
            risk_client = RiskAssessmentClient()
            risk_score, labels = risk_client.assess_registration_risk(risk_data)
            
            # Déterminer l'action à prendre
            action = RegistrationDecisionEngine.get_action(risk_score)
            
            logger.info(f"Registration attempt - Email: {registration_data['email']}, "
                       f"Risk Score: {risk_score}, Action: {action}, Labels: {labels}")
            
            # Simuler le traitement selon l'action
            if action == 'manual_review':
                return self._handle_manual_review(registration_data, risk_score, labels)
            elif action == 'add_friction':
                return self._handle_add_friction(registration_data, risk_score, labels)
            else:  # allow
                return self._handle_allow_registration(registration_data, risk_score, labels)
                
        except Exception as e:
            logger.error(f"Registration error: {str(e)}")
            return Response(
                {"success": False, "error": "Internal server error"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def _get_client_ip(self, request):
        """Extrait l'IP du client"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def _handle_manual_review(self, registration_data, risk_score, labels):
        """Gère les cas nécessitant une revue manuelle"""
        # Shadow mode: pas de blocage en production au départ
        logger.warning(f"HIGH RISK registration flagged for manual review: "
                      f"{registration_data['email']} - Score: {risk_score}")
        
        return Response({
            "success": True,
            "message": "Registration successful",
            "user_id": f"user_{hash(registration_data['email'])}",
            "shadow_mode": True,
            "risk_assessment": {
                "score": risk_score,
                "labels": labels,
                "action": "manual_review_flagged"
            }
        }, status=status.HTTP_201_CREATED)
    
    def _handle_add_friction(self, registration_data, risk_score, labels):
        """Gère les cas nécessitant de la friction supplémentaire"""
        return Response({
            "success": False,
            "message": "Additional verification required",
            "require_captcha": True,
            "require_phone_verification": True,
            "risk_assessment": {
                "score": risk_score,
                "labels": labels,
                "action": "friction_added"
            }
        }, status=status.HTTP_202_ACCEPTED)
    
    def _handle_allow_registration(self, registration_data, risk_score, labels):
        """Gère les inscriptions autorisées sans friction"""
        return Response({
            "success": True,
            "message": "Registration successful",
            "user_id": f"user_{hash(registration_data['email'])}",
            "risk_assessment": {
                "score": risk_score,
                "labels": labels,
                "action": "allowed"
            }
        }, status=status.HTTP_201_CREATED)