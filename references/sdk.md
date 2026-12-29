01. FORMATS AND ENVIRONMENT
===========================

A regular installable plugin is <plugin_id>.plugin: UTF-8 plain Python source, not ZIP, not a JSON wrapper, and not a separate syntax. During development the source may be named <plugin_id>.py; rename the final deliverable to .plugin before sending it.
Elyx is <plugin_id>.elyx: an actual ZIP-compatible project archive. Internal Python modules remain .py; refmap and metadata use YAML/JSON. Do not rename main.py to main.plugin inside Elyx.
.eaf, .elyx.zip, and .eaf.zip are documented alternative archive extensions, but MUST NOT replace the requested .elyx deliverable.
Choose .plugin for one small resource-free file; choose .elyx for multiple modules, localization, resources, bundled wheels, or collaborative development. An explicit user choice overrides this heuristic. Do not provide two inconsistent implementations unless requested.

Documented environment: Chaquopy v16, Python 3.11, Xposed-style hooking. Introduction names SDK 1.4.4.3 and exteraGram 12.5.1+ as a baseline. Do not call these the latest available versions: some pages describe newer APIs.
SDK 1.4.5.0+ is required for account parameters, AccountClient, self.client(), get_client(), get_hook_account(), and get_selected_account().
Elyx Quick Start specifies sdk_version >=1.4.5.3; treat this as a conservative baseline for Elyx examples, not a proven minimum for every engine feature.
IntentsManager requires exteraGram 12.6.4, version code 66999+.
Class Proxy custom_name requires app version code 66690+.
When using newer APIs, raise compatibility metadata accordingly. Do not declare only >=1.4.4.3 while unconditionally using account=.
An old build may put the SDK in safe mode, preventing plugin module initialization.

Development setup: exteraGram Preferences > Plugins > enable the engine; enable developer mode on the information screen. Point the IDE at SDK src/. Use ADB for USB debugging; do not promise ordinary users direct /data/user/0 access without checking available permissions.
Documentation gives /data/user/0/com.exteragram.messenger/files/plugins/<plugin_id>.py as an installed single-file path. This is an internal development layout, not a reason to deliver .py instead of .plugin.



02. REGULAR .plugin METADATA
============================

The loader reads metadata through AST. Use top-level literal assignments, not values calculated from functions, environment variables, f-strings, concatenation, or another module.
Supported keys: __id__, __name__, __description__, __author__, __version__, __icon__, __app_version__, __sdk_version__, __requirements__.
Required: __id__ and __name__.
__id__: 2–32 characters, starts with a Latin letter, contains Latin letters, digits, _ or -. Prefer snake_case without hyphens for compatibility with Elyx.
__description__: basic Markdown. __author__: text or @handle. __version__: defaults to 1.0. __icon__: StickerPackShortName/index, e.g. exteraPlugins/1.
__app_version__: expression using >=, <=, ==, >, <. __sdk_version__: SDK requirement.
Legacy __min_version__ is accepted as __app_version__ = ">=..."; avoid it in new examples unless necessary.
__requirements__: a list of PEP 508 requirement strings, e.g. ["tinydb>=4.8"]. Do not substitute the comma-separated requirements string used by Elyx.
Define one concrete plugin-owned BasePlugin subclass. Helpers and hook classes may exist outside it; "all code must be inside BasePlugin" is incorrect.
Metadata and utility declarations are allowed at module scope, but start persistent work in on_plugin_load, not at import time.



03. BASEPLUGIN: LIFECYCLE, STORAGE, EVENTS
==========================================

Import: from base_plugin import BasePlugin, AppEvent, HookResult, HookStrategy.
on_plugin_load(): enabling or restoring at startup; register hooks, menus, and observers.
on_plugin_unload(): disabling/shutdown; stop your threads, sockets, timers, listeners, observers, and workers; close files and dialogs; release references.
on_app_event(event_type): AppEvent.START, STOP, PAUSE, RESUME.
Do not assume unload is guaranteed on a process crash; persist important data promptly.
Do not register hooks repeatedly from create_settings. Make initialization idempotent; a partially failed load must also unload safely.

get_setting(key, default=None)
set_setting(key, value, reload_settings=False)
export_settings()
import_settings(settings, reload_settings=True)
Use reload_settings=True for changes to row structure/visibility, not for every write.
Use stable keys and defaults. Do not reset settings on every load. Consider migrating old values on update.
Settings are for small values, not huge caches or secure secret storage.
