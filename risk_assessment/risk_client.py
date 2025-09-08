import requests
import logging
from django.conf import settings
from typing import Dict, Tuple

logger = logging.getLogger('risk_assessment')

class RiskAssessmentClient:
    """
    Client pour appeler l'API de scoring depuis l'endpoint /register
    """
    
    def __init__(self, base_url: str = 'http://localhost:8000'):
        self.base_url = base_url
        self.timeout = 5  # 5 secondes de timeout
    
    def assess_registration_risk(self, registration_data: Dict) -> Tuple[float, list]:
        """
        Évalue le risque d'une inscription
        Retourne: (risk_score, labels)
        """
        try:
            url = f"{self.base_url}/internal/risk/registration-score/"
            
            response = requests.post(
                url,
                json=registration_data,
                timeout=self.timeout,
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('risk_score', 0.2), data.get('labels', [])
            else:
                logger.error(f"Risk assessment API error: {response.status_code}")
                return 0.2, ['api_error']  # Fallback score
                
        except requests.Timeout:
            logger.error("Risk assessment API timeout")
            return 0.2, ['timeout']  # Fallback score
            
        except Exception as e:
            logger.error(f"Risk assessment API exception: {str(e)}")
            return 0.2, ['system_error']  # Fallback score

class RegistrationDecisionEngine:
    """
    Moteur de décision basé sur les seuils définis
    """
    
    # Seuils définis dans les critères d'acceptation
    MANUAL_REVIEW_THRESHOLD = 0.7
    FRICTION_THRESHOLD = 0.4
    
    @classmethod
    def get_action(cls, risk_score: float) -> str:
        """
        Détermine l'action à prendre basée sur le score
        """
        if risk_score >= cls.MANUAL_REVIEW_THRESHOLD:
            return 'manual_review'
        elif risk_score >= cls.FRICTION_THRESHOLD:
            return 'add_friction'  # Captcha/OTP plus strict
        else:
            return 'allow'
    
    @classmethod
    def should_add_friction(cls, risk_score: float) -> bool:
        """Vérifie si on doit ajouter de la friction"""
        return risk_score >= cls.FRICTION_THRESHOLD
    
    @classmethod
    def requires_manual_review(cls, risk_score: float) -> bool:
        """Vérifie si une revue manuelle est nécessaire"""
        return risk_score >= cls.MANUAL_REVIEW_THRESHOLD