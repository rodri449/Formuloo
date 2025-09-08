from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from ..services.metrics import FraudMetricsService

class MetricsView(APIView):
    """Endpoint pour récupérer les métriques du système"""
    
    def get(self, request):
        days = int(request.GET.get('days', 7))
        
        metrics = FraudMetricsService.get_daily_metrics(days)
        rule_performance = FraudMetricsService.get_rule_performance()
        
        return Response({
            'period_metrics': metrics,
            'rule_performance': rule_performance,
            'generated_at': timezone.now().isoformat()
        })