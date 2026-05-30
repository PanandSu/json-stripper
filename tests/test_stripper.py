import pytest
import json
from pathlib import Path
from json_stripper import format_keys, strip_json_file

FIXTURES = Path(__file__).parent / "fixtures"


def test_simple():
    data = json.loads(FIXTURES.joinpath("simple.json").read_text())
    assert format_keys(data) == """\
{
  "name",
  "age",
  "active",
  "score",
  "bio"
}"""


def test_nested():
    data = json.loads(FIXTURES.joinpath("nested.json").read_text())
    assert format_keys(data) == """\
{
  "user": {
    "profile": {
      "firstName",
      "lastName"
    },
    "preferences": {
      "theme",
      "notifications"
    }
  }
}"""


def test_array():
    data = json.loads(FIXTURES.joinpath("array.json").read_text())
    assert format_keys(data) == """\
{
  "items": [{
    "id",
    "label"
  }],
  "tags": [],
  "counts": []
}"""


def test_mixed():
    data = json.loads(FIXTURES.joinpath("mixed.json").read_text())
    assert format_keys(data) == """\
{
  "nullField",
  "booleanField",
  "integerField",
  "floatField",
  "stringField",
  "arrayField": [],
  "objectField": {
    "nested"
  },
  "emptyArray": [],
  "emptyObject": {}
}"""


def test_empty_object():
    assert format_keys({}) == "{}"


def test_empty_array():
    assert format_keys([]) == "[]"


def test_primitive_string():
    assert format_keys("hello") == ""


def test_primitive_int():
    assert format_keys(42) == ""


def test_primitive_bool():
    assert format_keys(True) == ""


def test_primitive_none():
    assert format_keys(None) == ""


def test_deeply_nested():
    data = {"a": {"b": {"c": {"d": {"e": 1}}}}}
    assert format_keys(data) == """\
{
  "a": {
    "b": {
      "c": {
        "d": {
          "e"
        }
      }
    }
  }
}"""


def test_array_of_objects_deep():
    data = {"x": [{"y": [{"z": 1}]}]}
    assert format_keys(data) == """\
{
  "x": [{
    "y": [{
      "z"
    }]
  }]
}"""


def test_single_key_no_comma():
    assert format_keys({"only": 1}) == '{\n  "only"\n}'


def test_two_keys_comma():
    assert format_keys({"a": 1, "b": 2}) == '{\n  "a",\n  "b"\n}'


def test_trailing_comma_after_nested_dict():
    assert format_keys({
        "first": {"x": 1},
        "second": 2,
    }) == """\
{
  "first": {
    "x"
  },
  "second"
}"""


def test_trailing_comma_after_nested_array():
    assert format_keys({
        "list": [1, 2, 3],
        "done": True,
    }) == """\
{
  "list": [],
  "done"
}"""


def test_trailing_comma_after_array_of_objects():
    assert format_keys({
        "users": [{"id": 1}],
        "count": 5,
    }) == """\
{
  "users": [{
    "id"
  }],
  "count"
}"""


def test_empty_dict_in_context():
    assert format_keys({
        "meta": {},
        "data": 42,
    }) == """\
{
  "meta": {},
  "data"
}"""


def test_empty_array_in_context():
    assert format_keys({
        "items": [],
        "total": 0,
    }) == """\
{
  "items": [],
  "total"
}"""


def test_all_value_types():
    data = {
        "str": "hello",
        "int": 1,
        "float": 2.5,
        "true": True,
        "false": False,
        "none": None,
        "obj": {"k": "v"},
        "arr": [1, 2],
        "arr_obj": [{"n": 1}],
        "empty_obj": {},
        "empty_arr": [],
    }
    assert format_keys(data) == """\
{
  "str",
  "int",
  "float",
  "true",
  "false",
  "none",
  "obj": {
    "k"
  },
  "arr": [],
  "arr_obj": [{
    "n"
  }],
  "empty_obj": {},
  "empty_arr": []
}"""


def test_real_world_api_response():
    data = {
        "status": "ok",
        "code": 200,
        "data": {
            "users": [
                {"id": 1, "name": "Alice", "roles": ["admin"]},
                {"id": 2, "name": "Bob", "roles": ["user", "viewer"]},
            ],
            "total": 2,
            "page": 1,
        },
        "errors": [],
    }
    assert format_keys(data) == """\
{
  "status",
  "code",
  "data": {
    "users": [{
      "id",
      "name",
      "roles": []
    }],
    "total",
    "page"
  },
  "errors": []
}"""


def test_real_world_config():
    data = {
        "server": {
            "host": "0.0.0.0",
            "port": 8080,
            "ssl": {
                "enabled": True,
                "cert_path": "/etc/certs/cert.pem",
                "key_path": "/etc/certs/key.pem",
            },
        },
        "logging": {
            "level": "info",
            "outputs": ["stdout", "file"],
        },
        "features": {
            "dark_mode": True,
            "experimental": False,
        },
    }
    assert format_keys(data) == """\
{
  "server": {
    "host",
    "port",
    "ssl": {
      "enabled",
      "cert_path",
      "key_path"
    }
  },
  "logging": {
    "level",
    "outputs": []
  },
  "features": {
    "dark_mode",
    "experimental"
  }
}"""


def test_standalone_array_of_objects():
    data = [{"a": 1, "b": 2}, {"a": 3, "b": 4}]
    assert format_keys(data) == """\
[{
  "a",
  "b"
}]"""


def test_standalone_empty_object():
    assert format_keys([{}]) == "[{}]"


def test_deep_array_nesting():
    data = {"level1": [{"level2": [{"level3": [{"end": 0}]}]}]}
    assert format_keys(data) == """\
{
  "level1": [{
    "level2": [{
      "level3": [{
        "end"
      }]
    }]
  }]
}"""


def test_file_roundtrip(tmp_path):
    out = tmp_path / "output.txt"
    result = strip_json_file(str(FIXTURES / "simple.json"), str(out))
    assert out.exists()
    assert out.read_text() == result + "\n"
    assert '"name"' in result
    assert '"age"' in result


def test_jsonl_simple():
    result = strip_json_file(str(FIXTURES / "simple.jsonl"))
    assert result == """\
{
  "name",
  "age",
  "active",
  "score",
  "bio"
}"""


def test_jsonl_nested():
    result = strip_json_file(str(FIXTURES / "nested.jsonl"))
    assert result == """\
{
  "user": {
    "profile": {
      "firstName",
      "lastName"
    },
    "preferences": {
      "theme",
      "notifications"
    }
  }
}"""


def test_jsonl_only_one_record():
    result = strip_json_file(str(FIXTURES / "only_one.jsonl"))
    assert result == """\
{
  "single",
  "value"
}"""


def test_jsonl_blank_first_line():
    result = strip_json_file(str(FIXTURES / "blank_first.jsonl"))
    assert result == '{\n  "key"\n}'


def test_jsonl_ignores_second_line():
    result = strip_json_file(str(FIXTURES / "simple.jsonl"))
    assert '"name"' in result
    assert '"Bob"' not in result


def test_jsonl_output_file(tmp_path):
    out = tmp_path / "out.txt"
    result = strip_json_file(str(FIXTURES / "simple.jsonl"), str(out))
    assert out.exists()
    assert out.read_text() == result + "\n"


def test_json_file_still_works(tmp_path):
    result_json = strip_json_file(str(FIXTURES / "simple.json"))
    result_jsonl = strip_json_file(str(FIXTURES / "simple.jsonl"))
    assert result_json == result_jsonl


def test_bad_content_raises(tmp_path):
    f = tmp_path / "data.csv"
    f.write_text("not json")
    with pytest.raises(ValueError, match="Unsupported"):
        strip_json_file(str(f))


def test_bad_content_txt_raises(tmp_path):
    f = tmp_path / "config.txt"
    f.write_text("<xml />")
    with pytest.raises(ValueError, match="Unsupported"):
        strip_json_file(str(f))


def test_bad_content_no_ext_raises(tmp_path):
    f = tmp_path / "README"
    f.write_text("hello world")
    with pytest.raises(ValueError, match="Unsupported"):
        strip_json_file(str(f))


def test_any_filename_valid_json_works(tmp_path):
    f = tmp_path / "data.log"
    f.write_text('{"a": 1}')
    result = strip_json_file(str(f))
    assert '"a"' in result


def test_any_filename_valid_jsonl_works(tmp_path):
    f = tmp_path / "output"
    f.write_text('{"b": 2}\n{"c": 3}')
    result = strip_json_file(str(f))
    assert '"b"' in result


def test_supported_extensions_ok(tmp_path):
    j = tmp_path / "test.json"
    j.write_text('{"a": 1}')
    strip_json_file(str(j))

    jl = tmp_path / "test.jsonl"
    jl.write_text('{"a": 1}')
    strip_json_file(str(jl))
