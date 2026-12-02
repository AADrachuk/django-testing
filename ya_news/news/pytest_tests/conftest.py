"""Набор фикстур для тестов приложения news."""
import pytest  # type: ignore
from django.urls import reverse  # type: ignore
from news.models import Comment, News


@pytest.fixture
def author(django_user_model):
    return django_user_model.objects.create_user(
        username='author',
        password='pass1234'
    )


@pytest.fixture
def reader(django_user_model):
    return django_user_model.objects.create_user(
        username='reader',
        password='pass1234'
    )


@pytest.fixture
def news():
    return News.objects.create(title='Заголовок', text='Текст новости')


@pytest.fixture
def comment(author, news):
    return Comment.objects.create(
        news=news,
        author=author,
        text='Хороший комментарий'
    )


@pytest.fixture
def detail_url(news):
    return reverse('news:detail', args=[news.pk])


@pytest.fixture
def author_client(client, author):
    client.force_login(author)
    return client


@pytest.fixture
def reader_client(client, reader):
    client.force_login(reader)
    return client
