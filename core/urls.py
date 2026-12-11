from django.urls import path
from .views import create_department
from .views import create_job_position
from .views import create_candidate
from .views import upload_resume
from .views import screening_result_detail
from .views import interview_question_set_detail
from .views import TwilioWhatsAppWebhookView
from .views import send_interview
from .views import interview_session_detail
from .views import record_answer
from .views import evaluate_interview

urlpatterns = [
    path('departments/', create_department, name='department-create'),
    path('job-positions/', create_job_position, name='job-position-create'),
    path('candidates/', create_candidate, name='create-candidate'),
    path('resumes/upload/', upload_resume, name='resume-upload'),
    path('screening-results/<int:pk>/', screening_result_detail, name='screening-result-detail'),
    path('interview-questions/<int:pk>/', interview_question_set_detail, name='interview-question-set-detail'),
    path('whatsapp/webhook/', TwilioWhatsAppWebhookView.as_view(), name='whatsapp-webhook'),
    path('interviews/send/', send_interview, name='send-interview'),
    path('interviews/<int:pk>/', interview_session_detail, name='interview-session-detail'),
    path('interviews/<int:pk>/reply/', record_answer, name='record-interview-answer'),
    path('interviews/<int:pk>/evaluate/', evaluate_interview, name='evaluate-interview'),

    ]