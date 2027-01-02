"""Check the live action's pin examples against a supplied product schema."""
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator


def check_versions(schema_path: Path) -> None:
    validator = Draft202012Validator(json.loads(schema_path.read_text()))
    versions = json.loads(Path(__file__).with_name("live-udf-versions.json").read_text())
    for group, expected in (("valid", True), ("invalid", False)):
        for version in versions[group]:
            node = dict(kind="udf", status="done", bundle="lab/vision", method="render", version=version)
            if validator.is_valid(node) != expected:
                raise AssertionError(f"Expected {group} version: {version!r}")


if __name__ == "__main__":
    check_versions(Path(sys.argv[1]))
