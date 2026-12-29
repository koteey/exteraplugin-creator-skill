24. TROUBLESHOOTING AND TELEGRAM SOURCE MAP
===========================================

Archive not recognized: check .elyx extension, complete ZIP, and engine support; an encrypted archive requires an installer password.
Metainfo not found: check root/refmap path and a valid nonempty mapping.
Invalid Elyx ID: ASCII letters/digits/underscore, 2..32, no hyphen.
Main file not found: exact case, root-relative path; omitting main only discovers root main.py.
No subclass: expose one concrete BasePlugin subclass at import time.
Import failure: check local paths/init/relative imports, reserved roots, dynamic elyx.import_module, and Python 3.11 pyc.
assets import fails: use a valid declared/discovered directory; access optional assets via get_environment().get.
Asset lookup fails: check full filenames, punctuation normalization, collisions.
strings import fails: no values loaded, invalid path, invalid UTF-8 YAML/JSON; always include English.
Translation returns the key: missing locale/English value; mismatched formatting kwargs.
Settings do not refresh: check matching keys; use reload_settings for structure-dependent updates.
PIP fails: spelling/version/network/pure-Python availability/conflicts/ABI.
Old wheel used: change filename stem/version.
Reload cannot find the plugin: installed and loaded, matching ID, get_elyx_plugins, ADB port 42690.
Reload succeeds but behavior stays old: workers/listeners/monkey patches/shared caches/generated files; restart for diagnosis, then fix cleanup.
Works on reload but not from archive: missing ignored files or wrapper directory.
Bug reports: app/SDK/Elyx/Android/ABI, metadata/refmap, minimal archive, complete traceback, and whether failure occurs on clean install/enable/reload/update. Redact private information.

Source root TMessagesProj/src/main/java/:
org/telegram/ui/LaunchActivity.java — initialization and links.
org/telegram/ui/ProfileActivity.java — profiles.
org/telegram/ui/ChatActivity.java — chat.
org/telegram/messenger/MessageObject.java — TLRPC.Message wrapper.
org/telegram/ui/Cells/ChatMessageCell.java — rendering.
org/telegram/messenger/AndroidUtilities.java — helpers.
org/telegram/messenger/MessagesController.java — state/requests.
org/telegram/messenger/MessagesStorage.java — database; do not arbitrarily write to the client database without verified schema/transactions.
org/telegram/messenger/SendMessagesHelper.java — sending/media.
org/telegram/ui/Components/BulletinFactory.java — bulletins.
org/telegram/ui/ActionBar/AlertDialog.java — dialogs.
org/telegram/tgnet/ — TLRPC and additional models.
Exact hook signatures require source for the target client build, not an arbitrary upstream Telegram version.
