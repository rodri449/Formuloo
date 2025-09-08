from django.test import TestCase
from django.utils import timezone
from datetime import timedelta
from ..services.fraud_detector import FraudDetector
from ..models import DeviceAttempt, VelocityAttempt

class FraudDetectorTest(TestCase):
    
    def setUp(self):
        self.detector = FraudDetector()
        self.sample_data = {
            'email': 'test@example.com',
            'phone': '+237612345678',
            'ip': '192.168.1.1',
            'device_id': 'device123',
            'user_agent': 'Mozilla/5.0...'
        }
    
    def test_device_frequency_rule(self):
        """Test de la règle de fréquence des devices"""
        device_id = 'test_device'
        
        # Créer 4 tentatives avec des emails différents
        for i in range(4):
            DeviceAttempt.objects.create(
                device_id=device_id,
                email=f'test{i}@example.com'
            )
        
        score, labels = self.detector._check_device_frequency(device_id, 'new@example.com')
        
        self.assertEqual(score, 0.4)
        self.assertIn('multiple_accounts_same_device', labels)
    
    def test_disposable_email_rule(self):
        """Test de la règle email jetable"""
        score, labels = self.detector._check_disposable_email('test@10minutemail.com')
        
        self.assertEqual(score, 0.5)
        self.assertIn('disposable_email', labels)
    
    def test_velocity_rule(self):
        """Test de la règle de vélocité"""
        ip = '192.168.1.100'
        
        # Créer 6 tentatives récentes
        for _ in range(6):
            VelocityAttempt.objects.create(ip_address=ip)
        
        score, labels = self.detector._check_velocity(ip)
        
        self.assertEqual(score, 0.4)
        self.assertIn('high_velocity', labels)
    
    def test_full_risk_calculation(self):
        """Test du calcul complet du score"""
        fraudulent_data = {
            'email': 'test@tempmail.org',  # Email jetable
            'phone': '+237612345678',
            'ip': '198.51.100.7',  # VPN IP
            'device_id': 'device123',
            'user_agent': 'Mozilla/5.0...'
        }
        
        score, labels = self.detector.calculate_risk_score(fraudulent_data)
        
        self.assertGreater(score, 0.5)  # Score élevé attendu
        self.assertIn('disposable_email', labels)
        self.assertIn('vpn', labels)