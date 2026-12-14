from pathlib import Path
import pytest
from elarith.config import load_config


def test_load_valid_config(tmp_path: Path):
    cfg_file = tmp_path / "elarith.toml"
    cfg_file.write_text(
        """
[baseline]
model = "openai/gpt-4o-mini"
system = "Be brief."

[candidate]
model = "openai/gpt-4o"
temperature = 0.2

[[cases]]
name = "smoke"
input = "Hi"
assert = ["contains:hello"]
""",
        encoding="utf-8",
    )

    cfg = load_config(cfg_file)
    assert cfg.baseline.model == "openai/gpt-4o-mini"
    assert cfg.baseline.temperature is None
    assert cfg.candidate.temperature == 0.2
    assert len(cfg.cases) == 1
    assert cfg.cases[0].assertions == ["contains:hello"]


def test_load_missing_config_raises(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        load_config(tmp_path / "does_not_exist.toml")