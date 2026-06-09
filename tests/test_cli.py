from types import SimpleNamespace
from unittest.mock import Mock

from typer.testing import CliRunner

import main

runner = CliRunner()


class FakeMessages:
    def __init__(self, result):
        self._result = result

    def list(self, **kwargs):
        return SimpleNamespace(execute=lambda: self._result)

    def get(self, **kwargs):
        return SimpleNamespace(
            execute=lambda: {
                'payload': {
                    'headers': [
                        {'name': 'Subject', 'value': 'Test Subject'},
                        {'name': 'From', 'value': 'alice@example.com'},
                        {'name': 'Date', 'value': '2026-01-01'},
                    ]
                }
            }
        )


class FakeUsers:
    def __init__(self, result):
        self._result = result

    def messages(self):
        return FakeMessages(self._result)


class FakeService:
    def __init__(self, result):
        self._result = result

    def users(self):
        return FakeUsers(self._result)


def test_list_shows_next_page_token(monkeypatch):
    monkeypatch.setattr(
        main,
        'gmail_service',
        lambda: FakeService({
            'messages': [{'id': '123'}],
            'nextPageToken': 'NEXT123',
        }),
    )

    result = runner.invoke(main.app, ['list'])

    assert result.exit_code == 0
    assert 'NEXT123' in result.stdout
    assert 'alice@example.com' in result.stdout


def test_search_shows_next_page_token(monkeypatch):
    monkeypatch.setattr(
        main,
        'gmail_service',
        lambda: FakeService({
            'messages': [{'id': '123'}],
            'nextPageToken': 'NEXT456',
        }),
    )

    result = runner.invoke(main.app, ['search', 'from:alice'])

    assert result.exit_code == 0
    assert 'NEXT456' in result.stdout


def test_auth_force_passes_force_flag(monkeypatch):
    mock = Mock()
    monkeypatch.setattr(main, 'get_credentials', mock)

    result = runner.invoke(main.app, ['auth', '--force'])

    assert result.exit_code == 0
    mock.assert_called_once()
    assert mock.call_args.kwargs['force_auth'] is True
