23. ELYXBUILDER, DEVSERVER, AND RELEASE
=======================================

ElyxBuilder is optional; manual ZIP creation is acceptable.
CLI requires Python >=3.10; compiled builds specifically require Python 3.11.
python -m pip install --upgrade ElyxBuilder
elyb --version
elyb --help
elyb new
elyb new --gen --name "My Plugin" --author myname --zipformat elyx
Generation requires name/author; the generated ID author_PluginName is truncated to <=32 characters. Check the ID, constraints, locales, and generated paths.
Run builds from the refmap directory:
elyb build --ast --verbose --no-folder
elyb build --compile 2 --verbose --no-folder
Short form: elyb build -c 2 -v -nf.
--ast and --compile are incompatible; compilation already parses the source.
Builds go to builds/. --no-folder excludes the .elyxbuilder configuration.
Flags: -v/--verbose, -a/--ast, -c [LEVEL]/--compile [LEVEL] with levels 0/1/2, -r/--reset, -nf/--no-folder, --no-assets(optionalAssets), -ni/--no-info, -sv VERSION [APPEND], -sc PACKAGE [NAME]. Check advanced flags against elyb build --help for the installed version.
elyb watch 10 --args "--ast -v -nf": polling interval in seconds, P pauses, Q quits; uses the configured extension for the latest archive. Watch does NOT install on the device.
elyb cached; elyb build --compile --reset.
elyb add-ignore "path" --all/--no-assets/--compile maps to ignoreAll/optionalAssets/compilationIgnore.
elyb del-ignore 0 --all uses a zero-based index.
elyb stats builds/lines/size/files; --all, --additional DIR... together with all.
Do not deliver the builder's default .eaf: configure zipformat elyx or otherwise ensure the final artifact is .elyx.

DevServer listens on loopback 127.0.0.1:42690. Development use only: it can install/rewrite/enable/disable/delete code.
adb devices
adb forward tcp:42690 tcp:42690
adb forward --remove tcp:42690 (if the forwarding must be recreated)
The protocol uses consecutive UTF-8 JSON objects: @ is the command, # is a unique request ID; responses match #. Do not assume HTTP.
Core: ping; get_plugins; enable_plugin/disable_plugin/reload_plugin/remove_plugin(plugin_id); write_plugin(plugin_id,content as a full Python-source JSON string); start_debugger(host,port,platform); stop_debugger(platform).
Platforms: vscode/pycharm. The debugger uses a separate port, e.g. 5678. IDE pathMappings: localRoot -> /data/user/0/com.exteragram.messenger/files/plugins. Forward/reverse depends on debugger connection direction.
Elyx: elyx_ping, get_elyx_plugins, elyx_compare_folder, elyx_changes. data is base64(zlib(JSON)).
The initial archive must have been installed/enabled at least once, with a matching ID.
elyx_dev_client.py is NOT bundled with the SDK; do not invent CLI flags. Use --help for that client's specific version.
Changes payload: plugin_id plus changes; event # is created/modified/deleted/moved, path is relative, is_directory indicates directories; created/modified content contains base64 bytes; moved uses dest_path. Response includes success/errors after unload/cache clearing/reload.
Client requirements: timeouts, request IDs, complete errors, debouncing, cache ignores, reconnection.

Release checks: root refmap; verified paths; directory entries; exclude .git, builds, .elyx/cache, __pycache__, desktop virtual environments, keys, and logs.
Test clean archive installation, default locale/English fallback, offline dependencies, disable-enable, and update from the previous version. Do not test only live reload.
Compiler level 2 removes asserts/docstrings: do not use assert for mandatory input validation. Bytecode is not encryption.
