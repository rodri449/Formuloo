import logging
import re
import ipaddress
from datetime import datetime, timedelta
from django.utils import timezone
from ..models import DeviceAttempt, VelocityAttempt
from .ip_checker import IPChecker
from .email_checker import EmailChecker
from .phone_checker import PhoneChecker

logger = logging.getLogger('risk_assessment')

class FraudDetector:
    
    def __init__(self):
        self.ip_checker = IPChecker()
        self.email_checker = EmailChecker()
        self.phone_checker = PhoneChecker()
    
    def calculate_risk_score(self, registration_data):
        """
        Calcule le score de risque basé sur les règles définies
        """
        score = 0.0
        labels = []
        
        # Règle 1: Même device_id avec >3 comptes/24h
        device_score, device_labels = self._check_device_frequency(
            registration_data['device_id'], 
            registration_data['email']
        )
        score += device_score
        labels.extend(device_labels)
        
        # Règle 2: IP anormale (datacenter/VPN connu)
        ip_score, ip_labels = self._check_suspicious_ip(registration_data['ip'])
        score += ip_score
        labels.extend(ip_labels)
        
        # Règle 3: Email disposable
        email_score, email_labels = self._check_disposable_email(registration_data['email'])
        score += email_score
        labels.extend(email_labels)
        
        # Règle 4: Phone préfixe invalide / format incohérent
        phone_score, phone_labels = self._check_phone_validity(registration_data['phone'])
        score += phone_score
        labels.extend(phone_labels)
        
        # Règle 5: Vélocité: >5 tentatives / 10 min
        velocity_score, velocity_labels = self._check_velocity(registration_data['ip'])
        score += velocity_score
        labels.extend(velocity_labels)
        
        # Logger les détails pour le tuning
        logger.info(f"Risk assessment - Email: {registration_data['email']}, "
                   f"Score: {score}, Labels: {labels}")
        
        return min(score, 1.0), labels  # Cap à 1.0
    
    def _check_device_frequency(self, device_id, email):
        """Vérifie si le même device_id a créé >3 comptes en 24h"""
        cutoff_time = timezone.now() - timedelta(hours=24)
        
        # Compter les tentatives uniques par email pour ce device
        attempts_count = DeviceAttempt.objects.filter(
            device_id=device_id,
            timestamp__gte=cutoff_time
        ).values('email').distinct().count()
        
        # Enregistrer cette tentative
        DeviceAttempt.objects.create(device_id=device_id, email=email)
        
        if attempts_count > 3:
            return 0.4, ["multiple_accounts_same_device"]
        return 0.0, []
    
    def _check_suspicious_ip(self, ip):
        """Vérifie si l'IP est suspecte (VPN/datacenter)"""
        if self.ip_checker.is_datacenter_ip(ip):
            return 0.3, ["datacenter_ip"]
        elif self.ip_checker.is_vpn_ip(ip):
            return 0.3, ["vpn"]
        return 0.0, []
    
    def _check_disposable_email(self, email):
        """Vérifie si l'email est disposable"""
        if self.email_checker.is_disposable(email):
            return 0.5, ["disposable_email"]
        return 0.0, []
    
    def _check_phone_validity(self, phone):
        """Vérifie la validité du format et préfixe téléphone"""
        if not self.phone_checker.is_valid_format(phone):
            return 0.4, ["invalid_phone_format"]
        elif not self.phone_checker.is_valid_prefix(phone):
            return 0.4, ["invalid_phone_prefix"]
        return 0.0, []
    
    def _check_velocity(self, ip):
        """Vérifie si >5 tentatives en 10 minutes depuis cette IP"""
        cutoff_time = timezone.now() - timedelta(minutes=10)
        
        # Compter les tentatives
        attempts_count = VelocityAttempt.objects.filter(
            ip_address=ip,
            timestamp__gte=cutoff_time
        ).count()
        
        # Enregistrer cette tentative
        VelocityAttempt.objects.create(ip_address=ip)
        
        if attempts_count > 5:
            return 0.4, ["high_velocity"]
        return 0.0, []