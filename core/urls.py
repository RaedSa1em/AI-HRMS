from django.urls import path
from .views import DepartmentAPIView
from .views import CreateJobPositionAPIView
from .views import CreateCandidateAPIView
from .views import UploadResumeAPIView
from .views import ScreeningResultDetailAPIView
from .views import InterviewQuestionSetDetailAPIView

urlpatterns = [
    path('departments/', DepartmentAPIView.as_view(), name='department-create'),
    path('job-positions/', CreateJobPositionAPIView.as_view(), name='job-position-create'),
    path('candidates/', CreateCandidateAPIView.as_view(), name='candidate-create'),
    path('resumes/upload/', UploadResumeAPIView.as_view(), name='resume-upload'),
    path('screening-results/<int:pk>/', ScreeningResultDetailAPIView.as_view(), name='screening-result-detail'),
    path('interview-questions/<int:pk>/', InterviewQuestionSetDetailAPIView.as_view(), name='interview-question-set-detail'),
    
    ]