"""Набор фикстур для тестов приложения notes."""
import pytest  # type: ignore
from django.urls import reverse  # type: ignore
from django.test import Client  # type: ignore
from notes.models import Note

SLUG = 'zametka'


@pytest.fixture
def author(django_user_model):
    """Автор заметки."""
    return django_user_model.objects.create(username='Автор')


@pytest.fixture
def not_author(django_user_model):
    """Другой залогиненный пользователь (не автор)."""
    return django_user_model.objects.create(username='Не автор')


@pytest.fixture
def author_client(author):
    """Клиент от имени автора."""
    client = Client()
    client.force_login(author)
    return client


@pytest.fixture
def not_author_client(not_author):
    """Клиент от имени другого пользователя."""
    client = Client()
    client.force_login(not_author)
    return client


@pytest.fixture
def client_user(django_user_model):
    """Клиент от имени произвольного залогиненного пользователя."""
    user = django_user_model.objects.create(username='Пользователь')
    client = Client()
    client.force_login(user)
    return client


@pytest.fixture
def note(author):
    """Заметка, созданная автором."""
    return Note.objects.create(
        title='Заголовок',
        text='Текст заметки',
        slug=SLUG,
        author=author,
    )


@pytest.fixture
def slug():
    return SLUG


@pytest.fixture
def form_data():
    """Данные формы для заметки."""
    return {
        'title': 'Новая заметка',
        'text': 'Новый текст',
        'slug': 'zametka-new',
    }


@pytest.fixture
def add_url():
    """URL страницы добавления заметки."""
    return reverse('notes:add')


@pytest.fixture
def list_url():
    return reverse('notes:list')


@pytest.fixture
def success_url():
    """URL страницы со списком заметок."""
    return reverse('notes:success')


@pytest.fixture
def detail_url(note):
    """URL добавленной заметки."""
    return reverse('notes:detail', args=[note.slug])


@pytest.fixture
def edit_url(note):
    """URL страницы отдельной заметки."""
    return reverse('notes:edit', args=[note.slug])


@pytest.fixture
def delete_url(note):
    """URL страницы удаления заметки."""
    return reverse('notes:delete', args=[note.slug])


@pytest.fixture
def login_url():
    """URL страницы входа в учётную запись."""
    return reverse('users:login')
