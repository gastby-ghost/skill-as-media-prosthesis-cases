import pytest
import os
from src.cli.main import cli
from click.testing import CliRunner


@pytest.mark.integration
def test_full_workflow(tmp_path):
    """Test full workflow: search -> extract -> export"""
    runner = CliRunner()

    # This is a placeholder - actual test requires network access
    # and CNKI availability

    # Test CLI help
    result = runner.invoke(cli, ['--help'])
    assert result.exit_code == 0
    assert 'citation' in result.output.lower()

    # Test search command help
    result = runner.invoke(cli, ['search', '--help'])
    assert result.exit_code == 0
