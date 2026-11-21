from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from ..serializers import ResumeSerializer


@api_view(['POST'])
def upload_resume(request):
    serializer = ResumeSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    return Response(
        {
            'error': 'Invalid resume data or unsupported file format. Allowed formats: PDF, DOCX, TXT.',
            'details': serializer.errors,
        },
        status=status.HTTP_400_BAD_REQUEST,
    )