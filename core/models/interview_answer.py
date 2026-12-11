from django.db import models

class InterviewAnswer(models.Model):
    session = models.ForeignKey('interviewSession', on_delete=models.CASCADE, related_name='answers')
    question_index = models.PositiveIntegerField()
    question_category = models.CharField(max_length=30)
    question_text = models.TextField()
    answer_text = models.TextField()
    answered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "interview_answers"
        ordering = ["question_index"]
        unique_together = ("session", "question_index")

    def __str__(self) -> str:
        return f"Answer #{self.pk} - Session #{self.session_id} (Q{self.question_index})"
        
