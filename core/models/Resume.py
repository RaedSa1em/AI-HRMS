from django.db import models


class Resume(models.Model):
    candidate = models.ForeignKey('candidate', on_delete=models.CASCADE, related_name='resumes')
    file = models.FileField(upload_to='resumes/')
    uploaded_at = models.DateTimeField(auto_now_add=True)


    class Meta:
        ordering = ["-uploaded_at"]
        db_table = "resume"
        
    def __str__(self) -> str:
        return f"Resume of {self.candidate.full_name}"