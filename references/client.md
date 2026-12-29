07. CLIENT UTILITIES: REQUESTS, SEND, EDIT
==========================================

send_request(request, fn) accepts a TLRPC TLObject and Python callback(response, error); the SDK creates RequestDelegate. Returns a ConnectionsManager request ID. account= is supported with SDK 1.4.5.0+.
Example request: TLRPC.TL_messages_readMessageContents(); req.id.add(java.lang.Integer(message_id)). Check the TL_messages_affectedMessages response type and error.text.
Avoid raw requests when a suitable helper exists.

send_text(peer, text, replyToMsg=..., parse_mode=...)
send_photo(peer, photo_path, caption=..., high_quality=True, parse_mode=...)
send_document(peer, file_path, caption=...)
send_video(peer, video_path, caption=...)
send_audio(peer, audio_path, caption=...)
Helpers prepare SendMessageParams/media and invoke sending on the proper thread. Do not guess extra kwargs without checking the SDK.
Low-level send_message(params, parse_mode=None) takes a DICTIONARY, not send_message(**params).
Known keys: peer, message, caption, photo, document, path, replyToMsg, replyMarkup, params, notify, scheduleDate, ttl, hasMediaSpoilers, sendingHighQuality.
parse_mode is case-insensitive: html/markdown. The parser fills entities for message/caption.
Do not confuse peer IDs with account indexes. Check sending permissions, restrictions, and the actual destination dialog.

edit_message(message_obj, text=..., parse_mode=...)
edit_message(message_obj, file_path=..., text=...)
edit_message(message_obj, file_path=..., with_spoiler=True)
Requires a real org.telegram.messenger.MessageObject, not a message ID or a raw TLRPC.Message. An unsupported parse_mode raises ValueError.

Helpers:
get_last_fragment
get_account_instance
get_messages_controller
get_contacts_controller
get_media_data_controller
get_connections_manager
get_location_controller
get_notifications_controller
get_messages_storage
get_send_messages_helper
get_file_loader
get_secret_chat_helper
get_download_controller
get_notifications_settings
get_notification_center
get_media_controller
get_user_config
get_media_controller() is a global singleton with no account parameter; account-scoped helpers need the correct account.
Both get_last_fragment() and getParentActivity() may return None; check both.

NotificationCenterDelegate is a ready-made Python base class implementing the interface. Do not wrap it again in dynamic_proxy.
didReceivedNotification(self, id, account, args) receives a Java Object array (jarray(Object)).
center.addObserver(delegate, event_id); center.removeObserver(delegate, event_id).
Keep references to the delegate and the center/account used for registration; remove the observer on unload.
