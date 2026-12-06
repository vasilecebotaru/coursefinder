from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()

VALID_PASSWORD = 'S3cure-pass-987'


class LoginViewTests(TestCase):
    def test_login_page_renders(self):
        response = self.client.get(reverse('login'))

        self.assertEqual(response.status_code, 200)

    def test_login_with_valid_credentials_redirects_to_login_redirect_url(self):
        User.objects.create_user(username='alice', password=VALID_PASSWORD)

        response = self.client.post(
            reverse('login'),
            {'username': 'alice', 'password': VALID_PASSWORD},
        )

        self.assertRedirects(
            response,
            settings.LOGIN_REDIRECT_URL,
            fetch_redirect_response=False,
        )
        self.assertIn('_auth_user_id', self.client.session)

    def test_login_with_wrong_password_stays_anonymous(self):
        User.objects.create_user(username='alice', password=VALID_PASSWORD)

        response = self.client.post(
            reverse('login'),
            {'username': 'alice', 'password': 'wrong-password'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)


class RegisterViewTests(TestCase):
    def test_register_page_renders(self):
        response = self.client.get(reverse('register'))

        self.assertEqual(response.status_code, 200)

    def test_valid_registration_creates_user_logs_in_and_redirects(self):
        response = self.client.post(
            reverse('register'),
            {
                'username': 'newuser',
                'password1': VALID_PASSWORD,
                'password2': VALID_PASSWORD,
            },
        )

        self.assertRedirects(response, reverse('courses_list'))
        self.assertTrue(User.objects.filter(username='newuser').exists())
        self.assertIn('_auth_user_id', self.client.session)

    def test_invalid_registration_with_mismatched_passwords_creates_no_user(self):
        response = self.client.post(
            reverse('register'),
            {
                'username': 'newuser',
                'password1': VALID_PASSWORD,
                'password2': 'Different-pass-123',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='newuser').exists())
        self.assertNotIn('_auth_user_id', self.client.session)


class LogoutViewTests(TestCase):
    def test_logout_via_post_logs_user_out(self):
        User.objects.create_user(username='alice', password=VALID_PASSWORD)
        self.client.login(username='alice', password=VALID_PASSWORD)

        response = self.client.post(reverse('logout'))

        self.assertRedirects(
            response,
            settings.LOGOUT_REDIRECT_URL,
            fetch_redirect_response=False,
        )
        self.assertNotIn('_auth_user_id', self.client.session)
