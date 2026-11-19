from django.contrib import admin

from .models import Candidate
from .models import Department
from .models import InterviewQuestionSet
from .models import JobPosition
from .models import Resume
from .models import ScreeningResult


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'phone_number', 'created_at')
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
    list_display = ('candidate', 'job_position', 'screenning_result', 'generated_at')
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

