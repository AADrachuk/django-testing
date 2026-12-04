"""Тесты отображения списка новостей и комментариев."""
import pytest  # type: ignore
from django.conf import settings  # type: ignore

from news.forms import CommentForm

pytestmark = pytest.mark.django_db


def test_no_more_than_news_count_on_home(client, news_list, home_url):
    """На главной странице столько новостей, сколько в настройках."""
    # Act -- делаем запрос к главной странице
    response = client.get(home_url)

    # Assert -- новостей ровно столько, сколько разрешает срез в настройках
    object_list = response.context['object_list']
    assert object_list.count() == settings.NEWS_COUNT_ON_HOME_PAGE


def test_news_sorted_newest_first(client, news_list, home_url):
    """Новости на главной странице отсортированы от новых к старым."""
    # Act -- запрашиваем главную страницу
    response = client.get(home_url)

    # Assert -- новости идут от новых к старым
    object_list = response.context['object_list']
    dates_on_page = [item.date for item in object_list]
    assert dates_on_page == sorted(dates_on_page, reverse=True)


def test_comments_chronological_order(client, comments, detail_url):
    """Комментарии на странице новости отображаются от старых к новым."""
    # Act -- выполняем запрос к странице новости
    response = client.get(detail_url)

    # Assert -- комментарии идут от старых к новым
    page_comments = list(response.context['news'].comment_set.all())
    dates = [comment.created for comment in page_comments]
    assert dates == sorted(dates)


def test_comment_form_not_available_for_anonymous(client, detail_url):
    """Форма комментариев недоступна неавторизованному пользователю."""
    # Act -- запрашиваем форму как неавторизованный пользователь
    response = client.get(detail_url)

    # Assert -- форма не доступна пользователю
    assert 'form' not in response.context


def test_comment_form_available_for_user(author_client, detail_url):
    """Форма комментария доступна авторизованному пользователью."""
    # Act -- запрашиваем форму как авторизованный пользователь
    response = author_client.get(detail_url)

    # Assert -- оцениваем, что нет ошибки KeyError
    assert 'form' in response.context

    # Assert -- форма комментария доступна пользователю
    assert isinstance(response.context['form'], CommentForm)
