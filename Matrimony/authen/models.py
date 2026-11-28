from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from datetime import date
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator


def validate_age(value):
    today = date.today()
    if value > today:
        raise ValidationError("Date of birth cannot be in the future.")
    age = today.year - value.year
    if (today.month, today.day) < (value.month, value.day):
        age -= 1
    if age < 18:
        raise ValidationError("You must be at least 18 years old to register.")
    
class CustomUser(AbstractUser):
    age = models.PositiveIntegerField(null=True, blank=True)
    phone_number = models.CharField(
        max_length=15,
        blank=True,
        default="",
        validators=[
            RegexValidator(
                regex=r"^\+?[0-9]{7,15}$",
                message="Enter a valid phone number containing 7 to 15 digits.",
            ),
        ],
    )
    date_of_birth = models.DateField(null=True, blank=True, validators=[validate_age])
    GENDER_MALE = 1
    GENDER_FEMALE = 2
    GENDER_CHOICES = (
        (GENDER_MALE, "Male"),
        (GENDER_FEMALE, "Female"),
    )
    gender = models.PositiveIntegerField(
        null=True,
        blank=True,
        choices=GENDER_CHOICES,
    )


class ProImage(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='proimagemodel',
    )
    Proimage = models.ImageField(upload_to='profile/', default='image.png')








