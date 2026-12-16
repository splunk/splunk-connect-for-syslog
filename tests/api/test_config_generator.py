import os
from pathlib import Path
import subprocess
import sys

import pytest


@pytest.fixture
def generator_env(tmp_path):
    config_dir = tmp_path / "custom config"
    config_dir.mkdir()
    (config_dir / "addons").mkdir()
    (config_dir / "config.yaml").write_text("addons: [sample]\n")
    (config_dir / "syslog-ng.conf.jinja").write_text(
        "# Add-on selected: {{ config.addons[0] }}\n"
    )
    pylib = Path(__file__).resolve().parents[2] / "package/shared/pylib"
    return {**os.environ, "PYTHONPATH": str(pylib), "SC4S_ETC": str(config_dir)}


def test_generator_uses_configured_directory(generator_env):
    result = subprocess.run(
        [sys.executable, "-m", "config_generator"],
        env=generator_env,
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout == "# Add-on selected: sample\n"


def test_generator_rejects_config_argument(generator_env, tmp_path):
    alternate_config = tmp_path / "other.yaml"
    alternate_config.write_text("addons: [other]\n")
    result = subprocess.run(
        [sys.executable, "-m", "config_generator", "--config", str(alternate_config)],
        env=generator_env,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert result.stdout == ""
    assert "unrecognized arguments" in result.stderr
