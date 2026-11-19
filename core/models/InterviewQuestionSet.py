from django.db import models

class InterviewQuestionSet(models.Model):
    candidate = models.ForeignKey('Candidate', on_delete=models.CASCADE, related_name='interview_question_sets')
    job_position = models.ForeignKey('JobPosition', on_delete=models.CASCADE, related_name='interview_question_sets')
    screenning_result = models.ForeignKey('ScreeningResult', on_delete=models.CASCADE, related_name='interview_question_sets', blank=True, null=True)
    tecnical_questions = models.JSONField(default=list, blank=True)
    behavioral_questions = models.JSONField(default=list, blank=True)
    follow_up_questions = models.JSONField(default=list, blank=True)
    generated_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Interview Question Set for {self.candidate.full_name} - {self.job_position.title}"