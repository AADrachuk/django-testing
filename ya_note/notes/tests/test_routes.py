"""Тесты доступности страниц."""
from http import HTTPStatus

from django.urls import reverse  # type: ignore

from notes.tests.base import (  # type: ignore
    AuthorClientTestCase,
    BaseNoteTestCase,
    NotAuthorClientTestCase,
)

AUTH_PAGES = ['users:signup', 'users:login', 'users:logout']
PUBLIC_PAGES = ['list_url', 'success_url', 'add_url']
PRIVATE_PAGES = ['detail_url', 'edit_url', 'delete_url']
PROTECTED_PAGES = PUBLIC_PAGES + PRIVATE_PAGES


class TestHome(BaseNoteTestCase):
    """Главная страница."""

    def test_home_available_for_anonymous(self):
        """Главная страница доступна неавторизованному пользователю."""
        response = self.client.get(self.home_url)
        self.assertEqual(response.status_code, HTTPStatus.OK)


class TestPagesForAuthenticatedUser(AuthorClientTestCase):
    """Страницы, доступные любому авторизованному пользователю."""

    def test_auth_pages_available_for_user(self):
        """Страницы списка, создания и успешного ответа доступны."""
        for url_name in PUBLIC_PAGES:
            with self.subTest(page=url_name):
                url = getattr(self, url_name)
                response = self.author_client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)


class TestPrivatePagesForAuthor(AuthorClientTestCase):
    """Закрытые страницы доступны автору."""

    def test_private_pages_only_for_author(self):
        """Страницы заметки доступны только ее автору."""
        for url_name in PRIVATE_PAGES:
            with self.subTest(page=url_name):
                url = getattr(self, url_name)
                response = self.author_client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)


class TestPrivatePagesForOtherUser(NotAuthorClientTestCase):
    """Закрытые страницы недоступны чужому пользователю."""

    def test_private_pages_forbidden_for_other_user(self):
        """Пользователь не получает доступа к страницам чужих заметок."""
        for url_name in PRIVATE_PAGES:
            with self.subTest(page=url_name):
                url = getattr(self, url_name)
                response = self.not_author_client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)


class TestAnonymousRedirectsToLogin(BaseNoteTestCase):
    """Анонимный пользователь перенаправляется на страницу входа."""

    def test_anonymous_redirects_to_login(self):
        """Защищенные страницы перенаправляют на страницу входа."""
        for url_name in PROTECTED_PAGES:
            with self.subTest(page=url_name):
                url = getattr(self, url_name)
                response = self.client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.FOUND)
                self.assertEqual(
                    response.url,
                    f'{self.login_url}?next={url}',
                )


class TestAuthPages(BaseNoteTestCase):
    """Страницы аутентификации."""

    def test_auth_pages_available_for_all(self):
        """Регистрация, вход и выход открываются всем."""
        for name in ('users:signup', 'users:login'):
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_logout_rejects_get(self):
        """Регистрация, вход и выход не принимают GET."""
        response = self.client.get(reverse('users:logout'))
        self.assertEqual(response.status_code, HTTPStatus.METHOD_NOT_ALLOWED)
