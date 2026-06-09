
import pytest
import main


def test_missing_credentials_file_has_helpful_error(monkeypatch, tmp_path):
    config_dir = tmp_path / 'config'
    config_dir.mkdir(mode=0o700)

    monkeypatch.setattr(main, 'CONFIG_DIR', config_dir)
    monkeypatch.setattr(main, 'DEFAULT_CREDENTIALS_FILE', config_dir / 'credentials.json')

    with pytest.raises(Exception) as exc:
        main.get_credentials(force_auth=True)

    assert 'Provide a credentials file using one of' in str(exc.value)
