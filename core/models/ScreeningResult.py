from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class ScreeningResult(models.Model):
    candidate = models.ForeignKey('Candidate', on_delete=models.CASCADE, related_name='screening_results')
    job_position = models.ForeignKey('JobPosition', on_delete=models.CASCADE, related_name='screening_results')
    score = models.FloatField( validators= [MinValueValidator(0.0), MaxValueValidator(100.0)] )
    strengths = models.JSONField(default=list, blank=True)
    missing_skills = models.JSONField(default=list, blank=True)
    recommendation = models.CharField(max_length=20, choices=[('proceed','Proceed'), ('hold', 'Hold'), ('reject', 'Reject')])
    summary = models.TextField(blank=True)
    raw_report = models.JSONField(default=dict, blank=True)
    generated_at = models.DateTimeField(auto_now_add=True)
    

    def __str__(self) -> str:
        return f"Screening Result for {self.candidate.full_name} - {self.job_position.title}"