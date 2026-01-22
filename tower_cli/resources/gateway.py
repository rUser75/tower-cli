# Copyright 2026, Ansible by Red Hat.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from tower_cli import models, resources, exceptions as exc
from tower_cli.api import client
from tower_cli.cli import types
from tower_cli.conf import settings
import click


class Resource(models.Resource):
    """A resource for AAP 2.6+ Gateway Service Nodes."""
    cli_help = 'Manage AAP 2.6+ Gateway service nodes, clusters and routes.'
    endpoint = '/service_nodes/'

    # Override to use gateway API
    def __init__(self):
        super(Resource, self).__init__()
        self._api_prefix = '/api/gateway/v1'

    # Basic fields
    name = models.Field(unique=True, help_text='The name of the service node.')
    node_type = models.Field(required=False, display=True,
                            help_text='Type of gateway node.')

    # Service node info
    hostname = models.Field(required=False, read_only=True,
                           help_text='The hostname of the service node.')
    port = models.Field(type=int, required=False,
                       help_text='Port number for the service.')

    # Status fields
    enabled = models.Field(type=bool, required=False,
                          help_text='Whether the service node is enabled.')

    # Custom endpoint handling for gateway API
    def _custom_endpoint(self, endpoint, pk=None, **kwargs):
        """Build endpoint URL using gateway API prefix."""
        if pk:
            return '{0}{1}{2}/'.format(self._api_prefix, endpoint, pk)
        return '{0}{1}'.format(self._api_prefix, endpoint)

    @resources.command
    def list(self, **kwargs):
        """List all gateway service nodes.

        =====API DOCS=====
        List gateway service nodes available in AAP 2.6+.

        :returns: A JSON object containing service nodes.
        :rtype: dict

        =====API DOCS=====
        """
        # Build absolute URL for gateway API (bypass controller prefix)
        from urllib.parse import urljoin
        gateway_url = urljoin(settings.host, '/api/gateway/v1/service_nodes/')

        try:
            # Use direct request without prefix manipulation
            import requests
            headers = {}
            if settings.oauth_token:
                headers['Authorization'] = 'Bearer {}'.format(settings.oauth_token)
            elif settings.username and settings.password:
                from requests.auth import HTTPBasicAuth
                auth = HTTPBasicAuth(settings.username, settings.password)
            else:
                auth = None

            verify_ssl = True
            if (settings.verify_ssl is False) or (settings.insecure is True):
                verify_ssl = False

            r = requests.get(gateway_url, headers=headers, auth=auth if not settings.oauth_token else None,
                           verify=verify_ssl, params={'page': 1})

            if r.status_code == 403:
                raise exc.Forbidden(
                    'You do not have permission to view gateway service nodes. '
                    'This requires AAP 2.6+ and appropriate RBAC permissions.'
                )
            elif r.status_code == 404:
                raise exc.NotFound(
                    'Gateway service nodes endpoint not found. '
                    'This feature requires AAP 2.6 or later.'
                )
            elif r.status_code >= 400:
                raise exc.BadRequest('Gateway API error: {}'.format(r.text))

            return r.json()
        except requests.exceptions.RequestException as e:
            raise exc.ConnectionError('Failed to connect to gateway API: {}'.format(str(e)))

    @resources.command
    @click.option('--name', type=str, required=False,
                  help='Name of the service node.')
    @click.option('--id', type=int, required=False,
                  help='ID of the service node.')
    def get(self, name=None, id=None, **kwargs):
        """Get details of a specific gateway service node.

        =====API DOCS=====
        Retrieve details of a gateway service node.

        :param name: Name of the service node.
        :type name: str
        :param id: ID of the service node.
        :type id: int
        :returns: Dictionary containing service node details.
        :rtype: dict

        =====API DOCS=====
        """
        try:
            if id:
                r = client.get('{0}/service_nodes/{1}/'.format(self._api_prefix, id))
            elif name:
                r = client.get('{0}/service_nodes/'.format(self._api_prefix),
                              params={'name': name})
                data = r.json()
                if data.get('count', 0) == 0:
                    raise exc.NotFound('Service node with name "{0}" not found.'.format(name))
                return data['results'][0]
            else:
                raise exc.UsageError('Either --name or --id must be specified.')

            return r.json()
        except exc.Forbidden:
            raise exc.Forbidden(
                'You do not have permission to view this gateway service node.'
            )

    @resources.command
    def clusters(self, **kwargs):
        """List gateway service clusters.

        =====API DOCS=====
        List all service clusters in the gateway.

        :returns: A JSON object containing service clusters.
        :rtype: dict

        =====API DOCS=====
        """
        try:
            r = client.get('{0}/service_clusters/'.format(self._api_prefix))
            return r.json()
        except exc.Forbidden:
            raise exc.Forbidden(
                'You do not have permission to view gateway service clusters.'
            )

    @resources.command
    def routes(self, **kwargs):
        """List gateway routes.

        =====API DOCS=====
        List all routes configured in the gateway.

        :returns: A JSON object containing routes.
        :rtype: dict

        =====API DOCS=====
        """
        try:
            r = client.get('{0}/routes/'.format(self._api_prefix))
            return r.json()
        except exc.Forbidden:
            raise exc.Forbidden(
                'You do not have permission to view gateway routes.'
            )

    @resources.command
    def services(self, **kwargs):
        """List gateway services.

        =====API DOCS=====
        List all services registered in the gateway.

        :returns: A JSON object containing services.
        :rtype: dict

        =====API DOCS=====
        """
        try:
            r = client.get('{0}/services/'.format(self._api_prefix))
            return r.json()
        except exc.Forbidden:
            raise exc.Forbidden(
                'You do not have permission to view gateway services.'
            )

    @resources.command
    def status(self, **kwargs):
        """Get gateway status.

        =====API DOCS=====
        Retrieve the overall status of the gateway service.

        :returns: Dictionary containing gateway status.
        :rtype: dict

        =====API DOCS=====
        """
        try:
            r = client.get('{0}/status/'.format(self._api_prefix))
            return r.json()
        except exc.Forbidden:
            raise exc.Forbidden(
                'You do not have permission to view gateway status.'
            )
