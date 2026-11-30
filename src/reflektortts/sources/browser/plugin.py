"""Registers the browser source: its settings schema and how to create it for a running ReflektorTTS
browser."""

from reflektortts.apps.detector import RunningApp
from reflektortts.browser.link import endpoint_path
from reflektortts.pipeline.plugins import SourcePlugin, load_schema
from reflektortts.profiles.model import SourceSettings
from reflektortts.sources.browser.client import BrowserClient
from reflektortts.sources.browser.source import BrowserSource


def create(source: SourceSettings, _app: RunningApp) -> BrowserSource:
    return BrowserSource(source.name, source.poll_interval, BrowserClient(endpoint_path()))


PLUGIN = SourcePlugin(
    type="browser",
    settings_schema=load_schema("reflektortts.sources.browser", "settings.schema.json"),
    create=create,
)
