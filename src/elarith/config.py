from pathlib import Path
import tomllib
from pydantic import BaseModel, ConfigDict, Field


class TargetConfig(BaseModel):
    model: str
    system: str = ""
    temperature: float | None = None


class TestCase(BaseModel):
    __test__ = False
    model_config = ConfigDict(populate_by_name=True)

    name: str
    input: str
    assertions: list[str] = Field(default_factory=list, alias="assert")


class ElarithConfig(BaseModel):
    baseline: TargetConfig
    candidate: TargetConfig
    cases: list[TestCase]
    concurrency: int = 5


def load_config(path: Path) -> ElarithConfig:
    if not path.exists():
        raise FileNotFoundError(
            f"Config file not found at '{path}'. Run `elarith init` to create one."
        )
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    return ElarithConfig.model_validate(data)