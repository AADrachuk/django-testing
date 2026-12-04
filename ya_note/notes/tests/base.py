"""Базовые классы для тестов приложения notes."""
from django.contrib.auth import get_user_model  # type: ignore
from django.test import TestCase  # type: ignore
from django.urls import reverse  # type: ignore

from notes.models import Note  # type: ignore

SLUG = 'zametka'


class BaseNoteTestCase(TestCase):
    """Базовый класс тестов."""

    @classmethod
    def setUpTestData(cls):
        """Создаем общие для всех тестов данные класса."""
        User = get_user_model()
        cls.author = User.objects.create(username='Автор')
        cls.not_author = User.objects.create(username='Неавтор')

        cls.note = Note.objects.create(
            title='Заголовок',
            text='Текст заметки',
            slug=SLUG,
            author=cls.author,
        )

        cls.home_url = reverse('notes:home')
        cls.add_url = reverse('notes:add')
        cls.list_url = reverse('notes:list')
        cls.success_url = reverse('notes:success')
        cls.login_url = reverse('users:login')
        cls.detail_url = reverse('notes:detail', args=[SLUG])
        cls.edit_url = reverse('notes:edit', args=[SLUG])
        cls.delete_url = reverse('notes:delete', args=[SLUG])


class AuthorClientTestCase(BaseNoteTestCase):
    """Тесты от имени автора."""

    def setUp(self):
        """Каждый тест стартует залогиненным автором."""
        self.client.force_login(self.author)


class NotAuthorClientTestCase(BaseNoteTestCase):
    """Тесты от имени другого пользователя."""

    def setUp(self):
        """Каждый тест стартует залогиненным неавтором."""
        self.client.force_login(self.not_author)
