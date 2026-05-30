import json
from pathlib import Path


def _build_dict_body(d, lines, indent):
    items = list(d.items())
    for i, (k, v) in enumerate(items):
        comma = "" if i == len(items) - 1 else ","
        pad = "  " * indent

        if isinstance(v, dict):
            if not v:
                lines.append(f'{pad}"{k}": {{}}{comma}')
            else:
                lines.append(f'{pad}"{k}": {{')
                _build_dict_body(v, lines, indent + 1)
                lines.append(f'{pad}}}{comma}')
        elif isinstance(v, list) and v and isinstance(v[0], dict):
            inner = []
            _build_key_tree(v[0], inner, indent)
            if len(inner) == 1:
                lines.append(f'{pad}"{k}": [{inner[0]}]{comma}')
            else:
                lines.append(f'{pad}"{k}": [{{')
                lines.extend(inner[1:-1])
                lines.append(f'{pad}}}]{comma}')
        elif isinstance(v, list):
            lines.append(f'{pad}"{k}": []{comma}')
        else:
            lines.append(f'{pad}"{k}"{comma}')


def _build_key_tree(value, lines, indent):
    pad = "  " * indent

    if isinstance(value, dict):
        if not value:
            lines.append(f"{pad}{{}}")
            return
        lines.append(f"{pad}{{")
        _build_dict_body(value, lines, indent + 1)
        lines.append(f"{pad}}}")

    elif isinstance(value, list):
        if not value:
            lines.append(f"{pad}[]")
        elif isinstance(value[0], dict):
            inner = []
            _build_key_tree(value[0], inner, indent)
            if len(inner) == 1:
                lines.append(f"{pad}[{inner[0]}]")
            else:
                lines.append(f"{pad}[{{")
                lines.extend(inner[1:-1])
                lines.append(f"{pad}}}]")
        else:
            lines.append(f"{pad}[]")


def format_keys(data) -> str:
    lines = []
    _build_key_tree(data, lines, 0)
    return "\n".join(lines)


def _parse_content(content: str):
    stripped = content.strip()
    if not stripped:
        raise ValueError("Empty file")

    try:
        return json.loads(stripped)
    except json.JSONDecodeError:
        pass

    for line in stripped.splitlines():
        line = line.strip()
        if line:
            try:
                return json.loads(line)
            except json.JSONDecodeError:
                raise ValueError(
                    "Unsupported file format. Only JSON and JSONL are supported"
                )

    raise ValueError("Empty file")


def strip_json_file(input_path: str, output_path: str | None = None) -> str:
    path = Path(input_path)
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    data = _parse_content(content)
    result = format_keys(data)

    if output_path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            f.write(result + "\n")

    return result
