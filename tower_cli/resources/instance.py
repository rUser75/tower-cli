# Copyright 2017, Ansible by Red Hat.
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
import click


class Resource(models.Resource):
    """A resource for instances."""
    cli_help = 'Check instances within Ansible Tower (includes gateway/hop nodes for Ansible 2.6+).'
    endpoint = '/instances/'

    uuid = models.Field(required=False, display=False, read_only=True)
    hostname = models.Field(required=False, read_only=True)
    version = models.Field(required=False, display=False, read_only=True)
    capacity = models.Field(type=int, required=False, read_only=True)
    consumed_capacity = models.Field(type=int, required=False, read_only=True)

    capacity_adjustment = models.Field(type=float, required=False)
    enabled = models.Field(type=bool, required=False)
    managed_by_policy = models.Field(type=bool, required=False)

    # Mesh topology fields for Ansible Tower 2.6+ (gateway/hop node support)
    node_type = models.Field(required=False, display=True,
                            help_text='Node type: execution, hop (gateway), or hybrid. Supported in Tower 3.6+ / Ansible 2.6+.')
    node_state = models.Field(required=False, display=False, read_only=True,
                             help_text='Current state of the node in the mesh topology.')
    listener_port = models.Field(type=int, required=False, display=False,
                                help_text='Port for receptor mesh listener (gateway nodes).')

    # Additional health monitoring fields
    cpu = models.Field(type=int, required=False, read_only=True, display=False,
                      help_text='CPU usage percentage.')
    memory = models.Field(type=int, required=False, read_only=True, display=False,
                         help_text='Memory usage percentage.')
    last_seen = models.Field(required=False, display=False, read_only=True,
                            help_text='Timestamp when instance was last seen.')

    @resources.command
    @click.option('--hostname', type=str, required=False,
                  help='Hostname of the instance to get health information for.')
    @click.option('--id', type=int, required=False,
                  help='ID of the instance to get health information for.')
    def health(self, hostname=None, id=None, **kwargs):
        """Get health information for a specific instance or gateway.

        =====API DOCS=====
        Retrieve health check information for an instance or gateway node.

        :param hostname: Hostname of the instance.
        :type hostname: str
        :param id: ID of the instance.
        :type id: int
        :returns: Dictionary containing health information.
        :rtype: dict

        =====API DOCS=====
        """
        # Lookup instance by hostname or id
        if hostname:
            res = self.get(hostname=hostname, **kwargs)
        elif id:
            res = self.get(pk=id, **kwargs)
        else:
            raise exc.UsageError('Either --hostname or --id must be specified.')

        instance_id = res['id']

        # Get health info from the instance's health endpoint
        try:
            r = client.get('/instances/{0}/health/'.format(instance_id))
            return r.json()
        except exc.NotFound:
            # Fallback for older Tower versions without health endpoint
            return {
                'id': res['id'],
                'hostname': res.get('hostname', ''),
                'capacity': res.get('capacity', 0),
                'consumed_capacity': res.get('consumed_capacity', 0),
                'enabled': res.get('enabled', False),
                'node_type': res.get('node_type', 'execution'),
                'node_state': res.get('node_state', 'unknown')
            }

    @resources.command
    @click.option('--hostname', type=str, required=False,
                  help='Hostname of the instance to get jobs for.')
    @click.option('--id', type=int, required=False,
                  help='ID of the instance to get jobs for.')
    def jobs(self, hostname=None, id=None, **kwargs):
        """List jobs running on a specific instance.

        =====API DOCS=====
        List jobs currently running on the specified instance.

        :param hostname: Hostname of the instance.
        :type hostname: str
        :param id: ID of the instance.
        :type id: int
        :returns: Dictionary of jobs running on the instance.
        :rtype: dict

        =====API DOCS=====
        """
        # Lookup instance by hostname or id
        if hostname:
            res = self.get(hostname=hostname, **kwargs)
        elif id:
            res = self.get(pk=id, **kwargs)
        else:
            raise exc.UsageError('Either --hostname or --id must be specified.')

        instance_id = res['id']

        # Get jobs from the instance's jobs endpoint
        try:
            r = client.get('/instances/{0}/jobs/'.format(instance_id))
            return r.json()
        except exc.NotFound:
            # Fallback: list all running jobs filtered by execution_node
            try:
                from tower_cli import get_resource
                job_res = get_resource('job')
                return job_res.list(status='running',
                                   execution_node=res.get('hostname', ''),
                                   all_pages=True)
            except Exception:
                return {'count': 0, 'results': []}
