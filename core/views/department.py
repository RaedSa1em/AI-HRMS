from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from ..models import Department
from ..serializers import DepartmentSerializer


class DepartmentAPIView(APIView):
    def post(self, request):
        serializer = DepartmentSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        else:
            return Response(
                {
                    'error': 'Invalid data',
                    'details': serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )