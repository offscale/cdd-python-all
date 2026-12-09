"""Exercise generated SDK request URLs without sending any HTTP requests."""

from __future__ import annotations

import json
import runpy
from pathlib import Path
from unittest.mock import Mock

import pytest

from openapi_client.cli import generate_from_openapi


@pytest.mark.parametrize(
    ("filter_value", "suffix"),
    [(None, ""), ("new", "?filter=new")],
)
def test_generated_client_preserves_url_with_optional_query(
    tmp_path: Path, filter_value: str | None, suffix: str
) -> None:
    """Check actual generated methods with and without an optional query value."""
    spec = {
        "openapi": "3.1.0",
        "info": {"title": "Test Catalog", "version": "1.0"},
        "paths": {
            "/items/{itemId}": {
                "get": {
                    "operationId": "getItem",
                    "parameters": [
                        {
                            "name": "itemId",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "string"},
                        },
                        {
                            "name": "filter",
                            "in": "query",
                            "required": False,
                            "schema": {"type": "string"},
                        },
                    ],
                    "responses": {"200": {"description": "The item"}},
                },
            },
            "/status": {
                "get": {
                    "operationId": "getStatus",
                    "responses": {"200": {"description": "Service status"}},
                },
            },
        },
    }
    spec_path = tmp_path / "openapi.json"
    spec_path.write_text(json.dumps(spec), encoding="utf-8")
    out_dir = tmp_path / "out"
    generate_from_openapi("to_sdk", str(spec_path), None, str(out_dir))

    namespace = runpy.run_path(str(out_dir / "src" / "client.py"))
    client = namespace["Client"]("https://test.invalid/api")
    client.http = Mock()

    client.get_status()
    assert client.http.request.call_args.args[:2] == (
        "GET",
        "https://test.invalid/api/status",
    )

    client.get_item("42", filter=filter_value)
    assert client.http.request.call_args.args[:2] == (
        "GET",
        f"https://test.invalid/api/items/42{suffix}",
    )
