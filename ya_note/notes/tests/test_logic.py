"""Тесты логики работы приложения."""
import pytest  # type: ignore
from pytils.translit import slugify  # type: ignore

from notes.models import Note

pytestmark = pytest.mark.django_db


def test_user_can_create_note(author_client, form_data, add_url):
    """Авторизованный пользователь может создать заметку."""
    # Arrange -- считаем количество заметок до создания новой заметки
    notes_count_before = Note.objects.count()

    # Act -- публикуем заметку от автора
    response = author_client.post(add_url, data=form_data)

    # Assert -- оцениваем, что заметка создана
    assert response.status_code == 302
    assert Note.objects.count() == notes_count_before + 1
    created = Note.objects.get(slug=form_data['slug'])
    assert created.title == form_data['title']
    assert created.text == form_data['text']


def test_anonymous_cannot_create_note(client, form_data, add_url):
    """Неавторизованный пользователь не может создать заметку."""
    # Arrange -- считаем количество заметок до создания новой заметки
    notes_count_before = Note.objects.count()

    # Act -- публикуем заметку от неавторизованного пользователя
    response = client.post(add_url, data=form_data)

    # Assert -- оцениваем, что заметка не создана
    assert response.status_code == 302
    assert Note.objects.count() == notes_count_before


def test_duplicate_slug_not_allowed(author_client, form_data, note, add_url):
    """Нельзя создать две заметки с одинаковым slug."""
    # Arrange -- готовим форму с занятым slug
    form_data['slug'] = note.slug

    # Act -- отправляем форму с повторяющимся slug
    response = author_client.post(add_url, data=form_data)

    # Assert -- оцениваем, что заметка не создана
    assert response.status_code == 200
    assert 'slug' in response.context['form'].errors
    assert Note.objects.count() == 1


def test_slug_is_generated_automatically(author_client, form_data, add_url):
    """Slug формируется автоматически, если slug не заполнен в форме."""
    # Arrange -- убираем slug из формы и берем только текстовый заголовок
    form_data['slug'] = ''
    form_data['title'] = 'Осенние заметки'
    expected_slug = slugify(form_data['title'])

    # Act -- публикуем заметку
    response = author_client.post(add_url, data=form_data)

    # Assert -- оцениваем, что slug сгенерирован автоматически
    assert response.status_code in (200, 302)
    created = Note.objects.get(title=form_data['title'])
    assert created.slug == expected_slug


def test_author_can_edit_own_note(author_client, note, form_data, edit_url):
    """Автор может редактировать свою заметку."""
    # Arrange -- готовим форму
    form_data['text'] = 'Скорректированная заметка'

    # Act -- отправляем форму редактирования
    response = author_client.post(edit_url, data=form_data)

    # Assert -- оцениваем, что заметка отредаетирована
    assert response.status_code in (200, 302)
    note.refresh_from_db()
    assert note.text == form_data['text']


def test_author_can_delete_own_note(author_client, delete_url, note):
    """Автор может удалить свою заметку."""
    # Act -- отправляем запрос на удаление заметки
    response = author_client.post(delete_url)

    # Assert -- оцениваем, что заметка удалена
    assert response.status_code in (200, 302)
    assert not Note.objects.filter(pk=note.pk).exists()


@pytest.mark.parametrize('url_fixture, new_data', [
    ('edit_url', {'title': 'Взлом', 'text': 'Чужой текст', 'slug': 'chuzhoy'}),
])
def test_not_author_cannot_edit_foreign_note(not_author_client, note,
                                             url_fixture, new_data, request):
    """Другой пользователь не может редактировать чужую заметку."""
    # Arrange -- готовим URL и исходные данные чужой заметки
    url = request.getfixturevalue(url_fixture)
    original = {'title': note.title, 'text': note.text}

    # Act -- отправляем запрос на редактирование чужой заметки
    response = not_author_client.post(url, data=new_data)

    # Assert -- оцениваем, что заметка не изменилась
    assert response.status_code == 404
    note.refresh_from_db()
    assert note.title == original['title']
    assert note.text == original['text']


def test_not_author_cannot_delete_foreign_note(
        not_author_client,
        delete_url,
        note):
    """Пользователь не может удалить чужую заметку."""
    # Act -- отправляем запрос на удаление чужой заметки
    response = not_author_client.post(delete_url)

    # Assert -- оцениваем, что заметка не удалена
    assert response.status_code == 404
    assert Note.objects.filter(pk=note.pk).exists()
