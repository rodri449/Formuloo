from django.contrib import admin
from .models import RegistrationAttempt, DeviceAttempt, VelocityAttempt

@admin.register(RegistrationAttempt)
class RegistrationAttemptAdmin(admin.ModelAdmin):
    list_display = ['email', 'ip_address', 'risk_score', 'timestamp']
    list_filter = ['risk_score', 'timestamp', 'labels']
    search_fields = ['email', 'ip_address', 'device_id']
    readonly_fields = ['timestamp']
    
    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.order_by('-timestamp')

@admin.register(DeviceAttempt)
class DeviceAttemptAdmin(admin.ModelAdmin):
    list_display = ['device_id', 'email', 'timestamp']
    list_filter = ['timestamp']
    search_fields = ['device_id', 'email']

@admin.register(VelocityAttempt)
class VelocityAttemptAdmin(admin.ModelAdmin):
    list_display = ['ip_address', 'timestamp']
    list_filter = ['timestamp']
    search_fields = ['ip_address']