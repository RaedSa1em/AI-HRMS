from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from ..models import Resume
from ..serializers import ResumeSerializer


class UploadResumeAPIView(APIView):
    def post(self, request):
        serializer = ResumeSerializer(data=request.data)

        # I added a def in ResumeSerializer that check the files type...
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