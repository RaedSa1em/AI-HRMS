from django.contrib import admin

from .models import Candidate
from .models import Department
from .models import InterviewQuestionSet
from .models import JobPosition
from .models import Resume
from .models import ScreeningResult
from .models import InterviewSession
from .models import InterviewAnswer
from .models import AnswerEvaluation

@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'phone', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('full_name', 'email')
    ordering = ('-created_at',)

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name',)
    ordering = ('name',)

@admin.register(InterviewQuestionSet)
class InterviewQuestionSetAdmin(admin.ModelAdmin):
    list_display = ('candidate', 'job_position', 'screening_result', 'generated_at')
    list_filter = ('job_position','generated_at',)
    search_fields = ('candidate__full_name','candidate__email','job_position__title',)
    ordering = ('-generated_at',)

@admin.register(JobPosition)
class JobPositionAdmin(admin.ModelAdmin):
    list_display = ('title', 'department', 'created_at')
    list_filter = ('department','created_at',)
    search_fields = ('title','department__name',)
    ordering = ('-created_at',)


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ('candidate', 'file', 'uploaded_at')
    list_filter = ('uploaded_at',)
    search_fields = ('candidate__full_name','candidate__email',)
    ordering = ('-uploaded_at',)

@admin.register(ScreeningResult)
class ScreeningResultAdmin(admin.ModelAdmin):
    list_display = ('candidate', 'job_position', 'score', 'recommendation', 'generated_at')
    list_filter = ('job_position','recommendation','generated_at',)
    search_fields = ('candidate__full_name','candidate__email','job_position__title',)
    ordering = ('-generated_at',)

@admin.register(InterviewSession)
class InterviewSessionAdmin(admin.ModelAdmin):
    list_display = ("id", "candidate", "job_position", "status", "current_index", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("candidate__full_name", "candidate__email", "job_position__title")
    ordering = ("-created_at",)


@admin.register(InterviewAnswer)
class InterviewAnswerAdmin(admin.ModelAdmin):
    list_display = ("id", "session", "question_index", "question_category", "answered_at")
    list_filter = ("question_category", "answered_at")
    search_fields = ("question_text", "answer_text", "session__candidate__full_name")
    ordering = ("session", "question_index")


@admin.register(AnswerEvaluation)
class AnswerEvaluationAdmin(admin.ModelAdmin):
    list_display = ("id","session","interview_score","final_score","final_recommendation","generated_at",)
    list_filter = ("final_recommendation", "generated_at")
    search_fields = ("summary",)
    ordering = ("-generated_at",)