import hashlib
import json
from pathlib import Path

import pytest

from lfx_acedatacloud import migrate

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def suno():
    return json.loads((EXAMPLES / "suno.json").read_text())


def targets(packages):
    assert packages == ["lfx-acedatacloud-suno"]
    return {
        cls: (
            "lfx-acedatacloud-suno",
            "ace_suno",
            "lfx_acedatacloud_suno",
            "0.1.12",
            stem,
        )
        for cls, stem in (
            ("SunoGenerateComponent", "suno"),
            ("SunoRetrieveTaskComponent", "suno_task"),
        )
    }


def test_list_finds_all_legacy_classes_and_ignores_chat():
    packages = set()
    for path in EXAMPLES.rglob("*.json"):
        packages.update(migrate.required_packages(json.loads(path.read_text())))
    assert packages == set(migrate.SERVICES.values())
    assert len(packages) == 19
    assert migrate.required_packages({"flows": [suno()]}) == ["lfx-acedatacloud-suno"]
    assert (
        migrate.required_packages(
            json.loads((EXAMPLES / "chat_model.json").read_text())
        )
        == []
    )


def test_nested_mixed_graph_keeps_values_connections_and_custom_code(monkeypatch):
    graph = suno()
    nodes = graph["data"]["nodes"]
    old_ids = [node["id"] for node in nodes]
    form = nodes[0]["data"]["node"]
    prompt = "ext:ace_data_cloud:SunoGenerateComponent@official lfx_acedatacloud"
    form["template"]["prompt"]["value"] = prompt
    form["template"]["api_key"].update(value="MY_ACE_CREDENTIAL", load_from_db=True)
    form["template"]["code"]["value"] += (
        "\n# local edits\nCUSTOM = 'lfx_acedatacloud'\n"
    )
    nested = {
        "data": {
            "nodes": [
                {"id": "group", "data": {"type": "Group", "node": {"flow": graph}}}
            ],
            "edges": [],
        }
    }
    monkeypatch.setattr(migrate, "_targets", targets)
    migrate.migrate(nested)
    assert [node["id"] for node in nodes] == old_ids
    assert form["template"]["prompt"]["value"] == prompt
    assert form["template"]["api_key"]["load_from_db"] is True
    assert form["template"]["api_key"]["value"] == "MY_ACE_CREDENTIAL"
    code = form["template"]["code"]["value"]
    assert "from lfx_acedatacloud_suno.components" in code
    assert "# local edits\nCUSTOM = 'lfx_acedatacloud'" in code
    assert (
        form["metadata"]["code_hash"] == hashlib.sha256(code.encode()).hexdigest()[:12]
    )
    assert (
        form["metadata"]["dependencies"]["dependencies"][0]["name"]
        == "lfx_acedatacloud_suno"
    )
    assert form["metadata"]["module"].startswith("_lfx_ext.official.ace_suno.")
    edge = graph["data"]["edges"][0]
    assert edge["source"] == old_ids[0] and edge["target"] == old_ids[1]
    assert edge["data"]["sourceHandle"]["dataType"] == nodes[0]["data"]["type"]
    assert nodes[0]["data"]["type"] in edge["sourceHandle"]
    snapshot = json.dumps(nested)
    monkeypatch.setattr(migrate, "_targets", lambda _: {})
    assert json.dumps(migrate.migrate(nested)) == snapshot


def test_cli_never_overwrites_existing_file(tmp_path, monkeypatch):
    path = tmp_path / "flow.json"
    original = json.dumps(suno())
    path.write_text(original)
    monkeypatch.setattr(migrate, "_targets", targets)
    monkeypatch.setattr("sys.argv", ["migrate", str(path), "--output", str(path)])
    with pytest.raises(SystemExit) as exc:
        migrate.main()
    assert exc.value.code == 2 and path.read_text() == original


def test_unknown_legacy_node_stops_before_writing(tmp_path, monkeypatch):
    flow = suno()
    flow["data"]["nodes"][0]["data"]["type"] = "ext:ace_data_cloud:PrivateNode@official"
    path, output = tmp_path / "flow.json", tmp_path / "new.json"
    path.write_text(json.dumps(flow))
    monkeypatch.setattr("sys.argv", ["migrate", str(path), "--output", str(output)])
    with pytest.raises(SystemExit):
        migrate.main()
    assert not output.exists()
