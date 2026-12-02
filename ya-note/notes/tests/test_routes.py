"""Тесты доступности страниц."""
import pytest  # type: ignore
from django.urls import reverse  # type: ignore

pytestmark = pytest.mark.django_db

PROTECTED_URLS = ['list_url', 'success_url', 'add_url',
                  'detail_url', 'edit_url', 'delete_url']


def test_home_available_for_anonymous(client):
    """Главная страница доступна неавторизованному пользователю."""
    # Act -- запрашиваем главную страницу
    response = client.get(reverse('notes:home'))

    # Assert -- оцениваем, что страница доступна
    assert response.status_code == 200


@pytest.mark.parametrize('url_fixture', ['list_url', 'success_url', 'add_url'])
def test_auth_pages_available_for_user(client_user, url_fixture, request):
    """
    Список заметок, страница успеха и добавления заметки доступны
    авторизованному пользователю.
    """
    # Arrange -- готовим UTL для тестирования
    url = request.getfixturevalue(url_fixture)

    # Act -- запрашиваем страницу от имени авторизованного пользователя
    response = client_user.get(url)

    # Assert -- оцениваем, что страница доступна
    assert response.status_code == 200


@pytest.mark.parametrize('url_fixture',
                         ['detail_url', 'edit_url', 'delete_url'])
def test_private_pages_only_for_author(author_client, url_fixture, request):
    """Страницы заметки доступны только ее автору."""
    # Arrange -- готовим URL для тестирования
    url = request.getfixturevalue(url_fixture)

    # Act -- запрашиваем страницу от имени автора
    response = author_client.get(url)

    # Assert -- оцениваем, что страница доступна
    assert response.status_code == 200


@pytest.mark.parametrize('url_fixture',
                         ['detail_url', 'edit_url', 'delete_url'])
def test_private_pages_forbidden_for_other_user(
    not_author_client,
    url_fixture,
    request
):
    """Пользователь получает не получает доступа к страницам чужих заметок."""
    # Arrange -- формируем URL чужой заметки
    url = request.getfixturevalue(url_fixture)

    # Act -- запрашиваем страницу от имени не автора
    response = not_author_client.get(url)

    # Assert -- оцениваем, что страница не доступна пользователю
    assert response.status_code == 404


@pytest.mark.parametrize('url_fixture', PROTECTED_URLS)
def test_anonymous_redirects_to_login(client, login_url, url_fixture, request):
    """
    Неавторизованный пользователь перенаправляется на страницу входа логин
    при переходе на защищенные страницы.
    """
    # Arrange -- готовим URL страницы
    url = request.getfixturevalue(url_fixture)

    # Act -- выполняем запрос от неавторизованного пользователя
    response = client.get(url)

    # Assert -- оцениваем, что происходит переадрессация
    assert response.status_code == 302

    # Assert -- оцениваем, что пользователь перенаправляется на страницу входа
    assert response.url == f'{login_url}?next={url}'


@pytest.mark.parametrize('name',
                         ['users:signup', 'users:login', 'users:logout'])
def test_auth_pages_available_for_all(client, name):
    """Страницы регистрации, входа и выхода доступны всем."""
    # Act -- выполняем запрос к странице как неавторизованный пользователь
    response = client.get(reverse(name))

    # Assert -- оцениваем, что страница открывается / не принимает вызов
    assert response.status_code in (200, 405)
