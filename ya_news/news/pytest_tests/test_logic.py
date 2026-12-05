"""Тесты логики работы приложения."""
from http import HTTPStatus

import pytest  # type: ignore

from conftest import TEST_COMMENT_TEXT, SUCCESS_TEXT  # type: ignore
from news.forms import BAD_WORDS, WARNING
from news.models import Comment

pytestmark = pytest.mark.django_db


def test_anonymous_cannot_post_comment(
        client,
        detail_url,
        anonymous_redirect_url
):
    """Анонимный пользователь не может отправить комментарий."""
    # Arrange -- готовим исходное состояние
    before = Comment.objects.count()

    # Act -- выполняем действие
    response = client.post(detail_url, {'text': 'Обычный текст'})

    # Assert -- проверяем последствия
    assert response.status_code == HTTPStatus.FOUND
    assert response.url == anonymous_redirect_url
    assert Comment.objects.count() == before


def test_user_can_post_comment(author_client, detail_url, author, news):
    """Авторизованный пользователь может публиковать комментарии."""
    # Arrange -- очищаем базу данных, чтобы комментарий был единственным
    Comment.objects.all().delete()

    # Act -- публикуем комментарий
    response = author_client.post(detail_url, {'text': TEST_COMMENT_TEXT})

    # Assert -- редирект на страницу новости с якорем
    assert response.status_code == HTTPStatus.FOUND
    assert response.url == f'{detail_url}#comments'

    # Assert -- оцениваем, что в БД один комментарий
    assert Comment.objects.count() == 1

    # Assert -- оцениваем, что комментарий создан
    new_comment = Comment.objects.get()

    # Assert -- оцениваем, что значения полей соответствуют ожиданиям
    assert new_comment.text == TEST_COMMENT_TEXT
    assert new_comment.author == author
    assert new_comment.news == news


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


def test_author_can_edit_own_comment(
        author_client,
        comment,
        edit_url,
        detail_url
):
    """Автор комментария может его редактировать."""
    # Act -- отправляем обновленный комментарий
    response = author_client.post(edit_url, {'text': SUCCESS_TEXT})

    # Assert -- получен статус редиректа
    assert response.status_code == HTTPStatus.FOUND

    # Assert -- редирект ведет на страницу новости
    assert response.url.startswith(detail_url)

    # Assert -- оцениваем, что комментарий изменен
    db_comment = Comment.objects.get(pk=comment.pk)
    assert db_comment.text == SUCCESS_TEXT

    # Assert -- оцениваем,что автор и новость не изменились
    assert db_comment.author == comment.author
    assert db_comment.news == comment.news


def test_author_can_delete_own_comment(
        author_client,
        comment,
        delete_url,
        detail_url
):
    """Автор комментария может его удалить."""
    # Act -- удаляем комментарий
    response = author_client.post(delete_url)

    # Assert -- комментарий удален
    assert not Comment.objects.filter(pk=comment.pk).exists()

    # Assert -- получен корректный статус
    assert response.status_code == HTTPStatus.FOUND

    # Assert -- редирект ведет на страницу новости
    assert response.url.startswith(detail_url)


@pytest.mark.parametrize(
    'url_fixture',
    ['edit_url', 'delete_url'],
)
def test_user_cannot_edit_foreign_comment(
    reader_client,
    comment,
    url_fixture,
    request
):
    """Читатель не может редактировать и удалять чужие комментарии."""
    # Arrange -- готовим URL
    url = request.getfixturevalue(url_fixture)

    # Act -- пытаемся выполнить действие от читателя
    response = reader_client.post(url, {'text': SUCCESS_TEXT})

    # Assert -- сервер вернул 404
    assert response.status_code == HTTPStatus.NOT_FOUND

    # Assert -- комментарий существует в базе данных
    assert Comment.objects.filter(pk=comment.pk).exists()

    # Assert -- проверяем, что комментарий не изменился
    db_comment = Comment.objects.get(pk=comment.pk)
    assert db_comment.text == comment.text
    assert db_comment.author == comment.author
    assert db_comment.news == comment.news
