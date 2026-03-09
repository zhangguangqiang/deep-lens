from typer.testing import CliRunner
from deep_lens.cli import app

runner = CliRunner()


def test_info_command_exists():
    result = runner.invoke(app, ["info", "AAPL"])
    assert result.exit_code == 0
    assert "AAPL" in result.stdout
