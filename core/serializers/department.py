from rest_framework import serializers
from ..models import Department


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ['id', 'name', 'created_at', 'description']
        read_only_fields = ['id', 'created_at']