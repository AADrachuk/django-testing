"""Тесты отображения списка заметок."""
from notes.forms import NoteForm  # type: ignore
from notes.tests.base import (  # type: ignore
    AuthorClientTestCase,
    NotAuthorClientTestCase,
)


class TestNoteInList(AuthorClientTestCase):
    """Список заметок от имени автора."""

    def test_note_in_object_list(self):
        """Заметка автора передается в общий список заметок."""
        # Act -- запрашиваем список заметок
        response = self.author_client.get(self.list_url)

        # Assert -- заметка есть в списке
        object_list = response.context['object_list']
        self.assertIn(self.note, object_list)


class TestOtherUsersNotesNotInList(NotAuthorClientTestCase):
    """Список заметок от имени другого пользователя."""

    def test_other_users_notes_not_in_list(self):
        """В список не попадают чужие заметки."""
        # Act -- запрашиваем список заметок
        response = self.not_author_client.get(self.list_url)

        # Assert -- заметки автора нет в списке
        object_list = response.context['object_list']
        self.assertNotIn(self.note, object_list)


class TestFormOnAddPage(AuthorClientTestCase):
    """Страница создания заметки."""

    def test_form_on_add_page(self):
        """Форма передаётся на страницу создания заметки."""
        # Act -- запрашиваем страницу добавления заметки
        response = self.author_client.get(self.add_url)

        # Assert -- форма добавлена на страницу
        self.assertIn('form', response.context)

        # Assert -- форма правильного типа
        self.assertIsInstance(response.context['form'], NoteForm)


class TestFormOnEditPage(AuthorClientTestCase):
    """Страница редактирования заметки."""

    def test_form_on_edit_page(self):
        """Форма передаётся на страницу редактирования заметки."""
        # Act -- запрашиваем страницу редактирования заметки
        response = self.author_client.get(self.edit_url)

        # Assert -- форма добавлена на страницу
        self.assertIn('form', response.context)

        # Assert -- форма правильного типа
        self.assertIsInstance(response.context['form'], NoteForm)
