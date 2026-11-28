from django.test import TestCase
from django.urls import reverse
from django.test import Client

from authen.models import CustomUser, ProImage
from userinformation.models import MatrimonialProfile
from connections.models import BlockedUser


class ProfileVisibilityTests(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username='viewer',
            password='test-password',
        )
        self.hidden_user = CustomUser.objects.create_user(
            username='hidden',
            password='test-password',
        )
        self.hidden_profile = MatrimonialProfile.objects.create(
            user=self.hidden_user,
            religion='Hindu',
            marital_status='Never Married',
            education='Graduate',
            occupation='Engineer',
            city='Chennai',
            state='Tamil Nadu',
            is_active=False,
        )
        self.client.login(username='viewer', password='test-password')

    def test_hidden_profile_is_not_in_browse_results(self):
        response = self.client.get(reverse('browse_profiles'))

        self.assertNotContains(response, self.hidden_profile.city)
        self.assertNotIn(self.hidden_profile, response.context['profiles'])

    def test_hidden_profile_detail_returns_404(self):
        response = self.client.get(
            reverse('profile_deetail', args=[self.hidden_profile.id])
        )

        self.assertEqual(response.status_code, 404)


class ProfileVisibilityCsrfTests(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username='csrf-user',
            password='test-password',
        )
        ProImage.objects.create(user=self.user)
        MatrimonialProfile.objects.create(
            user=self.user,
            religion='Hindu',
            marital_status='Never Married',
            education='Graduate',
            occupation='Engineer',
            city='Chennai',
            state='Tamil Nadu',
            is_active=True,
        )

    def test_profile_toggle_accepts_matching_csrf_token(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        profile_page = client.get(reverse('profile'), HTTP_HOST='127.0.0.1')
        self.assertEqual(profile_page.status_code, 200)
        csrf_token = profile_page.cookies['csrftoken'].value

        toggle_response = client.post(
            reverse('toggle_profile_visibility'),
            {
                'action': 'deactivate',
                'csrfmiddlewaretoken': csrf_token,
            },
            HTTP_HOST='127.0.0.1',
        )

        self.assertEqual(toggle_response.status_code, 302)


class ReverseBlockTests(TestCase):
    def setUp(self):
        self.viewer = CustomUser.objects.create_user(
            username='reverse-viewer',
            password='test-password',
        )
        self.blocking_member = CustomUser.objects.create_user(
            username='blocking-member',
            password='test-password',
        )
        MatrimonialProfile.objects.create(
            user=self.blocking_member,
            religion='Hindu',
            marital_status='Never Married',
            education='Graduate',
            occupation='Engineer',
            city='Chennai',
            state='Tamil Nadu',
        )
        BlockedUser.objects.create(
            blocker=self.blocking_member,
            blocked=self.viewer,
        )
        self.client.login(username='reverse-viewer', password='test-password')

    def test_profile_is_hidden_from_member_who_was_blocked(self):
        response = self.client.get(reverse('browse_profiles'))
        self.assertNotIn(
            self.blocking_member,
            [profile.user for profile in response.context['profiles']],
        )
