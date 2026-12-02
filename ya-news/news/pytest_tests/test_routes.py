"""Тесты доступности страниц."""
import pytest  # type: ignore
from django.urls import reverse  # type: ignore

pytestmark = pytest.mark.django_db


def test_home_available_for_anonymous(client):
    """Главная страница доступна неавторизованному пользователю."""
    # Act -- запрашиваем главную страницу
    response = client.get(reverse('news:home'))

    # Assert -- главная страница возвращается с корректным статусом
    assert response.status_code == 200


def test_detail_available_for_anonymous(client, detail_url):
    """Страница новости доступна неавторизованному пользователю."""
    # Act -- запрашиваем страницу новости
    response = client.get(detail_url)

    # Assert -- страница новости возвращается с корректным статусом
    assert response.status_code == 200


@pytest.mark.parametrize('name', ['edit', 'delete'])
def test_edit_delete_available_for_author(author_client, comment, name):
    """
    Автор может открыть страницы редактирования и удаления своего комментария.
    """
    # Arrange -- готовим страницу комментария
    url = reverse(f'news:{name}', args=[comment.pk])

    # Act -- запрашиваем страницу комментария
    response = author_client.get(url)

    # Assert -- страница комментария возвращает корректный статус
    assert response.status_code == 200


@pytest.mark.parametrize('name', ['edit', 'delete'])
def test_anonymous_redirects_to_login(client, comment, name):
    """
    Неавторизованные пользователи перенаправляются на страницу входа
    при попытке отредактировать комментарий.
    """
    # Arrange -- готовим страницу комментария
    url = reverse(f'news:{name}', args=[comment.pk])

    # Act -- выполняем запрос как неавторизованный пользователь
    response = client.get(url)

    # Assert -- сервер перенаправляет пользователя
    assert response.status_code == 302

    # Assert -- проверяем, что пользователь перенаправляется на страницу входа
    assert response.url == f'{reverse("users:login")}?next={url}'


@pytest.mark.parametrize('name', ['edit', 'delete'])
def test_reader_cannot_access_foreign_comment(reader_client, comment, name):
    """
    Читатель не может редактировать или удалять чужие комментарии.
    """
    # Arrange -- готовим страницу комментария
    url = reverse(f'news:{name}', args=[comment.pk])

    # Act -- выполняем запрос как читатель
    response = reader_client.get(url)

    # Assert -- проверяем, что доступ запрещен
    assert response.status_code == 404


def test_auth_pages_available_for_anonymous(client):
    """
    Страницы регистрации, входа и выхода доступны неавторизованному
    пользователю.
    """
    # Assert -- страница регистрации доступна
    assert client.get(reverse('users:signup')).status_code == 200

    # Assert -- страница входа доступна
    assert client.get(reverse('users:login')).status_code == 200

    # Assert -- страница выхода доступна
    assert client.get(reverse('users:logout')).status_code in (200, 405)
