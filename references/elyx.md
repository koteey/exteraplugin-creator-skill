18. ELYX: STRUCTURE, REFMAP, METADATA
=====================================

The ZIP root contains refmap.yaml, refmap.yml, or refmap.json. YAML is recommended. Put project contents at the archive root, without a wrapper directory.
Runtime refmap keys: main, metainfo, assets, strings, wheels. All paths are root-relative and case-sensitive on Android.
main: entry .py; if omitted, root main.py is discovered. Expose one plugin-owned BasePlugin subclass in the entry module: the engine instantiates the first one found.
metainfo: YAML/JSON/Python metadata file; if omitted, root metainfo.yaml/yml/json.
assets: a directory; root assets/ may be discovered if omitted. strings: a locale file or directory. wheels: a directory of bundled .whl files.
Explicit directories must exist. For ZIP validation include actual directory entries, not only descendant files.
Unknown runtime keys are ignored but remain accessible through refmap; the builder-only elyxbuilder key points to the configuration folder.
Installed paths under plugins/ElyxPlugins/<id>, elyx_local_libs/<id>, and archives are private implementation details, not import paths.

Elyx metadata keys: id, name, description, author, version, icon, min_version, app_version, sdk_version, requirements, requires.
id/name are required; defaults: description="Description not provided", author="Unknown author", version="1.0.0", requires={}.
id: 2–32 ASCII letters/digits/underscores. HYPHENS ARE FORBIDDEN in Elyx, although regular plugin metadata allows them. Prefer an initial letter for a compatible scheme. A stable ID owns settings/state/dependencies; changing the ID creates a different plugin.
Quote version strings. Match app/SDK constraints to the APIs actually used and verified. min_version is legacy.
Description supports Markdown and {localized_key}; current locale -> en -> key name.
requirements is a comma-separated string, e.g. "tinydb>=4.8, requests>=2.32", NOT the regular __requirements__ list.
requires maps plugin_id to an optional installer link; a key may include a minimum version: "shared_runtime (2.1.0)". The dependency must be installed and enabled.
Double-underscore keys are normalized in explicit metadata, but new projects should use plain names.
from elyx import metainfo, refmap; undocumented generated metadata keys are read-only implementation details.



19. ELYX: IMPORTS AND PUBLIC API
================================

Plugin modules are isolated under ElyxPlugins.<plugin_id>.*; do not hard-code this physical namespace.
Ordinary local imports such as from src.feature import ... and relative imports are allowed. __init__.py is recommended for IDE support; namespace directories are supported.
Dynamic local imports: from elyx import import_module; import_module(name, package=None). Local resolution first, then ordinary fallback. Do not use context-free importlib.import_module for dynamic local imports.
Supported: .py/.pyc/packages with __init__.py/__init__.pyc. .pyc magic must match Python 3.11; bytecode does not protect secrets.
JSON/YAML/YML/TXT can be imported as data modules when the stem is valid. JSON/YAML fields support attribute/item/get access; TXT provides .content.
Reserved roots: android, androidx, base_plugin, client_utils, com, de, elyx, hook_utils, importlib, java, org, ui. Do not shadow json/pathlib/typing.
Reload clears the local namespace/caches, not shared third-party monkey patches or process-global state.

Use only the public elyx facade, not engine/importer/installer internals.
Dynamic environment: settings is always present; metainfo/refmap after successful loading; assets only for a valid directory; strings only when values were loaded. Dynamic values are NOT in __all__; do not rely on import *.
get_environment() -> dict; raises RuntimeError outside Elyx. For optional resources use environment.get(...).
Public __all__:
Asset, AssetNotFoundException, Assets, AssetsDirNotFoundException,
Callback, Callback2, Callback3, CallbackReturn,
LazyDict, OnClickListener, Runnable, SettingsController, Strings,
gen, gen2, get_environment, import_module, mvel_execute.

OnClickListener(callback) implements View.OnClickListener; Runnable(callback) implements java.lang.Runnable.
Callback/Callback2/Callback3 are Utilities.Callback variants using run; CallbackReturn returns the Python value.
Extra constructor arguments are appended to Java callback arguments, e.g. OnClickListener(fn, "save") invokes fn(view, item_id).
Callback exceptions are logged and do not cross the Java boundary.
gen(java_class, method_name, return_value=False, default_value=None): cached one-method proxy class; default_value applies only with return_value=True and is used on exceptions.
gen2(java_class, return_value=False, **methods): multi-method interface proxy.
mvel_execute(script, data, to_type=None, java_instance=None): compiled/cached expression; data is a Python dict or Java HashMap, to_type requests conversion, java_instance supplies this.
LazyDict allows attribute access; a missing attribute raises KeyError, not AttributeError.
Do not import elyx in a regular .plugin unless an Elyx environment actually exists.



20. ELYX: ASSETS
================

Assets(dir_path): collection supporting get/item/attribute access, nested directories, contains/iteration/len; .parent, .dir_path.
assets.logo, assets["logo"], assets.get("logo"); explicit assets["logo.svg"]; nested assets.icons.add, assets["icons/add"].
Normalized stem: punctuation becomes underscores; filename-stem matches can collide. For logo.svg/logo.png, use full names rather than relying on accidental resolution.
A missing get also raises AssetNotFoundException; it does not have dict.get semantics.
Asset(dir_path, filename, name): .name, .filename, .ext (without dot), .path pathlib.Path, .path_str str, .java_file Java File.
content_bytes(), content_string(), content_json(), content_yaml(), content(). content parses json/yaml/yml, otherwise tries UTF-8 and then bytes as a fallback.
to_image_location(), to_drawable() (Drawable.createFromPath), to_bitmap_drawable(width=32,height=32), to_lottie_drawable(width=32,height=32), to_svg_drawable(width=None,height=None), to_svg_thumb(color_key,alpha), to_svg_bitmap(width=32,height=32,white=False).
Bitmap dimensions are pixels; Lottie dimensions are density-converted. SVG with both dimensions produces a scaled BitmapDrawable.
Asset.from_path(path) accepts str/Path/java.io.File.
Asset.temp_asset_from_url(url, filename) performs SYNCHRONOUS network/file work; call only on a background queue.
Exceptions: AssetNotFoundException, AssetsDirNotFoundException, ValueError for an invalid asset directory.
Treat bundled resources as read-only in plugin design; store mutable data through data/cache helpers.
