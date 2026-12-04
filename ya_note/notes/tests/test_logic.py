"""Тесты логики работы приложения."""
from http import HTTPStatus

from pytils.translit import slugify  # type: ignore

from notes.models import Note
from tests.base import (  # type: ignore
    AuthorClientTestCase,
    BaseNoteTestCase,
    NotAuthorClientTestCase,
)

NEW_NOTE_TEXT = 'Скорректированная заметка'
NEW_NOTE_TITLE = 'Новая заметка'


class NoteLogicTestCase(AuthorClientTestCase):
    """Базовый класс логики."""

    def setUp(self):
        super().setUp()
        # создаем новый словарь для теста
        self.form_data = {
            'title': 'Новая заметка',
            'text': 'Новый текст',
            'slug': 'zametka-new',
        }


class TestCreateNote(NoteLogicTestCase):
    """Создание заметки."""

    def test_user_can_create_note(self):
        """Авторизованный пользователь может создать заметку."""
        # Arrange -- считаем количество заметок до создания
        notes_count_before = Note.objects.count()

        # Act -- публикуем заметку от автора
        response = self.client.post(self.add_url, data=self.form_data)

        # Assert -- оцениваем, что заметка создана с нужными полями
        self.assertEqual(response.status_code, HTTPStatus.FOUND)
        self.assertEqual(Note.objects.count(), notes_count_before + 1)
        created = Note.objects.get(slug=self.form_data['slug'])
        self.assertEqual(created.title, self.form_data['title'])
        self.assertEqual(created.text, self.form_data['text'])


class TestAnonymousCreateNote(BaseNoteTestCase):
    """Попытка создания заметки анонимом."""

    def test_anonymous_cannot_create_note(self):
        """Неавторизованный пользователь не может создать заметку."""
        # Arrange -- считаем количество заметок до теста
        notes_count_before = Note.objects.count()
        form_data = {
            'title': 'Новая заметка',
            'text': 'Новый текст',
            'slug': 'zametka-new',
        }

        # Act -- отправляем форму от неавторизованного пользователя
        response = self.client.post(self.add_url, data=form_data)

        # Assert -- оцениваем, что заметка не создана
        self.assertEqual(response.status_code, HTTPStatus.FOUND)
        self.assertEqual(Note.objects.count(), notes_count_before)


class TestDuplicateSlug(NoteLogicTestCase):
    """Дубликаты slug."""

    def test_duplicate_slug_not_allowed(self):
        """Нельзя создать две заметки с одинаковым slug."""
        # Arrange -- готовим форму с занятым slug
        self.form_data['slug'] = self.note.slug

        # Act -- отправляем форму с повторяющимся slug
        response = self.client.post(self.add_url, data=self.form_data)

        # Assert -- оцениваем, что форма вернулась с ошибкой без новой заметки
        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertIn('slug', response.context['form'].errors)
        self.assertEqual(Note.objects.count(), 1)


class TestSlugGeneration(NoteLogicTestCase):
    """Автогенерация slug."""

    def test_slug_is_generated_automatically(self):
        """Slug формируется автоматически, если не заполнен в форме."""
        # Arrange -- готовим пустой slug и текстовый заголовок
        self.form_data['slug'] = ''
        self.form_data['title'] = NEW_NOTE_TITLE
        expected_slug = slugify(self.form_data['title'])

        # Act -- публикуем заметку
        response = self.client.post(self.add_url, data=self.form_data)

        # Assert -- оцениваем, что slug сгенерирован автоматически
        self.assertIn(response.status_code,
                      (HTTPStatus.OK, HTTPStatus.FOUND))
        created = Note.objects.get(title=self.form_data['title'])
        self.assertEqual(created.slug, expected_slug)


class TestEditOwnNote(NoteLogicTestCase):
    """Редактирование своей заметки."""

    def test_author_can_edit_own_note(self):
        """Автор может редактировать свою заметку."""
        # Arrange -- готовим скорректированный текст
        self.form_data['text'] = NEW_NOTE_TEXT

        # Act -- отправляем форму редактирования
        response = self.client.post(self.edit_url, data=self.form_data)

        # Assert -- оцениваем, что заметка отредактирована
        self.assertIn(response.status_code,
                      (HTTPStatus.OK, HTTPStatus.FOUND))
        self.note.refresh_from_db()
        self.assertEqual(self.note.text, self.form_data['text'])


class TestDeleteOwnNote(NoteLogicTestCase):
    """Удаление своей заметки."""

    def test_author_can_delete_own_note(self):
        """Автор может удалить свою заметку."""
        # Act -- отправляем запрос на удаление
        response = self.client.post(self.delete_url)

        # Assert -- оцениваем, что заметка удалена
        self.assertIn(response.status_code,
                      (HTTPStatus.OK, HTTPStatus.FOUND))
        self.assertFalse(Note.objects.filter(pk=self.note.pk).exists())


class TestNotAuthorCannotEdit(NotAuthorClientTestCase):
    """Попытки редактирования чужой заметки."""

    def test_not_author_cannot_edit_foreign_note(self):
        """Другой пользователь не может редактировать чужую заметку."""
        # Arrange -- готовим исходные данные чужой заметки
        new_data = {'title': 'Взлом', 'text': 'Чужой текст', 'slug': 'chuzhoy'}
        original = {'title': self.note.title, 'text': self.note.text}

        # Act -- отправляем запрос на редактирование чужой заметки
        response = self.client.post(self.edit_url, data=new_data)

        # Assert -- оцениваем, что заметка не изменилась
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, original['title'])
        self.assertEqual(self.note.text, original['text'])


class TestNotAuthorCannotDelete(NotAuthorClientTestCase):
    """Попытки удаления чужой заметки."""

    def test_not_author_cannot_delete_foreign_note(self):
        """Пользователь не может удалить чужую заметку."""
        # Act -- отправляем запрос на удаление чужой заметки
        response = self.client.post(self.delete_url)

        # Assert -- оцениваем, что заметка не удалена
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
        self.assertTrue(Note.objects.filter(pk=self.note.pk).exists())
