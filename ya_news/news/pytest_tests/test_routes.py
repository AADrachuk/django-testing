"""Тесты доступности страниц."""
import pytest  # type: ignore
from http import HTTPStatus

pytestmark = pytest.mark.django_db


def test_home_available_for_anonymous(client, home_url):
    """Главная страница доступна неавторизованному пользователю."""
    # Act -- запрашиваем главную страницу
    response = client.get(home_url)

    # Assert -- главная страница возвращается с корректным статусом
    assert response.status_code == HTTPStatus.OK


def test_detail_available_for_anonymous(client, detail_url):
    """Страница новости доступна неавторизованному пользователю."""
    # Act -- запрашиваем страницу новости
    response = client.get(detail_url)

    # Assert -- страница новости возвращается с корректным статусом
    assert response.status_code == HTTPStatus.OK


@pytest.mark.parametrize(
    'url_fixture, parametrized_client, expected_status',
    [
        ('edit_url', 'client', HTTPStatus.FOUND),
        ('delete_url', 'client', HTTPStatus.FOUND),
        ('edit_url', 'reader_client', HTTPStatus.NOT_FOUND),
        ('delete_url', 'reader_client', HTTPStatus.NOT_FOUND),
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


@pytest.mark.parametrize(
    'url_fixture, expected_status',
    [
        ('signup_url', HTTPStatus.OK),
        ('login_url', HTTPStatus.OK),
        ('logout_url', HTTPStatus.METHOD_NOT_ALLOWED),
    ],
)
def test_auth_pages_available_for_anonymous(
    url_fixture,
    expected_status,
    request,
    client
):
    """Страницы аутентификации отвечают ожидаемым статусом."""
    # Arrange -- готовим URL
    url = request.getfixturevalue(url_fixture)

    # Act -- запрашиваем страницу как неавторизованный пользователь
    response = client.get(url)

    # Assert -- статус соответствует ожидаемому
    assert response.status_code == expected_status
