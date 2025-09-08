import random
import json
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from risk_assessment.services.fraud_detector import FraudDetector

class Command(BaseCommand):
    help = 'Génère des données synthétiques pour tester la précision des règles'
    
    def add_arguments(self, parser):
        parser.add_argument('--count', type=int, default=1000, help='Nombre d\'enregistrements à générer')
    
    def handle(self, *args, **options):
        detector = FraudDetector()
        count = options['count']
        
        # Générer des cas légitimes et frauduleux
        legitimate_cases = self.generate_legitimate_cases(count // 2)
        fraudulent_cases = self.generate_fraudulent_cases(count // 2)
        
        all_cases = legitimate_cases + fraudulent_cases
        random.shuffle(all_cases)
        
        # Évaluer chaque cas
        results = []
        correct_predictions = 0
        
        for case in all_cases:
            score, labels = detector.calculate_risk_score(case['data'])
            
            # Définir le seuil de décision (0.4 comme exemple)
            predicted_fraud = score >= 0.4
            actual_fraud = case['is_fraud']
            
            is_correct = predicted_fraud == actual_fraud
            if is_correct:
                correct_predictions += 1
            
            results.append({
                'data': case['data'],
                'actual_fraud': actual_fraud,
                'predicted_fraud': predicted_fraud,
                'score': score,
                'labels': labels,
                'correct': is_correct
            })
        
        accuracy = correct_predictions / len(all_cases) * 100
        
        self.stdout.write(f"Précision globale: {accuracy:.1f}%")
        
        # Sauvegarder les résultats
        with open('fraud_detection_results.json', 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        self.stdout.write(f"Résultats sauvegardés dans fraud_detection_results.json")
    
    def generate_legitimate_cases(self, count):
        """Génère des cas légitimes"""
        cases = []
        legitimate_domains = ['gmail.com', 'yahoo.com', 'outlook.com', 'orange.cm']
        
        for i in range(count):
            case = {
                'is_fraud': False,
                'data': {
                    'email': f'user{i}@{random.choice(legitimate_domains)}',
                    'phone': f'+237{random.choice([2,3,6,7])}{random.randint(10000000, 99999999)}',
                    'ip': f'192.168.{random.randint(1,255)}.{random.randint(1,255)}',
                    'device_id': f'device_{i}',
                    'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
            }
            cases.append(case)
        
        return cases
    
    def generate_fraudulent_cases(self, count):
        """Génère des cas frauduleux"""
        cases = []
        disposable_domains = ['tempmail.org', '10minutemail.com', 'guerrillamail.com']
        vpn_ips = ['198.51.100.7', '203.0.113.1']
        
        for i in range(count):
            # Différents types de fraude
            fraud_type = random.choice(['disposable_email', 'vpn_ip', 'same_device', 'invalid_phone'])
            
            case = {
                'is_fraud': True,
                'data': {
                    'email': f'fraud{i}@example.com',
                    'phone': f'+237{random.choice([2,3,6,7])}{random.randint(10000000, 99999999)}',
                    'ip': f'10.0.{random.randint(1,255)}.{random.randint(1,255)}',
                    'device_id': f'device_{i}',
                    'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
            }
            
            # Modifier selon le type de fraude
            if fraud_type == 'disposable_email':
                case['data']['email'] = f'fraud{i}@{random.choice(disposable_domains)}'
            elif fraud_type == 'vpn_ip':
                case['data']['ip'] = random.choice(vpn_ips)
            elif fraud_type == 'same_device':
                case['data']['device_id'] = 'shared_device_123'  # Même device
            elif fraud_type == 'invalid_phone':
                case['data']['phone'] = f'+1{random.randint(1000000000, 9999999999)}'  # Format US
            
            cases.append(case)
        
        return cases