# json-stripper

Parse JSON/JSONL files into a `jq 'keys'`-style key tree — keep keys, remove values.

```json
// input.json
{"name": "Alice", "age": 30, "active": true}

// output
{
  "name",
  "age",
  "active"
}
```

## Features

- **Strips values** from JSON, preserving only the key structure
- **Supports JSONL** — reads the first record only (ideal for streaming data)
- **Colored output** with 7 color themes (cyan, green, yellow, blue, magenta, red, white)
- **Auto-detects TTY** — colors on by default in terminals, off when piping
- **Dual interface** — CLI tool and Python API

## Install

```bash
pip install .
# or
pip install -e .    # editable / development mode
```

Requires Python 3.10+.

## CLI Usage

```bash
# Basic — output to stdout (auto-color)
json-stripper data.json

# JSONL — only the first line is parsed
json-stripper data.jsonl

# Write to file (no color)
json-stripper data.json -o output.txt

# Force color (useful with less -R)
json-stripper data.json --color=always | less -R

# Choose a theme
json-stripper data.json --color-theme=green
json-stripper data.json --color=always --color-theme=magenta

# Disable color
json-stripper data.json --no-color

# Version
json-stripper --version
```

### Color themes

| Flag                    | Description |
|------------------------|-------------|
| `--color auto`         | (default) color only when stdout is a TTY |
| `--color always`       | force ANSI color codes |
| `--color never`        | suppress all color |
| `--no-color`           | alias for `--color=never` |
| `--color-theme <name>` | one of: cyan, green, yellow, blue, magenta, red, white |

## Python API

```python
from json_stripper import format_keys, strip_json_file

# From a parsed Python object
data = {"user": {"name": "Alice", "scores": [1, 2]}}
print(format_keys(data))
# {
#   "user": {
#     "name",
#     "scores": []
#   }
# }

# From a file
result = strip_json_file("data.json")
print(result)

# From a file with output
strip_json_file("data.jsonl", "output.txt")
```

## Output format

The output is a text tree showing only keys and structural delimiters:

```
{
  "string_key",
  "number_key",
  "bool_key",
  "null_key",
  "object_key": {
    "nested_key"
  },
  "array_key": [],
  "objects_in_array": [{
    "inner_id",
    "inner_name"
  }],
  "empty_object": {},
  "empty_array": []
}
```

- **Primitive values** (string, number, bool, null) → just the quoted key name
- **Nested objects** → `"key": {` with contents indented
- **Arrays of objects** → `"key": [{` with the first element's keys
- **Arrays of primitives / empty arrays** → `"key": []`
- Commas separate entries within a block (none after the last)

## File support

| Extension | Behaviour |
|-----------|-----------|
| `.json`   | Full JSON parse |
| `.jsonl`  | First non-blank line only |
| other     | Rejected with error |

## Tests

```bash
pytest tests/ -v
```

75+ tests covering keys, nested structures, arrays, JSONL, colors, file validation, CLI flags, and edge cases.

## License

MIT
