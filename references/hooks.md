04. EVENT HOOKS AND HOOKRESULT
==============================

Registration: self.add_hook(name, match_substring=False, priority=0); self.add_on_send_message_hook(priority=0).
Defining a callback alone is insufficient: register its corresponding hook.
Callbacks:
pre_request_hook(self, request_name, account, request) -> HookResult
post_request_hook(self, request_name, account, response, error) -> HookResult
on_update_hook(self, update_name, account, update) -> HookResult
on_updates_hook(self, container_name, account, updates) -> HookResult
on_send_message_hook(self, account, params) -> HookResult

HookStrategy.DEFAULT: continue without changes.
CANCEL: stop the operation.
MODIFY: use the modified object.
MODIFY_FINAL: use the modified object and stop further plugin processing of the event.
Corresponding HookResult fields: request, response, update, updates, params. For outgoing messages return HookResult(strategy=HookStrategy.MODIFY, params=params).
Return HookResult() on untouched paths. Do not return a bool instead of an event-hook result.
Documented names include TL_messages_setTyping, TL_messages_setEncryptedTyping, TL_account_updateStatus, TL_updateNewMessage, TL_updates, TL_messages_sendMessage. Do not invent TL names.
Check error before using response. Do not assume params.message always exists: media-only sends pass through the hook too.
Parse commands by the first token: .hello and .helloworld must differ. Use split(maxsplit=1) to preserve names containing spaces. When changing text, handle entities; do not leave old formatting offsets attached to new text.
Do not use MODIFY_FINAL without justification: it affects other plugins' compatibility.
For a local command with a background result, plan cancellation, resending, recursion protection, and deduplication. Do not accidentally send the user's command to the chat.



05. MULTI-ACCOUNT — MANDATORY
=============================

All logged-in accounts may keep receiving events even when not selected in the UI. The callback's account argument identifies the event source; selectedAccount is not a substitute.
SDK >=1.4.5.0:
client = self.client(account)
client.get_user_config()
client.get_messages_controller()
client.send_text(peer, text)
Alternatively: get_messages_controller(account), send_text(peer, text, account=account).
Outside BasePlugin: from client_utils import get_client; get_client(account).
get_hook_account() returns the scoped account or None. self.client() without an argument follows this scope.
Scope surrounds hooks, run_on_queue tasks scheduled from them, and send_request callbacks, BUT ordinary client_utils helpers without account still use the selected UI account. Do not assume automatic rerouting.
The SDK warns about a mismatch once per helper. This is a real routing bug, not noise.
To intentionally select the UI account: account=get_selected_account().
NotificationCenterDelegate is not automatically scoped: use get_client(account) inside didReceivedNotification.
Below SDK 1.4.5.0, do not pass a nonexistent account keyword. Raise the requirement or implement a separately verified compatible path. Never silently fall back to another account.



06. ANDROID AND THREADING
=========================

from android_utils import run_on_ui_thread, R, OnClickListener, OnLongClickListener, copy_to_clipboard.
run_on_ui_thread(func, delay=0): an ordinary Python callable, delay in milliseconds; automatically wraps it in Runnable.
R(fn): Java Runnable for APIs explicitly requiring one, e.g. view.post(R(fn)).
OnClickListener(fn): callable(view).
OnLongClickListener(fn): callable(view) -> bool; True consumes the event, False continues processing.
copy_to_clipboard(text): copies text and shows the standard copied bulletin on success.
UI mutations, dialogs, adapters, and view creation/modification belong on the UI thread. Network, files, and heavy parsing belong on a background queue.
run_on_queue(func) uses PLUGINS_QUEUE; run_on_queue(func, queue_name, delay_ms).
client_utils queue constants:
STAGE_QUEUE="stageQueue"
GLOBAL_QUEUE="globalQueue"
CACHE_CLEAR_QUEUE="cacheClearQueue"
SEARCH_QUEUE="searchQueue"
PHONE_BOOK_QUEUE="phoneBookQueue"
THEME_QUEUE="themeQueue"
EXTERNAL_NETWORK_QUEUE="externalNetworkQueue"
PLUGINS_QUEUE="pluginsQueue"
get_queue_by_name(name) returns the raw Java DispatchQueue.
Never sleep on the UI thread/in a hook. Shared queues are not for infinite blocking loops. HTTP requires timeouts, response-size limits, and offline/error handling.
After background completion, check that the plugin is still loaded and the Activity/fragment is alive. Protect shared state, reject stale results, and do not update a closed screen.
