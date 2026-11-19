from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from ..models import Candidate
from ..serializers import CandidateSerializer


class CreateCandidateAPIView(APIView):
    def post(self, request):
        serializer = CandidateSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(
            {
                'error': 'Invalid candidate data',
                'details': serializer.errors,
            },
            status=status.HTTP_400_BAD_REQUEST,
        )