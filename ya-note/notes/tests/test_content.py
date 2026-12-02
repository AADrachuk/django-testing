""""Тесты отображения списка заметок."""
import pytest  # type: ignore

pytestmark = pytest.mark.django_db


def test_note_in_object_list(author_client, list_url, note):
    """Заметка автора передается на в общий список заметок."""
    # Act -- запрашиваем список заметок
    response = author_client.get(list_url)

    # Assert -- оцениваем, что заметка есть в списке
    object_list = response.context['object_list']
    assert note in object_list


def test_other_users_notes_not_in_list(
        not_author_client,
        note,
        list_url):
    """В список автора заметок не попадают чужие заметки."""
    # Act -- запрашиваем список заметок
    response = not_author_client.get(list_url)

    # Assert -- оцениваем, заметки автора нет в списке
    object_list = response.context['object_list']
    assert note not in object_list


def test_form_on_add_page(author_client, add_url):
    """Форма передается на страницу создания заметки."""
    # Act -- запрашиваем страницу добавления заметки
    response = author_client.get(add_url)

    # Assert -- оцениваем, что форма добавлена на страницу
    assert 'form' in response.context


def test_form_on_edit_page(author_client, edit_url):
    """Форма передается на страницу редактирования заметки."""
    # Act -- запрашиваем страницу добавления заметки
    response = author_client.get(edit_url)

    # Assert -- оцениваем, что форма добавлена на страницу
    assert 'form' in response.context
