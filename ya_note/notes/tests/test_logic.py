"""Тесты логики работы приложения."""
from http import HTTPStatus

from pytils.translit import slugify  # type: ignore

from notes.models import Note
from notes.tests.base import (  # type: ignore
    AuthorClientTestCase,
    BaseNoteTestCase,
    NotAuthorClientTestCase,
)

NEW_NOTE_TEXT = 'Скорректированная заметка'
NEW_NOTE_TITLE = 'Новая заметка'

FORM_DATA = {
    'title': 'Новая заметка',
    'text': 'Новый текст',
    'slug': 'zametka-new',
}


class NoteLogicTestCase(AuthorClientTestCase):
    """Базовый класс логики."""

    def setUp(self):
        # создаем новый словарь для теста
        self.form_data = dict(FORM_DATA)


class TestCreateNote(NoteLogicTestCase):
    """Создание заметки."""

    def test_user_can_create_note(self):
        """Авторизованный пользователь может создать заметку."""
        # Arrange -- чистим базу от заметки из setUpTestData
        Note.objects.all().delete()
        notes_count_before = Note.objects.count()

        # Act -- публикуем заметку от автора
        response = self.author_client.post(self.add_url, data=self.form_data)

        # Assert -- оцениваем, что в БД только 1 заметка
        self.assertEqual(response.status_code, HTTPStatus.FOUND)
        self.assertEqual(Note.objects.count(), notes_count_before + 1)

        # Assert -- оцениваем, что в БД только 1 заметка
        created = Note.objects.get()
        self.assertEqual(created.title, self.form_data['title'])
        self.assertEqual(created.text, self.form_data['text'])
        self.assertEqual(created.slug, self.form_data['slug'])
        self.assertEqual(created.author, self.author)


class TestAnonymousCreateNote(BaseNoteTestCase):
    """Попытка создания заметки анонимом."""

    def test_anonymous_cannot_create_note(self):
        """Неавторизованный пользователь не может создать заметку."""
        # Arrange -- считаем количество заметок до теста
        notes_count_before = Note.objects.count()

        # Act -- отправляем форму от неавторизованного пользователя
        response = self.client.post(self.add_url, data=FORM_DATA)

        # Assert -- оцениваем, что заметка не создана
        self.assertEqual(response.status_code, HTTPStatus.FOUND)
        self.assertEqual(Note.objects.count(), notes_count_before)


class TestDuplicateSlug(NoteLogicTestCase):
    """Дубликаты slug."""

    def test_duplicate_slug_not_allowed(self):
        """Нельзя создать две заметки с одинаковым slug."""
        # Arrange -- готовим форму с занятым slug
        self.form_data['slug'] = self.note.slug
        notes_count_before = Note.objects.count()

        # Act -- отправляем форму с повторяющимся slug
        response = self.author_client.post(self.add_url, data=self.form_data)

        # Assert -- оцениваем, что форма вернулась с ошибкой без новой заметки
        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertEqual(Note.objects.count(), notes_count_before)
        self.assertIn('slug', response.context['form'].errors)


class TestSlugGeneration(NoteLogicTestCase):
    """Автогенерация slug."""

    def test_slug_is_generated_automatically(self):
        """Slug формируется автоматически, если не заполнен в форме."""
        # Arrange -- готовим пустой slug и текстовый заголовок
        Note.objects.all().delete()
        self.form_data['slug'] = ''
        self.form_data['title'] = NEW_NOTE_TITLE
        expected_slug = slugify(self.form_data['title'])

        # Act -- публикуем заметку
        response = self.author_client.post(self.add_url, data=self.form_data)

        # Assert -- оцениваем, что slug сгенерирован автоматически
        self.assertEqual(response.status_code, HTTPStatus.FOUND)
        created = Note.objects.get()
        self.assertEqual(created.slug, expected_slug)


class TestEditOwnNote(NoteLogicTestCase):
    """Редактирование своей заметки."""

    def test_author_can_edit_own_note(self):
        """Автор может редактировать свою заметку."""
        # Arrange -- готовим скорректированный текст
        self.form_data['text'] = NEW_NOTE_TEXT

        # Act -- отправляем форму редактирования
        response = self.author_client.post(self.edit_url, data=self.form_data)

        # Assert -- оцениваем, что заметка отредактирована
        self.assertEqual(response.status_code, HTTPStatus.FOUND)
        note_after = Note.objects.get(pk=self.note.pk)
        self.assertEqual(note_after.title, self.form_data['title'])
        self.assertEqual(note_after.text, self.form_data['text'])
        self.assertEqual(note_after.slug, self.form_data['slug'])
        self.assertEqual(note_after.author, self.author)


class TestDeleteOwnNote(NoteLogicTestCase):
    """Удаление своей заметки."""

    def test_author_can_delete_own_note(self):
        """Автор может удалить свою заметку."""
        # Act -- отправляем запрос на удаление
        response = self.author_client.post(self.delete_url)

        # Assert -- оцениваем, что заметка удалена
        self.assertEqual(response.status_code, HTTPStatus.FOUND)
        self.assertFalse(Note.objects.filter(pk=self.note.pk).exists())


class TestNotAuthorCannotEdit(NotAuthorClientTestCase):
    """Попытки редактирования чужой заметки."""

    def test_not_author_cannot_edit_foreign_note(self):
        """Другой пользователь не может редактировать чужую заметку."""
        # Arrange -- готовим исходные данные чужой заметки
        new_data = {'title': 'Взлом', 'text': 'Чужой текст', 'slug': 'chuzhoy'}

        # Act -- отправляем запрос на редактирование чужой заметки
        response = self.not_author_client.post(self.edit_url, data=new_data)

        # Assert -- оцениваем, что заметка не изменилась
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
        note_after = Note.objects.get(pk=self.note.pk)
        self.assertEqual(note_after.title, self.note.title)
        self.assertEqual(note_after.text, self.note.text)
        self.assertEqual(note_after.slug, self.note.slug)
        self.assertEqual(note_after.author, self.note.author)


class TestNotAuthorCannotDelete(NotAuthorClientTestCase):
    """Попытки удаления чужой заметки."""

    def test_not_author_cannot_delete_foreign_note(self):
        """Пользователь не может удалить чужую заметку."""
        # Act -- отправляем запрос на удаление чужой заметки
        response = self.not_author_client.post(self.delete_url)

        # Assert -- оцениваем, что заметка не удалена
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
        self.assertTrue(Note.objects.filter(pk=self.note.pk).exists())
