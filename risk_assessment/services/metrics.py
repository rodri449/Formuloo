import json
from datetime import datetime, timedelta
from django.utils import timezone
from django.db.models import Count, Avg, Q
from ..models import RegistrationAttempt

class FraudMetricsService:
    """Service pour calculer les métriques du système de détection de fraude"""
    
    @staticmethod
    def get_daily_metrics(days=7):
        """Récupère les métriques des derniers jours"""
        end_date = timezone.now()
        start_date = end_date - timedelta(days=days)
        
        attempts = RegistrationAttempt.objects.filter(
            timestamp__gte=start_date,
            timestamp__lte=end_date
        )
        
        metrics = {
            'total_attempts': attempts.count(),
            'average_risk_score': attempts.aggregate(Avg('risk_score'))['risk_score__avg'] or 0,
            'high_risk_attempts': attempts.filter(risk_score__gte=0.7).count(),
            'medium_risk_attempts': attempts.filter(
                risk_score__gte=0.4, 
                risk_score__lt=0.7
            ).count(),
            'low_risk_attempts': attempts.filter(risk_score__lt=0.4).count(),
        }
        
        # Top labels de fraude
        all_labels = []
        for attempt in attempts:
            if attempt.labels:
                all_labels.extend(attempt.labels)
        
        label_counts = {}
        for label in all_labels:
            label_counts[label] = label_counts.get(label, 0) + 1
        
        metrics['top_fraud_labels'] = sorted(
            label_counts.items(), 
            key=lambda x: x[1], 
            reverse=True
        )[:10]
        
        return metrics
    
    @staticmethod
    def get_rule_performance():
        """Analyse les performances de chaque règle"""
        attempts = RegistrationAttempt.objects.all()
        
        rule_stats = {
            'disposable_email': 0,
            'vpn': 0,
            'datacenter_ip': 0,
            'multiple_accounts_same_device': 0,
            'high_velocity': 0,
            'invalid_phone_format': 0,
            'invalid_phone_prefix': 0,
        }
        
        for attempt in attempts:
            if attempt.labels:
                for label in attempt.labels:
                    if label in rule_stats:
                        rule_stats[label] += 1
        
        return rule_stats