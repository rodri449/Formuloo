from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
import json

class RegistrationScoreAPITest(TestCase):
    
    def setUp(self):
        self.client = APIClient()
        self.url = reverse('registration-score')
    
    def test_valid_request(self):
        """Test d'une requête valide"""
        data = {
            'email': 'test@example.com',
            'phone': '+237612345678',
            'ip': '192.168.1.1',
            'device_id': 'device123',
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
        }
        
        response = self.client.post(self.url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('risk_score', response.data)
        self.assertIn('labels', response.data)
        self.assertIsInstance(response.data['risk_score'], float)
        self.assertIsInstance(response.data['labels'], list)
    
    def test_high_risk_request(self):
        """Test d'une requête à haut risque"""
        data = {
            'email': 'test@tempmail.org',  # Email jetable
            'phone': '+237612345678',
            'ip': '198.51.100.7',  # VPN
            'device_id': 'device123',
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
        }
        
        response = self.client.post(self.url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreater(response.data['risk_score'], 0.5)
        self.assertTrue(len(response.data['labels']) > 0)
    
    def test_invalid_email(self):
        """Test avec email invalide"""
        data = {
            'email': 'invalid-email',
            'phone': '+237612345678',
            'ip': '192.168.1.1',
            'device_id': 'device123',
            'user_agent': 'Mozilla/5.0'
        }
        
        response = self.client.post(self.url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_missing_fields(self):
        """Test avec champs manquants"""
        data = {
            'email': 'test@example.com',
            # phone manquant
            'ip': '192.168.1.1',
            'device_id': 'device123',
            'user_agent': 'Mozilla/5.0'
        }
        
        response = self.client.post(self.url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)