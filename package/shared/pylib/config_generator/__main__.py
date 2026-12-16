from argparse import ArgumentParser

from .addons import load_addons
from .config import load_addons_config
from .template_generator import template_generator


def generate_syslogng_config() -> None:
    config = load_addons_config()
    addons = load_addons(config.addons_path)

    syslogng_config = template_generator(
        config.syslog_path,
        config=config,
        addons=sorted(addons, key=lambda addon: addon.path),
    )
    print(syslogng_config)


if __name__ == "__main__":
    ArgumentParser(description="Generate the syslog-ng configuration.").parse_args()
    generate_syslogng_config()
