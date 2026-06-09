from unittest.mock import Mock

import main


class FakeCreds:
    valid = False
    expired = True
    refresh_token = 'refresh'

    def refresh(self, request):
        pass

    def to_json(self):
        return '{}'


def test_refresh_rewrites_token_with_secure_permissions(tmp_path, monkeypatch):
    config_dir = tmp_path / 'config'
    config_dir.mkdir(mode=0o700)

    token_file = config_dir / 'token.json'
    token_file.write_text('{}')
    token_file.chmod(0o600)

    monkeypatch.setattr(main, 'CONFIG_DIR', config_dir)
    monkeypatch.setattr(main, 'TOKEN_FILE', token_file)
    monkeypatch.setattr(main.Credentials, 'from_authorized_user_file', lambda *a, **k: FakeCreds())

    secure_check = Mock()
    monkeypatch.setattr(main, 'ensure_secure_file', secure_check)

    main.get_credentials()

    assert secure_check.called
