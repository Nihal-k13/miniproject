from django.db import models
from django.contrib.auth.models import User



class Member(models.Model):
    username=models.CharField(max_length=100)
    email=models.EmailField

class Customer(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    city = models.CharField(max_length=50)
    mobile = models.IntegerField(default=0)
    pincode = models.IntegerField()
    state = models.CharField(max_length=100)
    def __str__(self):
        return self.name









    


