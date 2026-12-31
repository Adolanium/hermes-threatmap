"""Hermes Threat Map.

The plugin is a Desktop page. Its Python half only serves the page's backend routes
(dashboard/plugin_api.py); it adds no tools, hooks or commands to the agent.
"""

from hermes_sdk import Plugin

__version__ = "0.1.1"

plugin = Plugin()
