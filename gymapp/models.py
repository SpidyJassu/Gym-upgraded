from django.db import models

from django.contrib.auth.models import AbstractUser

from django.utils import timezone
from django.conf import settings 

class User(AbstractUser):

    ROLE_CHOICES = [
        ('MEMBER', 'Member'),
        ('ADMIN', 'Admin'),
    ]
    role = models.CharField(max_length=50, choices=ROLE_CHOICES, default='MEMBER')

    def __str__(self):
        return f"{self.username} ({self.role})"
    
class MembershipPlan(models.Model):
    name = models.CharField(max_length=100)
    fee = models.DecimalField(max_digits=10, decimal_places=2)
    duration = models.PositiveBigIntegerField()
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.name} - {self.duration} months- ${self.fee}"
    
class Trainer(models.Model):
    name = models.CharField(max_length=100)
    specialization = models.CharField(max_length=100)
    mobile = models.CharField(max_length=10)

    def __str__(self):
        return f"{self.name} - {self.specialization} - {self.mobile}"

class MemberProfile(models.Model):
    GENDER_CHOICES = [
        ('MALE', 'Male'),
        ('FEMALE', 'Female'),
        ('OTHER', 'Other'),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL,
            on_delete=models.CASCADE,
            related_name='member_profile')
    full_name = models.CharField(max_length=100)
    mobile = models.CharField(max_length=10)
    age = models.PositiveIntegerField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, null=True, blank=True)
    address = models.TextField(blank=True)
    height = models.FloatField(null=True, blank=True) 
    weight = models.FloatField(null=True, blank=True) 
    target_weight = models.FloatField(null=True, blank=True) 
    join_date = models.DateField(default=timezone.now)
    trainer = models.ForeignKey(
        Trainer,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='members'
    )
    membership_plan = models.ForeignKey(
        MembershipPlan,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='members')
    membership_start= models.DateField(null=True, blank=True)
    membership_end = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.full_name} - {self.user.username}"
    
class Payment(models.Model):
    PAYMENT_MODE_CHOICES = [
        ('ONLINE', 'Online'),
        ('CASH', 'Cash'),
     ]
    
    PAYMENT_STATUS_CHOICES = [
        ('PAID', 'Paid'),
        ('PENDING', 'Pending'),
    ]
    member = models.ForeignKey(
        MemberProfile,
        on_delete=models.CASCADE,
        related_name='payments'
        )
    plan = models.ForeignKey(
        MembershipPlan,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='payments'
        )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateField(default=timezone.now)
    mode = models.CharField(max_length=10, choices=PAYMENT_MODE_CHOICES)
    status = models.CharField(max_length=10, choices=PAYMENT_STATUS_CHOICES)
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.member.full_name} - {self.plan.name} - ${self.amount}"
    
class Attendance(models.Model):
    member = models.ForeignKey(
        MemberProfile,
        on_delete=models.CASCADE,
        related_name='attendances'
        )
    date = models.DateField(default=timezone.now)
    time_in = models.TimeField(null=True, blank=True)

    class Meta:
        unique_together = ('member', 'date')

    def __str__(self):
        return f"{self.member.full_name} - {self.date} - {self.time_in}"
    
class WeightHistory(models.Model):
    member = models.ForeignKey(MemberProfile, on_delete=models.CASCADE)
    date = models.DateField()
    weight = models.FloatField()

    def __str__(self):
        return f"{self.member.full_name} - {self.weight}kg"