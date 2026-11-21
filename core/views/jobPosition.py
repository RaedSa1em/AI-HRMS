from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from ..serializers import JobPositionSerializer


@api_view(['POST'])
def create_job_position(request):
    serializer = JobPositionSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    return Response(
        {
            'error': 'Invalid job position data',
            'details': serializer.errors,
        },
        status=status.HTTP_400_BAD_REQUEST,
    )