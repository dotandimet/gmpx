
import pytest
import typer
import main


def test_ensure_secure_file_accepts_0600(tmp_path):
    path = tmp_path / 'token.json'
    path.write_text('{}')
    path.chmod(0o600)

    main.ensure_secure_file(path)


def test_ensure_secure_file_rejects_non_0600(tmp_path):
    path = tmp_path / 'token.json'
    path.write_text('{}')
    path.chmod(0o644)

    with pytest.raises(typer.Exit):
        main.ensure_secure_file(path)


def test_ensure_config_dir_accepts_0700(tmp_path, monkeypatch):
    config_dir = tmp_path / 'config'
    config_dir.mkdir(mode=0o700)

    monkeypatch.setattr(main, 'CONFIG_DIR', config_dir)
    main.ensure_config_dir()


def test_ensure_config_dir_rejects_non_0700(tmp_path, monkeypatch):
    config_dir = tmp_path / 'config'
    config_dir.mkdir(mode=0o755)

    monkeypatch.setattr(main, 'CONFIG_DIR', config_dir)

    with pytest.raises(typer.Exit):
        main.ensure_config_dir()


def test_ensure_config_dir_creates_directory(tmp_path, monkeypatch):
    config_dir = tmp_path / 'config'

    monkeypatch.setattr(main, 'CONFIG_DIR', config_dir)
    main.ensure_config_dir()

    assert config_dir.exists()
    assert oct(config_dir.stat().st_mode & 0o777) == '0o700'
