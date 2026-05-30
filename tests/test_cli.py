import pytest
import subprocess
import sys
import json as stdjson
from pathlib import Path
from json_stripper import format_keys, strip_json_file, VERSION

FIXTURES = Path(__file__).parent / "fixtures"


def run(*args):
    result = subprocess.run(
        [sys.executable, "-m", "json_stripper.cli", *args],
        capture_output=True,
        text=True,
    )
    return result


def test_help():
    result = run("--help")
    assert result.returncode == 0
    assert "usage:" in result.stdout
    assert "json-stripper" in result.stdout
    assert "input" in result.stdout
    assert "--output" in result.stdout
    assert "--version" in result.stdout
    assert "--color" in result.stdout
    assert "--no-color" in result.stdout
    assert "--color-theme" in result.stdout
    # color-theme help should embed ANSI color codes
    assert "\033[" in result.stdout


def test_version():
    result = run("--version")
    assert result.returncode == 0
    assert VERSION in result.stdout


def test_version_no_input():
    result = run("--version")
    assert result.returncode == 0
    assert "json-stripper" in result.stdout


def test_json_input_stdout():
    result = run(str(FIXTURES / "simple.json"))
    assert result.returncode == 0
    assert '"name"' in result.stdout
    assert '"age"' in result.stdout
    assert '"active"' in result.stdout


def test_jsonl_input_stdout():
    result = run(str(FIXTURES / "simple.jsonl"))
    assert result.returncode == 0
    assert '"name"' in result.stdout
    assert '"age"' in result.stdout
    # Second line must be ignored
    assert '"Bob"' not in result.stdout


def test_output_file(tmp_path):
    out = tmp_path / "out.txt"
    result = run(str(FIXTURES / "simple.json"), "-o", str(out))
    assert result.returncode == 0
    assert result.stdout == ""
    assert out.exists()
    content = out.read_text()
    assert '"name"' in content


def test_output_file_long_flag(tmp_path):
    out = tmp_path / "out.txt"
    result = run(str(FIXTURES / "simple.json"), "--output", str(out))
    assert result.returncode == 0
    assert out.exists()


def test_file_not_found():
    result = run("nonexistent.json")
    assert result.returncode == 1
    assert "Error" in result.stderr


def test_invalid_json(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("{invalid}")
    result = run(str(bad))
    assert result.returncode == 1
    assert "Error" in result.stderr


def test_empty_jsonl(tmp_path):
    empty = tmp_path / "empty.jsonl"
    empty.write_text("")
    result = run(str(empty))
    assert result.returncode == 1
    assert "Error" in result.stderr


def test_cli_output_matches_api():
    cli_result = run(str(FIXTURES / "nested.json"))
    assert cli_result.returncode == 0
    api_result = strip_json_file(str(FIXTURES / "nested.json"))
    assert cli_result.stdout.rstrip("\n") == api_result


def test_jsonl_cli_output_matches_api():
    cli_result = run(str(FIXTURES / "nested.jsonl"))
    assert cli_result.returncode == 0
    api_result = strip_json_file(str(FIXTURES / "nested.jsonl"))
    assert cli_result.stdout.rstrip("\n") == api_result


def test_trailing_newline():
    result = run(str(FIXTURES / "simple.json"))
    assert result.returncode == 0
    assert result.stdout.endswith("\n")


# --- Color tests ---


def test_no_color_by_default_when_piping():
    result = run(str(FIXTURES / "simple.json"))
    assert result.returncode == 0
    # Piping means no TTY, so no ANSI codes
    assert "\033[" not in result.stdout


def test_color_always_forces_ansi():
    result = run("--color=always", str(FIXTURES / "simple.json"))
    assert result.returncode == 0
    assert "\033[96m" in result.stdout
    assert "\033[0m" in result.stdout


def test_color_always_colors_keys():
    result = run("--color=always", str(FIXTURES / "simple.json"))
    assert r'"name"' in result.stdout
    colored = f"\033[96m\"name\"\033[0m"
    assert colored in result.stdout


def test_no_color_flag_supresses_ansi():
    result = run("--no-color", str(FIXTURES / "simple.json"))
    assert result.returncode == 0
    assert "\033[" not in result.stdout


def test_color_never_supresses_ansi():
    result = run("--color=never", str(FIXTURES / "simple.json"))
    assert result.returncode == 0
    assert "\033[" not in result.stdout


def test_output_file_never_colored(tmp_path):
    out = tmp_path / "out.txt"
    run(str(FIXTURES / "simple.json"), "-o", str(out), "--color=always")
    content = out.read_text()
    assert "\033[" not in content
    assert '"name"' in content


def test_colorize_keys_function():
    from json_stripper.cli import colorize_keys
    plain = '{\n  "name",\n  "age"\n}'
    colored = colorize_keys(plain)
    assert "\033[96m\"name\"\033[0m" in colored
    assert "\033[96m\"age\"\033[0m" in colored
    assert colored.count("\033[96m") == 2


def test_colorize_keys_green_theme():
    from json_stripper.cli import colorize_keys
    plain = '{\n  "x"\n}'
    colored = colorize_keys(plain, theme="green")
    assert "\033[92m\"x\"\033[0m" in colored


def test_colors_all_themes():
    from json_stripper.cli import colorize_keys, _ANSI_THEMES
    plain = '{"k": 1}'
    for theme, code in _ANSI_THEMES.items():
        colored = colorize_keys(plain, theme=theme)
        assert f"\033[{code}m\"k\"\033[0m" in colored, f"theme={theme} failed"


def test_color_deeply_nested():
    result = run("--color=always", str(FIXTURES / "nested.json"))
    assert result.returncode == 0
    assert "\033[96m\"firstName\"\033[0m" in result.stdout
    assert "\033[96m\"theme\"\033[0m" in result.stdout
    assert "\033[96m\"user\"\033[0m" in result.stdout


def test_color_jsonl():
    result = run("--color=always", str(FIXTURES / "simple.jsonl"))
    assert result.returncode == 0
    assert "\033[96m\"name\"\033[0m" in result.stdout
    assert "\033[96m\"age\"\033[0m" in result.stdout
    assert "\033[96m\"bio\"\033[0m" in result.stdout


@pytest.mark.parametrize("theme,code", [
    ("cyan", "96"),
    ("green", "92"),
    ("yellow", "93"),
    ("blue", "94"),
    ("magenta", "95"),
    ("red", "91"),
    ("white", "97"),
])
def test_each_color_theme(theme, code):
    result = run("--color=always", f"--color-theme={theme}", str(FIXTURES / "simple.json"))
    assert result.returncode == 0
    assert f"\033[{code}m\"name\"\033[0m" in result.stdout


def test_color_theme_with_no_color():
    result = run("--no-color", "--color-theme=green", str(FIXTURES / "simple.json"))
    assert result.returncode == 0
    assert "\033[" not in result.stdout


# --- Extension validation tests ---


def test_bad_content_csv(tmp_path):
    f = tmp_path / "data.csv"
    f.write_text("not json at all")
    result = run(str(f))
    assert result.returncode == 1
    assert "Unsupported" in result.stderr


def test_bad_content_txt(tmp_path):
    f = tmp_path / "data.txt"
    f.write_text("<xml>bad</xml>")
    result = run(str(f))
    assert result.returncode == 1
    assert "Unsupported" in result.stderr


def test_bad_content_no_ext(tmp_path):
    f = tmp_path / "data"
    f.write_text("foo bar baz")
    result = run(str(f))
    assert result.returncode == 1
    assert "Unsupported" in result.stderr


def test_uppercase_jsonl_content(tmp_path):
    f = tmp_path / "DATA.LOG"
    f.write_text('{"x": 1}')
    result = run(str(f))
    assert result.returncode == 0
    assert '"x"' in result.stdout


def test_no_extension_valid_json(tmp_path):
    f = tmp_path / "config"
    f.write_text('{"port": 8080, "host": "localhost"}')
    result = run(str(f))
    assert result.returncode == 0
    assert '"port"' in result.stdout
    assert '"host"' in result.stdout


def test_no_extension_jsonl(tmp_path):
    f = tmp_path / "access"
    f.write_text('{"method": "GET"}\n{"method": "POST"}')
    result = run(str(f))
    assert result.returncode == 0
    assert '"method"' in result.stdout


def test_json_still_works():
    result = run(str(FIXTURES / "simple.json"))
    assert result.returncode == 0


def test_jsonl_still_works():
    result = run(str(FIXTURES / "simple.jsonl"))
    assert result.returncode == 0
