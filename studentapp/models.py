from django.db import models

class StudentM(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=100)
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class CourseM(models.Model):
    name=models.CharField(max_length=70)
    duration=models.CharField(max_length=50)
    fee=models.DecimalField(max_digits=10,decimal_places=2)
    description=models.TextField()

    def __str__(self):
        return self.name
