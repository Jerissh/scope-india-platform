from django.db import models

# Create your models here.
class ContactM(models.Model):
    name=models.CharField(max_length=30)
    email=models.EmailField()
    subject=models.CharField(max_length=100)
    message=models.CharField(max_length=100)

    def __str__(self):
        return self.name

class RegisterFormM(models.Model):
    firstname=models.CharField(max_length=40)
    lastname=models.CharField(max_length=40)
    gender=models.CharField(max_length=10)
    dateofbirth=models.DateField()
    email=models.EmailField()
    phonenumber=models.CharField(max_length=15)
    country=models.CharField(max_length=30)
    state=models.CharField(max_length=30)
    city=models.CharField(max_length=30)
    hobbies=models.CharField(max_length=100)
    fileupload=models.FileField(upload_to='uploads/')
    password=models.CharField(max_length=100, null=True)
    is_verified = models.BooleanField(default=False)
    pickedcourses=models.TextField(null=True,default='')


    def __str__(self):
        return self.firstname
    