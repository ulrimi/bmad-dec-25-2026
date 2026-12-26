"""Substitute scaffold values once, treating project metadata as literal text."""
import json
import os
from pathlib import Path
import re
import sys


FIELDS = set("""
    SETUP_DATE SETUP_SPECIALIST
    PROJECT_NAME PROJECT_DESCRIPTION PROJECT_DOMAIN PRIMARY_LANGUAGE
    ARCHITECTURE_SUMMARY TEST_COMMAND TEST_FRAMEWORK LINT_COMMAND
    FORMAT_CHECK_COMMAND FORMAT_FIX_COMMAND APP_LAUNCH_COMMAND
    ENV_ACTIVATE_CMD DEPS_INSTALL_CMD SETUP_COMMANDS TECH_STACK_TABLE KEY_FILES_TABLE
""".split())


def render(path):
    def value(match):
        name = match[1]
        if name not in FIELDS or name not in os.environ:
            return match[0]
        result = os.environ[name]
        if path.suffix == ".yaml" or in_yaml:
            return json.dumps(result, ensure_ascii=False)[1:-1]
        return result

    in_yaml = False
    result = []
    for line in path.read_text().splitlines(keepends=True):
        if line.startswith("```"):
            in_yaml = line.startswith("```yaml")
        result.append(re.sub(r"\{\{([A-Z_0-9]+)\}\}", value, line))
    path.write_text("".join(result))


for filename in sys.argv[1:]:
    render(Path(filename))
