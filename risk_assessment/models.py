from django.db import models
from django.utils import timezone
from datetime import timedelta

class RegistrationAttempt(models.Model):
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    ip_address = models.GenericIPAddressField()
    device_id = models.CharField(max_length=255)
    user_agent = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    risk_score = models.FloatField()
    labels = models.JSONField(default=list)
    
    class Meta:
        db_table = 'registration_attempts'
        ordering = ['-timestamp']

class DeviceAttempt(models.Model):
    device_id = models.CharField(max_length=255, db_index=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    email = models.EmailField()
    
    class Meta:
        db_table = 'device_attempts'

class VelocityAttempt(models.Model):
    ip_address = models.GenericIPAddressField(db_index=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'velocity_attempts'