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
"""OpenAPI spec override that respects APPLICATION_ROOT / SUPERSET_APP_ROOT."""

from __future__ import annotations

from apispec import APISpec
from apispec.ext.marshmallow import MarshmallowPlugin
from flask import current_app, request
from flask_appbuilder.api.manager import OpenApi, resolver


class SupersetOpenApi(OpenApi):
    """Fixes the OpenAPI ``servers`` URL when Superset runs behind a route prefix.

    Flask-AppBuilder's default ``OpenApi._create_api_spec`` uses
    ``request.host_url`` which omits ``SCRIPT_NAME`` (the route prefix).
    This subclass uses ``request.url_root`` instead, which includes the
    prefix set by ``AppRootMiddleware`` / ``APPLICATION_ROOT``.

    See https://github.com/apache/superset/issues/33304
    """

    @staticmethod
    def _create_api_spec(version: str) -> APISpec:
        servers = current_app.config.get(
            "FAB_OPENAPI_SERVERS", [{"url": request.url_root}]
        )
        return APISpec(
            title=current_app.appbuilder.app_name,
            version=version,
            openapi_version="3.0.2",
            info={"description": current_app.appbuilder.app_name},
            plugins=[MarshmallowPlugin(schema_name_resolver=resolver)],
            servers=servers,
        )
