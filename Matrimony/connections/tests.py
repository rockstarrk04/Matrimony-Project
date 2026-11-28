from django.test import TestCase
from django.urls import reverse
from datetime import date
from authen.models import CustomUser
from userinformation.models import MatrimonialProfile
from .models import BlockedUser, Interest, PartnerPreference


class BlockedUserPageTests(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username='member',
            password='test-password',
        )
        self.blocked_user = CustomUser.objects.create_user(
            username='hidden-member',
            password='test-password',
        )
        self.block = BlockedUser.objects.create(
            blocker=self.user,
            blocked=self.blocked_user,
        )
        self.client.login(username='member', password='test-password')

    def test_unblock_message_is_shown_on_blocked_profiles_page_only(self):
        response = self.client.post(
            reverse('unblock_user', args=[self.block.id]),
            follow=True,
        )

        self.assertRedirects(response, reverse('blocked_users'))
        self.assertContains(response, 'User unblocked successfully.')
        self.assertContains(response, 'Blocked profiles')

        browse_response = self.client.get(reverse('browse_profiles'))
        self.assertNotContains(browse_response, 'User unblocked successfully.')


class InterestAndMatchingTests(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username='matching-user',
            password='test-password',
            gender=CustomUser.GENDER_MALE,
            date_of_birth=date.today().replace(year=date.today().year - 30),
        )
        self.female = CustomUser.objects.create_user(
            username='female-user',
            password='test-password',
            gender=CustomUser.GENDER_FEMALE,
            date_of_birth=date.today().replace(year=date.today().year - 28),
        )
        MatrimonialProfile.objects.create(
            user=self.female,
            religion='Hindu',
            marital_status='Never Married',
            education='Graduate',
            occupation='Engineer',
            city='Chennai',
            state='Tamil Nadu',
        )
        PartnerPreference.objects.create(
            user=self.user,
            preferred_gender=PartnerPreference.GENDER_FEMALE,
        )
        self.client.login(username='matching-user', password='test-password')

    def test_partner_preference_filters_by_integer_gender(self):
        response = self.client.get(reverse('matches'))
        profiles = list(response.context['profiles'])
        self.assertEqual([profile.user for profile in profiles], [self.female])

    def test_repeated_interest_requests_create_one_record(self):
        profile = MatrimonialProfile.objects.get(user=self.female)
        url = reverse('send_interest', args=[profile.id])

        first = self.client.post(url)
        second = self.client.post(url)

        self.assertEqual(first.status_code, 302)
        self.assertEqual(second.status_code, 302)
        self.assertEqual(
            Interest.objects.filter(
                sender=self.user,
                receiver=self.female,
            ).count(),
            1,
        )
