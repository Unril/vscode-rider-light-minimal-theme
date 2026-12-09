# /// script
# requires-python = ">=3.14"
# dependencies = ["uv-build"]
# ///
"""Refresh the isolated build requirement, which uv.lock does not track."""

import tomllib
from importlib.metadata import version
from pathlib import Path
from typing import cast

manifest = Path("pyproject.toml")
source = manifest.read_bytes()
requirements = cast("list[str]", tomllib.loads(source.decode())["build-system"]["requires"])
(old,) = (req.encode() for req in requirements if req.startswith("uv_build>="))
current = version("uv-build")
major, minor, _ = map(int, current.split("."))
upper = f"0.{minor + 1}" if major == 0 else str(major + 1)
new = f"uv_build>={current},<{upper}".encode()
if old != new:
    if source.count(old) != 1:
        raise ValueError("Cannot uniquely locate the uv_build requirement in pyproject.toml")
    _ = manifest.write_bytes(source.replace(old, new))
