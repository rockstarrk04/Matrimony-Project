from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from django.urls import reverse
from datetime import date, timedelta

from .models import validate_age, ProImage
from .forms import RegisterForm, UserUpdateForm


class ValidateAgeTests(TestCase):
    def test_rejects_future_date(self):
        with self.assertRaisesMessage(ValidationError, "Date of birth cannot be in the future"):
            validate_age(date.today() + timedelta(days=1))

    def test_rejects_user_under_18(self):
        under_18 = date.today().replace(year=date.today().year - 17)
        with self.assertRaisesMessage(ValidationError, "You must be at least 18 years old"):
            validate_age(under_18)

    def test_accepts_adult(self):
        adult = date.today().replace(year=date.today().year - 18)
        validate_age(adult)


class CustomUserTests(TestCase):
    def test_registration_fields_are_optional(self):
        user = get_user_model().objects.create_user(
            username="new_user",
            password="SecurePassword123!",
        )

        self.assertEqual(user.phone_number, "")
        self.assertIsNone(user.age)
        self.assertIsNone(user.gender)

    def test_registration_form_includes_custom_fields(self):
        form = RegisterForm()

        for field_name in (
            "phone_number",
            "date_of_birth",
            "gender",
            "age",
        ):
            self.assertIn(field_name, form.fields)

    def test_profile_update_form_includes_custom_fields(self):
        form = UserUpdateForm()

        for field_name in (
            "phone_number",
            "date_of_birth",
            "gender",
            "age",
        ):
            self.assertIn(field_name, form.fields)

    def test_phone_number_rejects_invalid_value(self):
        form = RegisterForm(
            data={
                'username': 'invalid-phone',
                'password1': 'SecurePassword123!',
                'password2': 'SecurePassword123!',
                'phone_number': 'abc',
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn('phone_number', form.errors)


class AuthenticationGuardTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username='guard-user',
            password='SecurePassword123!',
        )
        ProImage.objects.create(user=self.user)

    def test_mutation_pages_require_login(self):
        url_names = (
            'update_password',
            'update_profile',
            'create_profile',
            'updateprofile',
        )
        for url_name in url_names:
            with self.subTest(url_name=url_name):
                response = self.client.get(reverse(url_name))
                self.assertEqual(response.status_code, 302)
                self.assertIn(reverse('login'), response.url)
