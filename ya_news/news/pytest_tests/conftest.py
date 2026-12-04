"""Набор фикстур для тестов приложения news."""
import datetime  # type: ignore

from django.test import Client  # type: ignore
from django.urls import reverse  # type: ignore
from django.utils import timezone  # type: ignore
import pytest  # type: ignore

from django.conf import settings  # type: ignore
from news.models import Comment, News


TEST_COMMENT_TEXT = 'Комментарий опубликован'
SUCCESS_TEXT = 'Действие выполнено'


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
def author_client(author):
    client = Client()
    client.force_login(author)
    return client


@pytest.fixture
def reader_client(reader):
    client = Client()
    client.force_login(reader)
    return client


@pytest.fixture
def home_url():
    return reverse('news:home')


@pytest.fixture
def edit_url(comment):
    return reverse('news:edit', args=[comment.pk])


@pytest.fixture
def delete_url(comment):
    return reverse('news:delete', args=[comment.pk])


@pytest.fixture
def login_url():
    return reverse('users:login')


@pytest.fixture
def signup_url():
    return reverse('users:signup')


@pytest.fixture
def logout_url():
    return reverse('users:logout')


@pytest.fixture
def news_list():
    count = settings.NEWS_COUNT_ON_HOME_PAGE + 1
    return [
        News.objects.create(
            title=f'Новость {index + 1}',
            text=f'Текст новости {index + 1}',
            date=timezone.now() - datetime.timedelta(days=index),
        )
        for index in range(count)
    ]


@pytest.fixture
def comments(news, author):
    base = timezone.now() - datetime.timedelta(minutes=6)
    comments_list = []
    for i in range(3):
        comment = Comment.objects.create(
            news=news,
            author=author,
            text=f'Комментарий {i}',
        )
        Comment.objects.filter(pk=comment.pk).update(
            created=base + datetime.timedelta(minutes=i * 2),
        )
        comments_list.append(comment)
    return comments_list


@pytest.fixture
def anonymous_redirect_url(login_url, detail_url):
    return f'{login_url}?next={detail_url}'


@pytest.fixture
def comment_url(request, comment):
    return reverse(f'news:{request.param}', args=[comment.pk])
