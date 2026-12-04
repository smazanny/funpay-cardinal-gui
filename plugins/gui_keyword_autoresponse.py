from __future__ import annotations
import json
import os
import time
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from cardinal import Cardinal
    from FunPayAPI.updater.events import NewMessageEvent

NAME = "GUI Keyword AutoResponse"
VERSION = "1.0"
DESCRIPTION = "Умный автоответ по ключевым словам внутри фразы (настраивается из панели FunPay Cardinal GUI)."
CREDITS = "smazanny"
UUID = "a7e3c914-8b2f-4d6e-9c1a-5f0b2d8e4a31"
SETTINGS_PAGE = False

_LAST_REPLY: dict[tuple[int, int], float] = {}
_CFG_PATH = os.path.join("configs", "gui_keywords.json")


def _load_rules() -> list[dict]:
    if not os.path.isfile(_CFG_PATH):
        return []
    try:
        with open(_CFG_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except Exception:
        return []


def on_new_message(cardinal: Cardinal, event: NewMessageEvent, *args):
    msg = event.message
    if not msg or not msg.text:
        return
    if msg.author_id == cardinal.account.id or msg.author_id == 0:
        return

    text_low = msg.text.lower()
    rules = _load_rules()
    now = time.time()

    for idx, rule in enumerate(rules):
        if not rule.get("enabled"):
            continue
        raw_kw = str(rule.get("keywords", "")).strip()
        resp = str(rule.get("response", "")).strip()
        if not raw_kw or not resp:
            continue
        cooldown = int(rule.get("cooldown", 120) or 120)
        keywords = [k.strip().lower() for k in raw_kw.split("|") if k.strip()]
        if any(k in text_low for k in keywords):
            key = (msg.chat_id, idx)
            if now - _LAST_REPLY.get(key, 0) < cooldown:
                return
            _LAST_REPLY[key] = now
            cardinal.send_message(msg.chat_id, resp, msg.chat_name)
            return


BIND_TO_NEW_MESSAGE = [on_new_message]
BIND_TO_DELETE = None
