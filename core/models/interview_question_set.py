from django.db import models

class InterviewQuestionSet(models.Model):
    candidate = models.ForeignKey('candidate', on_delete=models.CASCADE, related_name='interview_question_sets')
    job_position = models.ForeignKey('jobPosition', on_delete=models.CASCADE, related_name='interview_question_sets')
    screening_result = models.ForeignKey('screeningResult', on_delete=models.CASCADE, related_name='interview_question_sets', blank=True)
    technical_questions = models.JSONField(default=list, blank=True)
    behavioral_questions = models.JSONField(default=list, blank=True)
    follow_up_questions = models.JSONField(default=list, blank=True)
    generated_at = models.DateTimeField(auto_now_add=True)


    class Meta:
        ordering = ["-generated_at"]
        db_table = "interview_question_set"

    def __str__(self) -> str:
        return f"Interview Question Set for {self.candidate.full_name} - {self.job_position.title}"