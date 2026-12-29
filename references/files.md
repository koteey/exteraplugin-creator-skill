13. FILE UTILITIES AND FILESCONTROLLER
======================================

Directory helpers: get_plugins_dir(), get_cache_dir(), get_files_dir(), get_images_dir(), get_videos_dir(), get_audios_dir(), get_documents_dir(). They return absolute paths.
ensure_dir_exists(path) also creates parents.
list_dir(path=..., recursive=False, include_files=True, include_dirs=False, extensions=None).
write_file(path, content): writes text, overwriting existing content.
read_file(path): entire text or None on failure; the exception is logged.
write_file_bytes(path, bytes); read_file_bytes(path): bytes or None.
delete_file(path): True if deleted, otherwise False.
Do not write mutable data into bundled Elyx assets. Create a plugin-specific subdirectory, validate paths, prevent ../ traversal and uncontrolled large reads. Define cache limits and cleanup policy.

FilesController.register(FileInfo(...)) -> secret string.
FilesController.unregister(ext, secret). Retain the secret for removing the handler.
FileInfo: ext:str (e.g. "zip", without the dot), on_click(callback args), whitelist_places=[], blacklist_places=[], get_icon=None.
Whitelist and blacklist cannot be used together. get_icon is allowed only if FilesController.SUPPORT_ICONS.
Place: UNKNOWN, ChatActivity, FilteredSearchView, SharedMediaLayout, SearchDownloadsContainer, ChannelAdminLogActivity.
OnClickArgs: place, file, file_name, message, activity, parent_fragment. file is a Java File with getAbsolutePath().
Exceptions: ExtensionAlreadyRegistered, ExtensionNotRegistered, SecretInvalid.
Do not globally intercept zip/pdf without an explicit requirement; place restrictions minimize interference. Remove your registrations on unload and handle partially successful loads.



14. INTENTS
===========

Available in exteraGram 12.6.4 / code 66999+. from intents import IntentsManager as IM.
new_global_before_handler(callback, filters...) and new_global_after_handler(...) return HandlerHandle.
Filters: scheme (data.scheme), host (data.host), path (data.path, a leading / is added if missing), required_path_args_names, action, whitelist_flags, blacklist_flags, type, categories, priority.
path supports /user/{user_id}.
Despite its name, required_path_args_names means REQUIRED QUERY ARGUMENTS; ["id"] matches tg://chat?id=123.
whitelist_flags: all must be present; blacklist_flags: none may be present; categories: all must be present.
Priority is ascending: smaller values run first. Do not confuse this with menu priority.
Matching occurs on the Java side; only matching handler IDs reach Python.
Callback signature introspection supplies requested standard names intent, scheme, host, path, query_args, action, flags, type, categories; also query names and path variables.
**kwargs receives the complete named context. *args receives the standard bundle in the stated order. Named parameters and **kwargs may be combined.
Only a before handler returning exactly True stops remaining Python handlers and original Java processing via setResult(true). Other return values do not stop it. After handlers cannot cancel the original.
handle.unhandle() or IM.unhandle(handle.handler_id). An unknown ID raises IM.HandlerNotRegistered.
IM.parse(url) returns a dict with scheme and host; it may include path and query.
Store handles and remove them on unload. Do not intercept all Telegram links unnecessarily; validate arguments and do not treat URIs as trusted code sources.
