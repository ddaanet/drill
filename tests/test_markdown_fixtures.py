"""Test fixture infrastructure for markdown test corpus.

This module implements parametrized tests for the markdown preprocessor using
fixture pairs (.input.md and .expected.md files). It validates:

- FR-1: Preprocessor transformations match expected output
- FR-2: Pass-through verification (unchanged content)
- FR-3: Full pipeline integration (preprocessor + rumdl fmt)
- FR-4: Idempotency (re-processing produces identical output)

Fixtures are discovered automatically from tests/fixtures/markdown/ directory.
"""

import subprocess
from pathlib import Path

import pytest

from tests.markdown_script import md

process_lines = md.process_lines


def load_fixture_pair(name: str) -> tuple[list[str], list[str]]:
    """Return the input and expected lines of a fixture, newlines preserved."""
    fixtures_dir = Path(__file__).parent / "fixtures" / "markdown"
    input_text = (fixtures_dir / f"{name}.input.md").read_text()
    expected_text = (fixtures_dir / f"{name}.expected.md").read_text()
    return input_text.splitlines(keepends=True), expected_text.splitlines(keepends=True)


# Discover fixture files at module load time
def _discover_fixture_names() -> list[str]:
    """Discover fixture names from .input.md files in fixtures directory."""
    fixture_dir = Path(__file__).parent / "fixtures" / "markdown"
    input_files = fixture_dir.glob("*.input.md")

    # Extract fixture name by removing .input.md suffix
    fixture_names = []
    for input_file in sorted(input_files):
        # Get filename, strip .input.md extension
        filename = input_file.name
        fixture_name = filename.replace(".input.md", "")
        fixture_names.append(fixture_name)

    return fixture_names


# Get fixture names for parametrization
_FIXTURE_NAMES = _discover_fixture_names()


@pytest.mark.parametrize("fixture_name", _FIXTURE_NAMES)
def test_preprocessor_fixture(fixture_name: str) -> None:
    """Test preprocessor against fixture pairs.

    For each fixture file, load the input and expected output, run
    process_lines() on the input, and verify exact match.
    """
    # Load fixture pair
    input_lines, expected_lines = load_fixture_pair(fixture_name)

    # Process input
    result_lines = process_lines(input_lines)

    # Verify exact match
    assert result_lines == expected_lines, (
        f"Fixture {fixture_name} failed:\n"
        f"Expected: {expected_lines}\n"
        f"Got: {result_lines}"
    )


@pytest.mark.parametrize("fixture_name", _FIXTURE_NAMES)
def test_preprocessor_idempotency(fixture_name: str) -> None:
    """Test idempotency: re-processing output produces identical result.

    For each fixture, verify that running the preprocessor on its
    expected output yields the same output (idempotent behavior).
    This validates FR-4: preprocessor output is stable on re-processing.
    """
    # Load fixture pair
    _input_lines, expected_lines = load_fixture_pair(fixture_name)

    # Re-process the expected output
    reprocessed_lines = process_lines(expected_lines)

    # Verify idempotency: re-processing should not change the output
    assert reprocessed_lines == expected_lines, (
        f"Fixture {fixture_name} is not idempotent:\n"
        f"Original output: {expected_lines}\n"
        f"After re-process: {reprocessed_lines}"
    )


@pytest.mark.parametrize("fixture_name", _FIXTURE_NAMES)
def test_full_pipeline_rumdl(fixture_name: str, tmp_path: Path) -> None:
    """Test full pipeline idempotency: (preprocessor → rumdl fmt) twice.

    Validates FR-3: Full pipeline integration tests.
    Runs preprocessor → rumdl fmt, then preprocessor → rumdl fmt again on the
    output. The pipeline is idempotent when both passes produce identical
    results.
    """
    input_lines, _ = load_fixture_pair(fixture_name)
    tmp_file = tmp_path / "fixture.md"

    first_pass = _pipeline_pass(tmp_file, input_lines)
    second_pass = _pipeline_pass(tmp_file, first_pass.splitlines(keepends=True))

    assert first_pass == second_pass, (
        f"Full pipeline not idempotent for fixture {fixture_name}:\n"
        f"First pass: {first_pass!r}\n"
        f"Second pass: {second_pass!r}"
    )


def _pipeline_pass(path: Path, lines: list[str]) -> str:
    """Run preprocessor → rumdl fmt on lines, through path, and return the text.

    rumdl runs with built-in defaults (--no-config) so no config file found on
    the way up from the temp dir applies, and without a cache.
    """
    path.write_text("".join(process_lines(lines)))
    result = subprocess.run(
        ["rumdl", "fmt", "--no-config", "--no-cache", str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, (
        f"rumdl fmt failed:\n"
        f"Exit code: {result.returncode}\n"
        f"stdout: {result.stdout}\n"
        f"stderr: {result.stderr}"
    )
    return path.read_text()
