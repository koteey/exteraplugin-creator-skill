10. LOGGING
===========

self.logger uses logcat tag plugin.<id>. Example: adb logcat -s plugin.my_plugin.
Levels: LogLevel.VERBOSE, DEBUG, INFO, WARNING, ERROR, OFF.
logger.verbose/debug/info/warning/error(msg, *args, exc_info=None, stacklevel=1)
logger.exception(msg, *args, stacklevel=1): use inside except; includes the traceback.
logger.log(level, msg, *args, exc_info=None, stacklevel=1)
logger.dump(obj, label=None, level=DEBUG, depth=2, max_items=20, stacklevel=1)
logger.timed(label, level=DEBUG): context manager; exceptions continue propagating.
logger.is_enabled_for(level)
logger.child(name)
logger.add_handler(handler); logger.remove_handler(handler) -> bool.
from log_utils import get_logger, dump, LogLevel, LogRecord.
get_logger(__name__) in an Elyx helper module gives a child logger; dump(obj, depth=2, max_items=20) returns str.
Developer mode defaults to DEBUG+; otherwise INFO+. logger.level = None restores inherited/default level; str/int levels are accepted.
In hot paths pass formatting arguments, e.g. debug("chat %s", chat_id), instead of expensive f-strings.
A child inherits the level until explicitly overridden. Handlers receive LogRecord after level filtering, synchronously on the logging thread; do not block, and dispatch UI work to the UI thread.
LogRecord: level, tag, message, location, traceback, created, text.
Logging again inside a handler does not recursively traverse handlers. Handler exceptions are logged to pysdk. The host removes handlers and resets levels on unload.
For logger wrappers, stacklevel=2 points to the caller.
dump reads fields without calling properties/getters/__getattr__; Java hierarchy excludes static fields, some platform objects use toString; collections are truncated by max_items, with depth/cycle limits.
The logger splits long logcat entries at roughly 4 KB. Do not log tokens, private content, or personal data in releases.
android_utils.log and self.log are legacy; prefer self.logger in new code.
