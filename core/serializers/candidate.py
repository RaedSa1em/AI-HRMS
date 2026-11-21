from rest_framework import serializers
from ..models import Candidate
import re

class CandidateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Candidate
        fields = ['id', 'full_name', 'email', 'phone', 'created_at']
        read_only_fields = ['id', 'created_at']


    def validate_phone(self, value: str) -> str:
        # (blank=True)
        if not value:
            return value

        cleaned = value.strip()

        if not re.fullmatch(r"^\+?[0-9\s\-]{7,15}$", cleaned):
            raise serializers.ValidationError(
                "Enter a valid phone number containing digits (optional leading +)."
            )

        return cleaned