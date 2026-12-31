"""What Hermes loads: an empty Plugin, and the backend that imports the package through __init__.py."""

import importlib.util
import json
from pathlib import Path

import pytest

hermes_sdk = pytest.importorskip("hermes_sdk")
ROOT = Path(__file__).resolve().parents[1]


def load(name, path, **kwargs):
    spec = importlib.util.spec_from_file_location(name, path, **kwargs)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_package_exports_a_plugin_and_versions_match():
    package = load("threatmap_plugin", ROOT / "__init__.py", submodule_search_locations=[str(ROOT)])
    assert isinstance(package.plugin, hermes_sdk.Plugin)
    assert not hasattr(package, "register")
    versions = {json.loads((ROOT / f).read_text("utf-8"))["version"] for f in ("dashboard/manifest.json", "desktop-src/package.json")}
    assert versions == {package.__version__}
    assert f'version: "{package.__version__}"' in (ROOT / "plugin.yaml").read_text("utf-8")
    assert (ROOT / "desktop" / "plugin.js").read_text("utf-8").startswith(f"// Hermes Threat Map {package.__version__} ")


def test_the_backend_loads_the_package_and_serves_the_page_routes():
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    api = load("threatmap_plugin_api", ROOT / "dashboard" / "plugin_api.py")
    app = FastAPI()
    app.include_router(api.router, prefix="/api/plugins/hermes-threatmap")
    client = TestClient(app)
    answer = client.get("/api/plugins/hermes-threatmap/status").json()
    assert (answer["ok"], answer["state"], answer["seq"]) == (True, "idle", 0)
    assert client.get("/api/plugins/hermes-threatmap/country/123").json()["ok"] is False
