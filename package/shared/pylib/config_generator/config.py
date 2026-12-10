from dataclasses import dataclass
from logging import getLogger
import os
from pathlib import Path

import yaml

logger = getLogger(__name__)

CONFIG_DIR = Path(os.environ.get("SC4S_ETC") or "/etc/syslog-ng")


@dataclass
class Config:
    addons: list[str]
    addons_path: Path = CONFIG_DIR / "addons"
    syslog_path: Path = CONFIG_DIR / "syslog-ng.conf.jinja"


def load_addons_config() -> Config:
    with open(CONFIG_DIR / "config.yaml", "r") as file_stream:
        try:
            raw_config = yaml.safe_load(file_stream)
            return Config(**raw_config)
        except yaml.YAMLError:
            logger.error("Config should be correct yaml")
        except KeyError:
            logger.error("Field is missing in config")
