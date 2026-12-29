3. ELYX LOCALIZATION — Strings OBJECT IS NOT A dict
Supported plugin-bound localization:
from elyx import strings as elyx_strings

elyx_strings is the public Strings lookup object, not a plain Python dictionary. It supports calls and formatting:
elyx_strings("log_loaded")
elyx_strings("hello", name="Alice")

Do not assume self.strings is that object. A plugin-owned field named self.strings may be a dictionary or another value. Calling a dict raises TypeError: 'dict' object is not callable.
Use the aliased public import directly in methods to avoid collisions with self.strings or local strings variables.
Do not assign strings = yaml.safe_load(...), strings = {}, self.strings = dict(...), or overwrite a previously valid localization object and then call it.
If a raw dict is intentionally used, access it with catalog.get(key, fallback) or catalog[key]. This is NOT a drop-in replacement for Elyx locale selection, English fallback, formatting, or pluralization. Do not "fix" localization by silently replacing Strings with dict.get.
If an instance attribute is essential, use a distinct name such as self._elyx_strings = elyx_strings and never replace it with a dict. Prefer the module-level alias.
If an independent catalog is intended, explicitly construct the public class:
from elyx import Strings
catalog = Strings({"en": {"hello": "Hello, {name}!"}, "ru": {"hello": "Привет, {name}!"}})
catalog("hello", name="Alice")

A safe minimal lifecycle usage:
from base_plugin import BasePlugin
from elyx import strings as elyx_strings

class ExamplePlugin(BasePlugin):
    def on_plugin_load(self):
        self.logger.info(elyx_strings("log_loaded"))

Define log_loaded in strings_en.yml and strings_ru.yml. Do not use private engine fields or mutate host environment objects.
For required localization, failing to import strings must be reported as a configuration error; do not suppress it with an empty dict.
If localization is deliberately optional, use get_environment().get("strings"), verify its presence and appropriate type, and define explicit behavior when absent. None-checks must not disable unrelated working features.

21. ELYX: LOCALIZATION AND SETTINGS STORAGE
===========================================

refmap strings: a directory or file.
Formats: yaml/yml/json/py. The locale is the part after the last _ in the stem: strings_en -> en, ui_ru -> ru; strings.yml -> en.
Python locale files are executed; simple noncallable public values are collected. Prefer YAML/JSON for nonexecutable data.
Values may be strings/numbers/lists/dicts. Always provide strings_en.yml as a fallback and strings_ru.yml for Russian.
Lookup: strings[key], strings.key, strings.get(key), strings(key).
Formatting: strings("hello", name="Alice"); positional placeholders are also supported.
Fallback: selected plugin locale -> en -> key itself. strings.get(key, default), strings(key, default=...); get_with_locale(key,locale="ru"), strings(key,locale="en").
If the plugin language setting is empty, the Android system locale is used.
pluralize(number, key) uses THREE Slavic-style forms, not full CLDR. Other languages need separate logic or complete phrases.
Metadata placeholders resolve on load. Use stable semantic keys, named placeholders, no concatenation of translated fragments, and quote YAML values containing colons/braces/special leading characters.

settings is bound to the ID and uses the same host storage as BasePlugin/ui.settings.
get_settings(); get_setting/get(key,default=None); settings(key,default); settings[key] without an explicit default.
set_setting/set(key,value,reload_settings=False); settings[key]=value; clear_settings().
Clear removes only this ID's settings, not files/the plugin. Explicit SettingsController(plugin_id) is for libraries; ordinary plugins should use environment settings to avoid targeting another ID.
Settings survive reload/update. Do not put large caches/history/databases or secrets requiring secure storage in settings.
