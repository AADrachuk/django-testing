""""Тесты отображения списка новостей и комментариев."""
import datetime
import pytest  # type: ignore
from django.urls import reverse  # type: ignore
from django.utils import timezone  # type: ignore
from news.models import Comment, News

pytestmark = pytest.mark.django_db


def make_news(index, days_offset=0):
    """
    Создаем новость с заголовками и датой, смещнной на количество дней,
    указанных в days_offset.
    """
    return News.objects.create(
        title=f'Новость {index}',
        text=f'Текст новости {index}',
        date=datetime.date.today() - datetime.timedelta(days=days_offset),
    )


def test_no_more_than_10_news_on_home(client):
    """На главной странице отображается не более 10 новостей."""
    # Arrange -- циклом создаем список с 15 новостями
    for i in range(15):
        make_news(i, days_offset=i)

    # Act -- делаем запрос к главной странице
    response = client.get(reverse('news:home'))

    # Assert -- оцениваем что на главной не более 10 новостей
    object_list = response.context['object_list']
    assert len(object_list) <= 10


def test_news_sorted_newest_first(client):
    """Новости на главной страницы отсортированы от новых к старым."""
    # Arrange -- циклом готовим список новостей с разными датами
    dates = [10, 2, 5, 1, 7]
    for i, offset in enumerate(dates):
        make_news(i, days_offset=offset)

    # Act -- запрашиваем главную страницу
    response = client.get(reverse('news:home'))

    # Assert -- оцениваем, что новости на отсортированы корректно
    object_list = response.context['object_list']
    dates_on_page = [item.date for item in object_list]
    assert dates_on_page == sorted(dates_on_page, reverse=True)


def test_comments_chronological_order(client, news, author):
    """Комментарии на странице новости отображаются от старых к новым."""
    # Arrange -- готовим перечень из 3 комментариев с разницей в 2 минуты
    comments = []
    for i in range(3):
        comments.append(Comment.objects.create(
            news=news,
            author=author,
            text=f'Комментарий {i}')
        )

    base = timezone.now() - datetime.timedelta(minutes=2)
    for i, comment in enumerate(comments):
        Comment.objects.filter(pk=comment.pk).update(
            created=base + datetime.timedelta(minutes=i)
        )

    # Act -- выполняем запрос к новости и списку комментариев
    response = client.get(reverse('news:detail', args=[news.pk]))

    comments_ctx = (
        response.context.get('comment_list')
        or response.context.get('comments')
        or []
    )

    # Assert -- оцениваем, что комментарии корректно отсортированы
    created_values = [comment.created for comment in comments_ctx]
    assert created_values == sorted(created_values)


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

    # Assert -- форма доступна пользователю
    assert 'form' in response.context
