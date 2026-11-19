from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from ..models import JobPosition
from ..serializers import JobPositionSerializer


class CreateJobPositionAPIView(APIView):
    def post(self, request):
        serializer = JobPositionSerializer(data=request.data)

        # is valid() method checks if the department exists If I'm not wrong (there is a foreign key to the department model in the job position model)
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