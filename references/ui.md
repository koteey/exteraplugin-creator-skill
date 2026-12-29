08. SETTINGS UI: ALL TYPES AND FACTORIES
========================================

create_settings(self) -> List[Any]: a list of dataclass instances from ui.settings.
Header(text): text is required.
Divider(text=...): optional caption.
Switch(key, text, default: bool): subtext, icon, on_change, on_long_click, link_alias.
Selector(key, text, default: int, items): icon, on_change, on_long_click, link_alias. The stored value is an index; validate its range.
Input(key, text, default optional str): subtext, icon, on_change, on_long_click, link_alias.
Text(text): subtext, icon, accent, red, on_click, on_long_click, create_sub_fragment, link_alias.
EditText(key, hint, default optional str): multiline, max_length, mask, on_change.
Custom: item, view, factory, factory_args, on_click, on_long_click, create_sub_fragment, link_alias.
Do not pass every parameter to every type: support depends on the dataclass.
on_change takes a bool, index, or str according to the item type. Text on_click usually receives a View. create_sub_fragment() returns List[Any]. link_alias is a deeplink alias.
Icons are client drawable names, not arbitrary emoji. red is destructive styling, not execution of a deletion.

Custom(item=UItem.asShadow(...)) uses a ready-made UItem.
Custom(view=android_view) is for a simple static/one-off View; use a factory for recycling.
SimpleSettingFactory is the recommended custom-row approach:
SimpleSettingFactory(create_view, bind_view, is_clickable=False, is_shadow=False, create_item=None, on_click=None, on_long_click=None, attached_view=None, equals=None, content_equals=None)
Custom(factory=Factory.instance.java).
create_view(context, list_view, current_account, class_guid, resources_provider) -> View: creates the skeleton, not bind-specific content.
bind_view(view, item, divider, adapter, list_view) -> None: populates current data.
create_item(plugin, setting, args) -> UItem
on_click(plugin, item, view) -> None
on_long_click(plugin, item, view) -> bool
attached_view(list_view, view, item) -> None
equals(a, b) -> bool
content_equals(a, b) -> bool
Without create_item a default UItem is created; without equals/content_equals, client UItem comparison is used.
The factory is callable: Factory(link_alias="preview") or Factory("Pack", 0); positional values are stored in factory_args.
Create a factory once and reuse it. Do not generate one on every create_settings call: registration and callbacks live until unload.
Call a temporary factory.release() only when no settings page displays it.
For a low-level Java CustomSetting.Factory subclass, use Class Proxy; pass .java when a Java instance is expected.
The sticker example uses BackupImageView, LayoutHelper, MediaDataController.setPlaceholderImageByIndex. Do not copy selectedAccount into background-account handling without checking context.
Do not unnecessarily implement nested settings as arbitrary Android Fragments: create_sub_fragment returns SDK settings rows.



09. MENUS
=========

from base_plugin import MenuItemData, MenuItemType.
self.add_menu_item(MenuItemData(...)) returns an item ID; self.remove_menu_item(item_id).
The host automatically removes menu items on unload.
MenuItemData: menu_type, text, on_click are required; optional stable str item_id; optional drawable icon; optional subtext; optional MVEL condition; int priority (larger values are usually higher).
MenuItemType: MESSAGE_CONTEXT_MENU, DRAWER_MENU, MAIN_MENU, CHAT_ACTION_MENU, PROFILE_ACTION_MENU.
on_click receives a dict, not an Android View. Do not confuse it with a Text settings callback.
Possible context keys: account, context, fragment, dialog_id, user, userId, userFull, chat, chatId, chatFull, encryptedChat, message, groupedMessages, botInfo.
The available set depends on the menu/screen. Use get(); do not require all keys at once. During development log keys without exposing unnecessary data.
message may be a MessageObject. For groupedMessages, the click may refer to a media group.
Use a valid condition for visibility or safe callback checks. Do not confuse menu priority with IntentsManager's ascending priority.



15. ALERT DIALOG BUILDER AND BULLETINS
======================================

from ui.alert import AlertDialogBuilder.
Constructor(context, progress_style=ALERT_TYPE_MESSAGE, resources_provider=None).
Obtain the Activity through a valid fragment.getParentActivity(); check for None. All dialog operations belong on the UI thread.
Types: ALERT_TYPE_MESSAGE, ALERT_TYPE_LOADING (determinate), ALERT_TYPE_SPINNER.
Content: set_title(title), set_message(message), set_message_text_view_clickable(bool), set_view(view, height=-2), set_items(items, listener=None, icons=None).
Buttons: set_positive_button, set_negative_button, set_neutral_button(text, listener=None); callback(builder, which).
make_button_red(button_type); BUTTON_POSITIVE/NEGATIVE/NEUTRAL.
Listeners: set_on_back_button_listener(callback(builder, which)); set_on_dismiss_listener(callback(builder)); set_on_cancel_listener(callback(builder)).
Appearance: set_top_image(res_id, background_color), set_top_drawable(drawable, background_color), set_top_animation(res_id, size, auto_repeat, background_color, layer_colors=None), set_dim_enabled, set_dialog_button_color_key, set_blurred_background(blur, blur_behind_if_possible=True).
Prefer set_cancelable and set_canceled_on_touch_outside after create/show.
create() -> builder; show() -> builder; dismiss(); get_dialog() -> AlertDialog or None after release; get_button(type) after create/show; set_progress(0..100) for loading.
One builder represents one dialog. Do not show it again after dismissal; create a new builder.

from ui.bulletin import BulletinHelper.
All show_* methods dispatch to the UI thread themselves; an extra wrapper is unnecessary.
show_info(message, fragment=None)
show_error(message, fragment=None)
show_success(message, fragment=None)
show_simple(text, icon_res_id, fragment=None)
show_two_line(title, subtitle, icon_res_id, fragment=None)
show_with_button(text, icon_res_id, button_text, on_click, fragment=None, duration=DURATION_PROLONG): on_click() receives no View.
show_undo(text, on_undo, on_action=None, subtitle=None, fragment=None): on_action runs after the delay if undo was not pressed.
show_copied_to_clipboard(message=None, fragment=None)
show_link_copied(is_private_link_info=False, fragment=None)
show_file_saved_to_gallery(is_video=False, amount=1, fragment=None)
show_file_saved_to_downloads(file_type_enum_name="UNKNOWN", amount=1, fragment=None)
Durations: SHORT=1500, LONG=2750, PROLONG=5000 ms.
Icons are org.telegram.messenger.R.raw resources, not invented names; verify target-build availability.
Fragment fallback: provided fragment, safe LaunchActivity fragment, bulletin bottom sheet, global factory. Do not create an Activity merely to display a bulletin.



16. TEXT FORMATTING
===================

from extera_utils.text_formatting import parse_text.
parse_text(text, parse_mode="HTML", is_caption=False) -> dict:
message or caption (is_caption=True), entities:list[TLRPC.MessageEntity].
For ordinary send helpers use parse_mode; raw parsing is for manual entity handling.
HTML: b/strong, i/em, u, s/del/strike, a href, code, pre language, spoiler/tg-spoiler, blockquote (expandable/collapsed), emoji id.
The Markdown page lists *bold*, _italic_, __underline__, ~strike~, ||spoiler||, inline code, fenced blocks/language, [text](url), ![alt](tg://emoji?id=...), > quote, **> expandable quote.
Some examples on other pages show **bold** and __Italic__. Do not mix incompatible conventions without parser tests; prefer documented HTML and entity tests for precise formatting.
TLEntityType: CODE, PRE, STRIKETHROUGH, TEXT_LINK, BOLD, ITALIC, UNDERLINE, SPOILER, CUSTOM_EMOJI, BLOCKQUOTE.
RawEntity contains intermediate offset, length, url, language, document_id, collapsed.
Do not assume Python Unicode len is sufficient for manually calculating Telegram entity offsets without checking UTF-16 requirements. Escape user values for the chosen markup; do not insert untrusted HTML as your own markup.
