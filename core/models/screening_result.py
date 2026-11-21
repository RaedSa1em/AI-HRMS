from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class ScreeningResult(models.Model):

    class Recommendation(models.TextChoices):
        PROCEED = "proceed", "Proceed"
        HOLD = "hold", "Hold"
        REJECT = "reject", "Reject"

    candidate = models.ForeignKey('candidate', on_delete=models.CASCADE, related_name='screening_results')
    job_position = models.ForeignKey('jobPosition', on_delete=models.CASCADE, related_name='screening_results')
    score = models.FloatField( validators= [MinValueValidator(0.0), MaxValueValidator(100.0)] )
    strengths = models.JSONField(default=list, blank=True)
    missing_skills = models.JSONField(default=list, blank=True)
    recommendation = models.CharField( max_length=20, choices=Recommendation.choices)
    summary = models.TextField(blank=True)
    raw_report = models.JSONField(default=dict, blank=True)
    generated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-generated_at"]
        db_table = "screening_result"

    def __str__(self) -> str:
        return f"Screening Result for {self.candidate.full_name} - {self.job_position.title}"