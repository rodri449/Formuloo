from rest_framework import serializers

class RegistrationScoreRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=20)
    ip = serializers.IPAddressField()
    device_id = serializers.CharField(max_length=255)
    user_agent = serializers.CharField()

class RegistrationScoreResponseSerializer(serializers.Serializer):
    risk_score = serializers.FloatField()
    labels = serializers.ListField(child=serializers.CharField())
class RegistrationRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(min_length=8)
    first_name = serializers.CharField(max_length=100)
    last_name = serializers.CharField(max_length=100)
    phone = serializers.CharField(max_length=20, required=False)
    device_id = serializers.CharField(max_length=255, required=False)
    terms_accepted = serializers.BooleanField()
    
    def validate_terms_accepted(self, value):
        if not value:
            raise serializers.ValidationError("Terms must be accepted")
        return value