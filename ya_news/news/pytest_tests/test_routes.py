"""Тесты доступности страниц."""
from http import HTTPStatus

import pytest  # type: ignore

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize(
    'url_fixture, parametrized_client, expected_status',
    [
        ('edit_url', 'client', HTTPStatus.FOUND),
        ('delete_url', 'client', HTTPStatus.FOUND),
        ('edit_url', 'reader_client', HTTPStatus.NOT_FOUND),
        ('delete_url', 'reader_client', HTTPStatus.NOT_FOUND),
        ('signup_url', 'client', HTTPStatus.OK),
        ('login_url', 'client', HTTPStatus.OK),
        ('logout_url', 'client', HTTPStatus.METHOD_NOT_ALLOWED),
    ],
)
def test_comment_pages_availability(
    url_fixture,
    parametrized_client,
    expected_status,
    request
):
    """Страницы комментария доступных для разных типов пользователей."""
    # Arrange -- берем URL и клиент из фикстур
    url = request.getfixturevalue(url_fixture)
    client = request.getfixturevalue(parametrized_client)

    # Act -- выполняем запрос
    response = client.get(url)

    # Assert -- оцениваем, что статус соответствует ожидаемому
    assert response.status_code == expected_status


def test_anonymous_redirects_to_login(client, edit_url, login_url):
    """Неавторизованный пользователь попадает на страницу входа."""
    response = client.get(edit_url)
    assert response.url == f'{login_url}?next={edit_url}'
