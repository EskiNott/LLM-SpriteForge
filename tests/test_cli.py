from __future__ import annotations

from typer.testing import CliRunner

from solollm_spriteforge.cli.main import app


def test_cli_help() -> None:
    result = CliRunner().invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "SoloLLM SpriteForge" in result.stdout


def test_cli_validate_recipe() -> None:
    result = CliRunner().invoke(app, ["validate", "examples/recipes/red_potion.yaml"])
    assert result.exit_code == 0
    assert "OK" in result.stdout


def test_cli_redraw_workflow_json() -> None:
    result = CliRunner().invoke(app, ["redraw-workflow", "--json"])
    assert result.exit_code == 0
    assert "best_effort_redraw_no_source_pixels" in result.stdout
