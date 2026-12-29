from base_plugin import BasePlugin
from elyx import strings as tr
from ui.settings import Header, Text


class GreetingPlugin(BasePlugin):
    def create_settings(self):
        return [
            Header(text=tr("title")),
            Text(text=tr("message", name=tr("friend"))),
        ]
