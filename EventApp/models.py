from django.db import models
from django.contrib.auth.models import User
import qrcode
from io import BytesIO
from django.core.files import File
import uuid

# Create your models here.

class Profile(models.Model):
    role_choice= (
        ('organizer', 'Organizer'),
        ('participant', 'Participant'),
        ('volunteer', 'Volunteer')
    )
    user= models.OneToOneField(User, on_delete=models.CASCADE)
    role= models.CharField(max_length=20, choices=role_choice)

    def __str__(self):
        return self.user.username
    
class Event(models.Model):
    organizer= models.ForeignKey(User, on_delete=models.CASCADE)
    title= models.CharField(max_length=200)
    description= models.TextField()
    date= models.DateField()
    time= models.TimeField()
    venue= models.CharField(max_length=200)
    capacity= models.IntegerField()
    category= models.CharField(max_length=100)

    def __str__(self):
        return self.title
    
class Registration(models.Model):
    participant= models.ForeignKey(User, on_delete=models.CASCADE)
    event= models.ForeignKey(Event, on_delete=models.CASCADE)
    registered_at= models.DateTimeField(auto_now_add=True)
    qr_code= models.ImageField(upload_to= "qr_codes/", blank=True)
    attendance= models.BooleanField(default=False)
    is_attended= models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if not self.qr_code:
            qr_data= f"User:{self.participant.username}, Event:{self.event.title}"
            qr_img= qrcode.make(qr_data)
            buffer= BytesIO()
            qr_img.save(buffer, format= "PNG")
            file_name= f"{self.participant.username}_{self.event.id}.png"
            self.qr_code.save(file_name, File(buffer), save=False)
            super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.participant.username} - {self.event.title}"
    
class Notification(models.Model):
    user= models.ForeignKey(User, on_delete=models.CASCADE)
    event= models.ForeignKey(Event, on_delete=models.CASCADE)
    message= models.TextField()
    is_read= models.BooleanField(default=False)
    created_at= models.DateTimeField(auto_now_add= True)

    def __str__(self):
        return f"{self.user.username} - {self.event.title}"