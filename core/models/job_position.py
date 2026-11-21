from django.db import models

class JobPosition(models.Model):
    department = models.ForeignKey('department', on_delete=models.PROTECT, related_name='job_positions')
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    # List of required skills for the job position (I used JSONField to store a list of skills)
    required_skills = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        db_table = "job_position"

    def __str__(self) -> str:
        return self.title