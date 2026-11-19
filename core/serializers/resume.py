from rest_framework import serializers
from ..models import Resume

import os

class ResumeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resume
        fields = ['id', 'candidate', 'file', 'uploaded_at']
        read_only_fields = ['id', 'uploaded_at']

    # Validate the uploaded file to ensure it is in an allowed format (PDF, DOCX, TXT), I'm not sure for it becuase it's ai made  :)
    def validate_file(self, value):
        allowed_extensions = ['.pdf', '.docx', '.txt']
        ext = os.path.splitext(value.name)[1].lower()
        if ext not in allowed_extensions:
            raise serializers.ValidationError(
                'Unsupported file type. Only PDF, DOCX, and TXT files are allowed.'
            )
        return value