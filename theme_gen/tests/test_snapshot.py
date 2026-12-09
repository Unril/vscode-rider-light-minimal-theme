"""Compare the CLI's actual UTF-8 output with each committed snapshot."""

from difflib import unified_diff
from itertools import islice
from pathlib import Path

import pytest

from theme_gen import __main__ as generator


@pytest.fixture(scope="module")
def generated_themes(tmp_path_factory: pytest.TempPathFactory) -> Path:
    output = tmp_path_factory.mktemp("themes")
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(generator, "_THEMES_DIR", output)
        patch.setattr(generator, "_MARKDOWN_VARS_OUTPUT", output / "markdown-variables.css")
        generator.main()
    return output


@pytest.mark.parametrize(
    ("name", "fixture"),
    [
        ("Rider Light Minimal", "rider-light-minimal.snapshot.json"),
        ("Rider Light Minimal Dark", "rider-light-minimal-dark.snapshot.json"),
    ],
)
def test_generated_bytes_match_snapshot(generated_themes: Path, name: str, fixture: str) -> None:
    expected = (Path(__file__).parent / "fixtures" / fixture).read_bytes()
    actual = (generated_themes / f"{name}-color-theme.json").read_bytes()
    if actual != expected:
        # Keep line endings visible, including a missing newline at EOF.
        diff = unified_diff(
            [repr(line) for line in expected.splitlines(keepends=True)],
            [repr(line) for line in actual.splitlines(keepends=True)],
            fromfile=fixture,
            tofile=name,
            lineterm="",
        )
        pytest.fail("\n".join(islice(diff, 40)))
