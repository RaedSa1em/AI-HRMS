from rest_framework import serializers
from ..models import JobPosition


class JobPositionSerializer(serializers.ModelSerializer):

    # This field is read-only and will display the name of the related department
    department_name = serializers.CharField(source='department.name', read_only=True)

    class Meta:
        model = JobPosition
        fields = ['id', 'department', 'department_name', 'title', 'description', 'requirements_skills', 'created_at']
        read_only_fields = ['id', 'department_name', 'created_at']