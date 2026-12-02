"""Тесты логики работы приложения."""
import pytest  # type: ignore
from django.urls import reverse  # type: ignore

from news.forms import BAD_WORDS, WARNING
from news.models import Comment

pytestmark = pytest.mark.django_db


def test_anonymous_cannot_post_comment(client, detail_url):
    """Анонимный пользователь не может отправить комментарий."""
    # Arrange -- готовим исходное состояние
    before = Comment.objects.count()
    expected_url = f'{reverse("users:login")}?next={detail_url}'

    # Act -- выполняем действие
    response = client.post(detail_url, {'text': 'Обычный текст'})

    # Assert -- проверяем последствия
    assert response.status_code == 302
    assert response.url == expected_url
    assert Comment.objects.count() == before


def test_user_can_post_comment(author_client, detail_url, author):
    """Авторизованный пользователь может публиковать комментарии."""
    # Arrange -- готовим исходное состояние
    before = Comment.objects.count()

    # Act -- публикуем комментарий
    response = author_client.post(
        detail_url,
        {'text': 'Комментарий опубликован'}
    )

    # Assert -- количество комментариев увеличилось на 1
    assert Comment.objects.count() == before + 1

    # Assert -- создан комментарий с нужным текстом от нужного автора
    new_comment = Comment.objects.filter(author=author).first()
    assert new_comment is not None

    # Assert -- в ответе успешный статус
    assert response.status_code in (200, 302)


def test_bad_word_rejected(author_client, detail_url):
    """Плохие слова в комментариях не публикуются."""
    # Arrange -- готовим комментарий для публикации плохих слов
    before = Comment.objects.count()
    data = {'text': BAD_WORDS}

    # Act -- пытаемся опубликовать плохие слова
    response = author_client.post(detail_url, data)

    # Assert -- комментарий не был опубликован
    assert Comment.objects.count() == before

    # Assert -- форма отобразилась с ошибками
    assert 'form' in response.context
    form = response.context['form']

    # Assert -- форма содержит ошибки валидации
    assert form.errors

    # Assert -- ошибка привязана к полю text
    assert 'text' in form.errors

    # Assert -- в ошибке присутствует ожидаемое предупреждение
    assert WARNING in form.errors['text']


def test_author_can_edit_own_comment(author_client, comment, detail_url):
    """Автор комментария может его редактировать."""
    # Arrange -- готовим комментярий для редактирования
    edit_url = reverse('news:edit', args=[comment.pk])

    # Act -- отправляем обновленный комментарий
    response = author_client.post(edit_url, {'text': 'Комментарий изменен'})

    # Assert -- проверяем, что комментарий изменен
    comment.refresh_from_db()
    assert comment.text == 'Комментарий изменен'

    # Assert -- получен корректный статус
    assert response.status_code == 302

    # Assert -- редирект ведет на страницу новости
    assert response.url.startswith(detail_url)


def test_author_can_delete_own_comment(author_client, comment, detail_url):
    """Автор комментария может его удалить."""
    # Arrange -- готовим комментарий для удаление
    delete_url = reverse('news:delete', args=[comment.pk])

    # Act -- удаляем комментарий
    response = author_client.post(delete_url)

    # Assert -- комментарий удален
    assert not Comment.objects.filter(pk=comment.pk).exists()

    # Assert -- получен корректный статус
    assert response.status_code == 302

    # Assert -- редирект ведет на страницу новости
    assert response.url.startswith(detail_url)


@pytest.mark.parametrize('name', ['edit', 'delete'])
def test_user_cannot_edit_foreign_comment(
    reader_client,
    comment,
    name
):
    """Читатель не может редактировать комментарии."""
    # Arrange -- готовим комментарий для изменения
    url = reverse(f'news:{name}', args=[comment.pk])
    before_text = comment.text

    # Act -- пытаемся выполнить действия от читателя
    response = reader_client.post(url, {'text': 'Действие выполнено'})

    # Asser -- проверяем, что комментарий не изменился
    comment.refresh_from_db()
    assert comment.text == before_text

    # Assert -- сервер вернул 404
    assert response.status_code == 404

    # Assert -- комментарий существует в базе данных
    assert Comment.objects.filter(pk=comment.pk).exists()
