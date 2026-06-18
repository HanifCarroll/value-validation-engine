from pathlib import Path

import yaml

from gtm.models import ICPConfig


def load_icp_config(path: Path) -> ICPConfig:
    raw: object = yaml.safe_load(path.read_text())
    if raw is None:
        raw = {}
    if not isinstance(raw, dict):
        msg = f"ICP config must be a mapping: {path}"
        raise ValueError(msg)
    return ICPConfig.model_validate(raw)
