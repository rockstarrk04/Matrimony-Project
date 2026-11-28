from django.db import models
from authen.models import CustomUser
from django.core.validators import MinValueValidator, MaxValueValidator

# Create your models here.
class Interest(models.Model):
    STATUS_CHOICES = [
        ('Pending','Pending'),
        ('Accepted','Accepted'),
        ('Rejected','Rejected')
    ]

    sender = models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name ='sent_interests')
    receiver = models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name='receive_interests')
    status = models.CharField(max_length=20,choices=STATUS_CHOICES,default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        unique_together = ('sender','receiver')

    def __str__(self):
        return f"{self.sender} -> {self.receiver}({self.status})"


class BlockedUser(models.Model):
    blocker = models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name='blocked_users')
    blocked = models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name='blocked_by_users')
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        unique_together = ('blocker','blocked')

    def __str__(self):
        return f"{self.blocker.username} blocked{self.blocked.username}"


class Report(models.Model):
    REASON_CHOICES = [
        ('Fake Profile','Fake Profile'),
        ('Inappropriate Content','Inappropriate Content'),
        ('Harassment','Harassment'),
        ('Suspicious Activity','Suspicious Activity'),
        ('Other','Other',)
    ]

    STATUS_CHOICES=[
        ('Pending','Pending'),
        ('Reviewed','Reviewed'),
        ('Resolved','Resolved'),
    ]
    reporter = models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name='submitted_reports')
    reported_user = models.ForeignKey(CustomUser,on_delete=models.CASCADE,related_name='reports_received')
    reason = models.CharField(max_length=50,choices=REASON_CHOICES)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20,choices=STATUS_CHOICES,default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=('reporter', 'reported_user'),
                condition=models.Q(status='Pending'),
                name='unique_pending_profile_report',
            )
        ]

    def __str__(self):
        return f"{self.reporter} repoted {self.reported_user}"


class PartnerPreference(models.Model):
    RELIGION_CHOICES = [
            ('Hindu','Hindu'),
            ('Muslim','Muslim'),
            ('Christian','Christian'),
            ('Sikh','Sikh'),
            ('Other','Other'),
            ('Any','Any')
        ]
    MARITAL_STATUS_CHOICES = [
        ('Never Married','Never Married'), 
        ('Divorced','Divorced'), 
        ('Widowed','Widowed'),
        ('Any','Any')
    ]
    GENDER_ANY = 0
    GENDER_MALE = 1
    GENDER_FEMALE = 2
    GENDER_CHOICES = [
        (GENDER_ANY, 'Any'),
        (GENDER_MALE, 'Male'),
        (GENDER_FEMALE, 'Female'),
    ]
    user = models.OneToOneField(CustomUser,on_delete=models.CASCADE,related_name='partner_preference')
    min_age = models.PositiveIntegerField(
        default=18,
        validators=[MinValueValidator(18), MaxValueValidator(100)],
    )
    max_age = models.PositiveIntegerField(
        default=40,
        validators=[MinValueValidator(18), MaxValueValidator(100)],
    )
    preferred_gender = models.PositiveSmallIntegerField(
        choices=GENDER_CHOICES,
        default=GENDER_ANY,
    )
    religion = models.CharField(max_length=30,choices=RELIGION_CHOICES,default='Any')
    marital_status = models.CharField(max_length=30,choices=MARITAL_STATUS_CHOICES,default='Any')
    city = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Preferences of {self.user.username}"