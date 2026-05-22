# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.
"""Tests for superset.views.openapi — route-prefix-aware OpenAPI spec."""

from __future__ import annotations

import importlib
import types
from unittest.mock import MagicMock

import pytest
from flask import Flask


def _load_openapi_module() -> types.ModuleType:
    """Load the openapi module directly to avoid heavy superset.views imports."""
    loader = importlib.machinery.SourceFileLoader(
        "superset.views.openapi",
        "superset/views/openapi.py",
    )
    spec = importlib.util.spec_from_loader("superset.views.openapi", loader)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


@pytest.fixture
def app() -> Flask:
    app = Flask(__name__)
    mock_appbuilder = MagicMock()
    mock_appbuilder.app_name = "Superset"
    app.appbuilder = mock_appbuilder  # type: ignore[attr-defined]
    return app


def test_create_api_spec_includes_script_root(app: Flask) -> None:
    """The servers URL must include the SCRIPT_NAME prefix (url_root)."""
    mod = _load_openapi_module()

    with app.test_request_context(
        "/api/v1/_openapi",
        base_url="http://localhost:8088/prefix",
    ):
        spec = mod.SupersetOpenApi._create_api_spec("v1")
        servers = spec.to_dict()["servers"]
        assert servers == [{"url": "http://localhost:8088/prefix/"}]


def test_create_api_spec_no_prefix(app: Flask) -> None:
    """Without a prefix the servers URL is just the host root."""
    mod = _load_openapi_module()

    with app.test_request_context(
        "/api/v1/_openapi",
        base_url="http://localhost:8088",
    ):
        spec = mod.SupersetOpenApi._create_api_spec("v1")
        servers = spec.to_dict()["servers"]
        assert servers == [{"url": "http://localhost:8088/"}]


def test_create_api_spec_respects_config_override(app: Flask) -> None:
    """FAB_OPENAPI_SERVERS config takes precedence when set."""
    mod = _load_openapi_module()

    custom_servers = [{"url": "https://api.example.com/v2"}]
    app.config["FAB_OPENAPI_SERVERS"] = custom_servers

    with app.test_request_context(
        "/api/v1/_openapi",
        base_url="http://localhost:8088/prefix",
    ):
        spec = mod.SupersetOpenApi._create_api_spec("v1")
        servers = spec.to_dict()["servers"]
        assert servers == custom_servers
