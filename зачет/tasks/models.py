from django.db import models


class Calculation(models.Model):
    task_type = models.CharField(max_length=100)
    title = models.CharField(max_length=200)
    input_data = models.TextField()
    result = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
