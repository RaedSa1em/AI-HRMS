from django.db import models

class InterviewSession(models.Model):

    class Status(models.TextChoices):
        INVITED = "invited", "Invited"
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETED = "completed", "Completed"
        EVALUATED = "evaluated", "Evaluated"
        CANCELLED = "cancelled", "Cancelled"

    candidate = models.ForeignKey('candidate', on_delete=models.CASCADE, related_name='interview_sessions')
    job_position = models.ForeignKey('jobPosition', on_delete=models.CASCADE, related_name='interview_sessions')
    question_set = models.ForeignKey('interviewQuestionSet', on_delete=models.CASCADE, related_name='interview_sessions')
    screening_result = models.ForeignKey('screeningResult', on_delete=models.SET_NULL, related_name='interview_sessions', null=True, blank=True)
    questions = models.JSONField(default=list)
    current_index = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20,choices=Status.choices,default=Status.INVITED)
    candidate_number = models.CharField(max_length=30)
    hr_number = models.CharField(max_length=30, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "interview_sessions"
        ordering = ["-created_at"]

    @property
    def total_questions(self) -> int:
        return len(self.questions) if isinstance(self.questions, list) else 0

    def __str__(self) -> str:
        return f"InterviewSession #{self.pk} - {self.candidate} ({self.get_status_display()})"