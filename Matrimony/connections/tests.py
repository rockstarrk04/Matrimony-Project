from django.test import TestCase
from django.urls import reverse
from authen.models import CustomUser
from .models import BlockedUser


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
