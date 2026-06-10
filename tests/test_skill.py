from pathlib import Path

import main


def test_install_skill(tmp_path):
    target = main.install_skill(tmp_path)

    assert target.exists()
    assert target == tmp_path / ".agents/skills" / "gmpx" / "SKILL.md"

    content = target.read_text()
    assert "name: gmpx" in content
    assert "gmpx search" in content
