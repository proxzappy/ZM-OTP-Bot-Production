import asyncio
import hashlib
import html
import inspect
import json
import logging
import os
import random
import re
import sqlite3
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from typing import Any, Dict, List, Optional, Set, Tuple
from urllib.parse import urlparse

import phonenumbers
import requests
from telegram import (
    Bot, InlineKeyboardButton, InlineKeyboardMarkup, Update,
    CopyTextButton, error as telegram_error, ReplyKeyboardMarkup,
    KeyboardButton
)
from telegram.ext import (
    Application, CallbackQueryHandler, CommandHandler, ContextTypes, filters,
    MessageHandler, ApplicationHandlerStop
)
from telegram.request import HTTPXRequest
from telethon import TelegramClient, events
from telethon.sessions import StringSession

BOT_TOKEN = "8820725657:AAGMjRozpfWv-_F8RXwdYd-XtMwxq11PthA"
BOT_NAME = "ᴢᴍ ᴏᴛᴘ ʙᴏᴛ"
BOT_URL = "https://t.me/zm_wa_otp_bot"
ADMIN_USER_ID = 7681558495
DEVELOPER_URL = "https://t.me/zm_supportx"
DEV_NAME = "PROFESSOR ZAPPY MODS"
OTP_GROUP_IDS = [-1003932522796]
NUMBERS_GROUP_ID = -1004421385431
TG_CHANNEL_URL = "https://t.me/oldzappy"
WHATSAPP_CHANNEL_URL = "https://whatsapp.com/channel/0029Vb8wlKRK0IBfMz9V0H0X"
SUPPORT_GROUP_URL = "https://t.me/old_zappy_support"
OTP_GROUP_URL = "https://t.me/zm_bot_otps"
NUMBER_UPDATES_URL = "https://t.me/zm_number_updates"
JOIN_IMAGE_URL = "https://i.postimg.cc/3RZvHTGh/Neon-ZM-OTP-Bot-Promo-Banner.png"

SERVICE_API_URL = ""
SERVICE_API_KEY = os.getenv("SERVICE_API_KEY", "") or "6ea5538433e99809eb5df652b626f17e32529b75"
AUTO_SOURCE_URL = "http://194.233.72.254:8088"
AUTO_SOURCE_TOKEN = "0MVb52qSEVZMeQgqGv_MxvP980Ur3Vy2"
AUTO_POLL_INTERVAL = 2
AUTO_LAST_ID_FILE = "auto_last_id.json"
SERVICE_HTTP_TIMEOUT = 15

FORWARDER_BOT_TOKEN = "8929869047:AAHz7mYzgMwNvoXZdtNMTOC7nc1TYq2KG9I"
FORWARDER_BOT_NAME = "ᴢᴍ ꜰᴏʀᴡᴀʀᴅᴇʀ ʙᴏᴛ"

COHERE_API_KEY = "h1a50HLZiJSGV3L2HsMcDtfIZmj1hRRmHROJguxE"
COHERE_MODEL = "command-a-03-2025"
COHERE_URL = "https://api.cohere.com/v2/chat"

USERBOT_API_ID = 2040
USERBOT_API_HASH = "b18441a1ff607e10a989891a5462e627"

WATCH_GROUPS = []

FETCH_INTERVAL = 300
MAX_DEBUG_FILE_BYTES = 1 * 1024 * 1024
MAX_DEBUG_READ_BYTES = 100 * 1024
OTP_QUEUE_MAXSIZE = 50000
OTP_PROCESS_MAXSIZE = 50000
OTP_DEDUP_WINDOW = 300
CLONE_OTP_DEDUP_WINDOW = 300
OTP_BATCH_DELAY = 0.0
UNKNOWN_RATE_LOCK_SECONDS = 86400

DB_FILE = "numbers.db"
USERS_FILE = "users.json"
OTP_STORE_FILE = "otp_store.json"
LOG_FILE = "forwarder.log"
CONFIG_FILE = "config.json"
CLONES_FILE = "clones.json"
USERBOT_DEBUG_FILE = "userbot_debug.jsonl"
EXCHANGE_STORE_FILE = "exchange_store.json"
WITHDRAWALS_FILE = "withdrawals.json"

DEFAULT_OTP_REWARD_PKR = 0.0035
EXCHANGE_REWARD_PKR = 0.0005
USD_TO_PKR = 276.0
MIN_WITHDRAW_PKR = 276.0
MIN_WITHDRAW_USD = 1.0
BINANCE_NETWORKS = ["BSC (BEP20)", "TRC20", "ERC20"]
CURRENCY_SYMBOLS = {"PKR": "₨", "USD": "$"}
DEFAULT_CURRENCY = "PKR"

CONNECT_TIMEOUT = 30.0
READ_TIMEOUT = 30.0
WRITE_TIMEOUT = 30.0
POOL_TIMEOUT = 30.0

REPLY_GET_NUMBER = "📱 ɢᴇᴛ ɴᴜᴍʙᴇʀ"
REPLY_CLONE = "⚡ ᴄʟᴏɴᴇ ʙᴏᴛ"
REPLY_SUPPORT = "🎧 ꜱᴜᴘᴘᴏʀᴛ"
REPLY_HELP = "📚 ʜᴇʟᴘ"
REPLY_TRAFFIC = "📈 ᴛʀᴀꜰꜰɪᴄ"
REPLY_SEARCH = "🔍 ꜱᴇᴀʀᴄʜ ᴏᴛᴘ"
REPLY_PROFILE = "👤 ᴘʀᴏꜰɪʟᴇ"
REPLY_REFERRAL = "🎁 ʀᴇꜰᴇʀʀᴀʟ"
REPLY_EXCHANGE = "🔄 ᴇxᴄʜᴀɴɢᴇ ɴᴜᴍʙᴇʀ"
REPLY_EXCHANGE_PANEL = "🎛 ᴇxᴄʜᴀɴɢᴇ ᴘᴀɴᴇʟ"
REPLY_KB_TEXTS = {
    REPLY_GET_NUMBER, REPLY_CLONE, REPLY_SUPPORT, REPLY_HELP,
    REPLY_TRAFFIC, REPLY_SEARCH, REPLY_PROFILE, REPLY_REFERRAL,
    REPLY_EXCHANGE, REPLY_EXCHANGE_PANEL
}

DEFAULT_CLONE_FEATURES = {
    "show_clone_btn": True,
    "services_active": True,
    "help_full": True,
    "traffic_visible": True,
    "support_visible": True,
    "search_otp": True,
}

LOADING_FRAMES = [
    "🌐 𝙸𝚗𝚒𝚝𝚒𝚊𝚕𝚒𝚣𝚒𝚗𝚐: ▱▱▱▱▱▱▱▱▱▱ 0%",
    "🔗 𝙲𝚘𝚗𝚗𝚎𝚌𝚝𝚒𝚗𝚐 𝚂𝚎𝚛𝚟𝚎𝚛: ▰▰▱▱▱▱▱▱▱▱ 20%",
    "📥 𝙻𝚘𝚊𝚍𝚒𝚗𝚐 𝙿𝚘𝚘𝚕: ▰▰▰▰▱▱▱▱▱▱ 40%",
    "⚡ 𝙰𝚕𝚕𝚘𝚌𝚊𝚝𝚒𝚗𝚐 𝙽𝚞𝚖𝚋𝚎𝚛: ▰▰▰▰▰▰▱▱▱▱ 60%",
    "🛡️ 𝚂𝚎𝚌𝚞𝚛𝚒𝚗𝚐 𝚂𝚎𝚜𝚜𝚒𝚘𝚗: ▰▰▰▰▰▰▰▰▱▱ 80%",
    "🚀 𝙳𝚘𝚗𝚎: ▰▰▰▰▰▰▰▰▰▰ 100%",
]

WELCOME_TEXT = (
    f"✨ <b>ᴡᴇʟᴄᴏᴍᴇ ᴛᴏ {BOT_NAME}</b> ✨\n"
    f"━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
    f"🎯 <b>ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴏᴛᴘ ꜱᴏʟᴜᴛɪᴏɴ</b>\n\n"
    f"📡 ɢᴇᴛ ʀᴇᴀʟ ᴠɪʀᴛᴜᴀʟ ɴᴜᴍʙᴇʀꜱ ꜰᴏʀ ᴀɴʏ ꜱᴇʀᴠɪᴄᴇ\n"
    f"🔐 ʀᴇᴄᴇɪᴠᴇ ᴏᴛᴘꜱ ɪɴꜱᴛᴀɴᴛʟʏ ᴡɪᴛʜ 99% ꜱᴜᴄᴄᴇꜱꜱ\n"
    f"💎 ᴘʀᴇᴍɪᴜᴍ Qᴜᴀʟɪᴛʏ • ꜰᴀꜱᴛ ᴅᴇʟɪᴠᴇʀʏ • ʀᴇʟɪᴀʙʟᴇ\n\n"
    f"━━━━━━━━━━━━━━━━━━━━━━━━\n"
    f"🚀 <b>ᴘʀᴇᴍɪᴜᴍ ᴏᴛᴘ ʙᴏᴛ</b>\n"
    f"👨‍💻 <b>ᴅᴇᴠᴇʟᴏᴘᴇᴅ ʙʏ:</b> <a href='{DEVELOPER_URL}'>{DEV_NAME}</a>"
)

_HAS_STYLE = "style" in inspect.signature(InlineKeyboardButton.__init__).parameters

NON_SERVICE_SOURCES = ("ZM-OTP-Service",)

EXCHANGE_SERVICES = [
    "WhatsApp", "Telegram", "Instagram", "Facebook", "Google",
    "TikTok", "Netflix", "Twitter", "Discord", "Signal",
    "Binance", "PayPal", "Uber", "Indrive", "Amazon",
    "Microsoft", "Apple", "Snapchat", "LinkedIn", "Wise",
    "Revolut", "Coinbase", "Airbnb", "Tinder", "eBay",
    "DHL", "WeChat", "Yahoo", "Outlook", "Steam",
    "Roblox", "Spotify", "Twitch", "Reddit", "Pinterest",
    "Paytm", "Alipay", "IMO", "Other"
]

EXCHANGE_STATUS = {
    "pending_worker_accept": "⏳ ᴡᴀɪᴛɪɴɢ ꜰᴏʀ ᴇxᴄʜᴀɴɢᴇ ᴀᴅᴍɪɴ",
    "declined": "❌ ᴅᴇᴄʟɪɴᴇᴅ",
    "awaiting_user_number": "📥 ᴡᴀɪᴛɪɴɢ ᴜꜱᴇʀ ɴᴜᴍʙᴇʀ",
    "awaiting_worker_otp_request": "⏳ ᴡᴀɪᴛɪɴɢ ᴀᴅᴍɪɴ ᴛᴏ ʀᴇQᴜᴇꜱᴛ OTP",
    "awaiting_user_otp_entry": "📥 ᴇɴᴛᴇʀ ʏᴏᴜʀ OTP",
    "awaiting_worker_approval": "⏳ ᴡᴀɪᴛɪɴɢ ᴀᴅᴍɪɴ ᴀᴘᴘʀᴏᴠᴀʟ",
    "step1_2fa_ask_user": "🔐 ꜱᴛᴇᴘ 1 - 2FA ᴄʜᴇᴄᴋ",
    "step1_2fa_user_password": "🔐 ꜱᴛᴇᴘ 1 - 2FA ᴘᴀꜱꜱᴡᴏʀᴅ",
    "step2_awaiting_worker_number": "⏳ ᴡᴀɪᴛɪɴɢ ᴀᴅᴍɪɴ ɴᴜᴍʙᴇʀ",
    "step2_awaiting_user_otp_request": "📥 ᴜꜱᴇʀ ᴛᴏ ʀᴇQᴜᴇꜱᴛ OTP",
    "step2_awaiting_worker_otp": "⏳ ᴡᴀɪᴛɪɴɢ ᴀᴅᴍɪɴ OTP",
    "step2_awaiting_user_approval": "📥 ᴜꜱᴇʀ ᴀᴘᴘʀᴏᴠᴀʟ ᴘᴇɴᴅɪɴɢ",
    "step2_2fa_ask_worker": "🔐 ꜱᴛᴇᴘ 2 - 2FA ᴄʜᴇᴄᴋ",
    "step2_2fa_worker_password": "🔐 ꜱᴛᴇᴘ 2 - 2FA ᴘᴀꜱꜱᴡᴏʀᴅ",
    "completed": "✅ ᴄᴏᴍᴘʟᴇᴛᴇᴅ",
    "cancelled": "❌ ᴄᴀɴᴄᴇʟʟᴇᴅ",
}

SERVICE_EMOJI_MAP = {
    "Whatsapp": "💬", "Telegram": "✈️", "Google": "🔴", "Facebook": "🔷",
    "Instagram": "📷", "Tiktok": "🎵", "Netflix": "🎬", "Amazon": "📦",
    "Microsoft": "🪟", "Apple": "🍎", "Binance": "🟡", "Signal": "🔒",
    "Uber": "🚗", "Paypal": "💳", "Snapchat": "👻", "Twitter": "🐦",
    "Discord": "🎮", "Linkedin": "💼", "Wise": "💚", "Revolut": "🔄",
    "Coinbase": "🪙", "Airbnb": "🏠", "Tinder": "❤️", "Ebay": "🛒",
    "Dhl": "📮", "Wechat": "💬", "Yahoo": "💌", "Steam": "🎮",
    "Roblox": "🎮", "Spotify": "🎧", "Twitch": "🎥", "Reddit": "👽",
    "Pinterest": "📌", "Paytm": "💰", "Alipay": "💰", "Imo": "📱",
    "Other": "🌟", "Indrive": "🚕", "PayPal": "💳", "TikTok": "🎵",
    "WhatsApp": "💬", "LinkedIn": "💼", "eBay": "🛒", "DHL": "📮",
    "WeChat": "💬", "IMO": "📱",
}

SERVICE_KEYWORDS = {
    "whatsapp": "WhatsApp", "telegram": "Telegram", "google": "Google",
    "gmail": "Google", "facebook": "Facebook", "fb": "Facebook",
    "instagram": "Instagram", "ig": "Instagram", "tiktok": "TikTok",
    "netflix": "Netflix", "amazon": "Amazon", "microsoft": "Microsoft",
    "apple": "Apple", "binance": "Binance", "signal": "Signal",
    "uber": "Uber", "paypal": "PayPal", "snapchat": "Snapchat",
    "twitter": "Twitter", "discord": "Discord", "linkedin": "LinkedIn",
    "wise": "Wise", "revolut": "Revolut", "coinbase": "Coinbase",
    "airbnb": "Airbnb", "tinder": "Tinder", "ebay": "eBay",
    "dhl": "DHL", "wechat": "WeChat", "yahoo": "Yahoo", "outlook": "Outlook",
    "steam": "Steam", "roblox": "Roblox", "yandex": "Yandex",
    "viber": "Viber", "line": "Line", "kakao": "Kakao",
    "truecaller": "Truecaller", "zoom": "Zoom", "dropbox": "Dropbox",
    "spotify": "Spotify", "twitch": "Twitch", "reddit": "Reddit",
    "pinterest": "Pinterest", "paytm": "Paytm", "alipay": "Alipay",
    "imo": "IMO", "indrive": "Indrive",
}

REGION_NAME_MAP = {
    "AD": "Andorra", "AE": "UAE", "AF": "Afghanistan", "AG": "Antigua",
    "AL": "Albania", "AM": "Armenia", "AO": "Angola", "AR": "Argentina",
    "AT": "Austria", "AU": "Australia", "AZ": "Azerbaijan", "BA": "Bosnia",
    "BB": "Barbados", "BD": "Bangladesh", "BE": "Belgium", "BF": "Burkina Faso",
    "BG": "Bulgaria", "BH": "Bahrain", "BI": "Burundi", "BJ": "Benin",
    "BN": "Brunei", "BO": "Bolivia", "BR": "Brazil", "BS": "Bahamas",
    "BT": "Bhutan", "BW": "Botswana", "BY": "Belarus", "BZ": "Belize",
    "CA": "Canada", "CD": "DR Congo", "CF": "CAR", "CG": "Congo",
    "CH": "Switzerland", "CI": "Ivory Coast", "CL": "Chile", "CM": "Cameroon",
    "CN": "China", "CO": "Colombia", "CR": "Costa Rica", "CU": "Cuba",
    "CV": "Cape Verde", "CY": "Cyprus", "CZ": "Czechia", "DE": "Germany",
    "DJ": "Djibouti", "DK": "Denmark", "DM": "Dominica", "DO": "Dominican Rep",
    "DZ": "Algeria", "EC": "Ecuador", "EE": "Estonia", "EG": "Egypt",
    "ER": "Eritrea", "ES": "Spain", "ET": "Ethiopia", "FI": "Finland",
    "FJ": "Fiji", "FM": "Micronesia", "FR": "France", "GA": "Gabon",
    "GB": "UK", "GD": "Grenada", "GE": "Georgia", "GH": "Ghana",
    "GM": "Gambia", "GN": "Guinea", "GQ": "Eq. Guinea", "GR": "Greece",
    "GT": "Guatemala", "GW": "Guinea-Bissau", "GY": "Guyana", "HK": "Hong Kong",
    "HN": "Honduras", "HR": "Croatia", "HT": "Haiti", "HU": "Hungary",
    "ID": "Indonesia", "IE": "Ireland", "IL": "Israel", "IN": "India",
    "IQ": "Iraq", "IR": "Iran", "IS": "Iceland", "IT": "Italy",
    "JM": "Jamaica", "JO": "Jordan", "JP": "Japan", "KE": "Kenya",
    "KG": "Kyrgyzstan", "KH": "Cambodia", "KI": "Kiribati", "KM": "Comoros",
    "KN": "St Kitts", "KP": "North Korea", "KR": "South Korea", "KW": "Kuwait",
    "KZ": "Kazakhstan", "LA": "Laos", "LB": "Lebanon", "LC": "St Lucia",
    "LI": "Liechtenstein", "LK": "Sri Lanka", "LR": "Liberia", "LS": "Lesotho",
    "LT": "Lithuania", "LU": "Luxembourg", "LV": "Latvia", "LY": "Libya",
    "MA": "Morocco", "MC": "Monaco", "MD": "Moldova", "ME": "Montenegro",
    "MG": "Madagascar", "MH": "Marshall", "MK": "Macedonia", "ML": "Mali",
    "MM": "Myanmar", "MN": "Mongolia", "MR": "Mauritania", "MT": "Malta",
    "MU": "Mauritius", "MV": "Maldives", "MW": "Malawi", "MX": "Mexico",
    "MY": "Malaysia", "MZ": "Mozambique", "NA": "Namibia", "NE": "Niger",
    "NG": "Nigeria", "NI": "Nicaragua", "NL": "Netherlands", "NO": "Norway",
    "NP": "Nepal", "NR": "Nauru", "NZ": "New Zealand", "OM": "Oman",
    "PA": "Panama", "PE": "Peru", "PG": "Papua NG", "PH": "Philippines",
    "PK": "Pakistan", "PL": "Poland", "PT": "Portugal", "PW": "Palau",
    "PY": "Paraguay", "QA": "Qatar", "RO": "Romania", "RS": "Serbia",
    "RU": "Russia", "RW": "Rwanda", "SA": "Saudi Arabia", "SB": "Solomon",
    "SC": "Seychelles", "SD": "Sudan", "SE": "Sweden", "SG": "Singapore",
    "SI": "Slovenia", "SK": "Slovakia", "SL": "Sierra Leone", "SM": "San Marino",
    "SN": "Senegal", "SO": "Somalia", "SR": "Suriname", "SS": "South Sudan",
    "ST": "Sao Tome", "SV": "El Salvador", "SY": "Syria", "SZ": "Eswatini",
    "TD": "Chad", "TG": "Togo", "TH": "Thailand", "TJ": "Tajikistan",
    "TL": "Timor-Leste", "TM": "Turkmenistan", "TN": "Tunisia", "TO": "Tonga",
    "TR": "Turkey", "TT": "Trinidad", "TV": "Tuvalu", "TW": "Taiwan",
    "TZ": "Tanzania", "UA": "Ukraine", "UG": "Uganda", "UK": "UK",
    "US": "USA", "UY": "Uruguay", "UZ": "Uzbekistan", "VA": "Vatican",
    "VC": "St Vincent", "VE": "Venezuela", "VN": "Vietnam", "VU": "Vanuatu",
    "WS": "Samoa", "YE": "Yemen", "ZA": "South Africa", "ZM": "Zambia",
    "ZW": "Zimbabwe",
}

MASK_CLASS = r"[xX*•●○◉·._#?~%^¤§°]"
MASK_INNER = "xX*•●○◉·._#?~%^¤§°"
LETTER_MASK_CLASS = r"[A-Za-z*xX•●○◉·._#?~%^¤§°]"

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
    handlers=[logging.FileHandler(LOG_FILE), logging.StreamHandler(sys.stdout)],
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("telegram").setLevel(logging.WARNING)
logging.getLogger("telegram.ext").setLevel(logging.WARNING)
logging.getLogger("telethon").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

userbot_client_holder: Dict[str, Any] = {"client": None, "task": None}

json_lock = threading.Lock()
db_lock = threading.RLock()
users_lock = threading.Lock()
broadcast_waiting = {}
broadcast_choice_waiting = {}
otp_queue: "asyncio.Queue" = asyncio.Queue(maxsize=OTP_QUEUE_MAXSIZE)
clone_otp_queue: "asyncio.Queue" = asyncio.Queue(maxsize=OTP_QUEUE_MAXSIZE)
forwarder_queue: "asyncio.Queue" = asyncio.Queue(maxsize=OTP_QUEUE_MAXSIZE)
userbot_process_queue: "asyncio.Queue" = asyncio.Queue(maxsize=OTP_PROCESS_MAXSIZE)
admin_reply_waiting = {}
clone_sessions = {}
clone_tasks = {}
clone_bot_cache = {}
pending_channel_add = {}
pending_group_add = {}
activation_waiting: Set[int] = set()
ticket_flow: Dict[int, Dict[str, Any]] = {}
pending_service_upload: Dict[int, Dict[str, Any]] = {}
find_otp_waiting: Dict[int, bool] = {}
user_search_state: Dict[int, Dict[str, Any]] = {}
bot_edit_state: Dict[int, Dict[str, Any]] = {}
admin_clone_edit_state: Dict[int, Dict[str, Any]] = {}
user_history_waiting: Dict[int, bool] = {}
user_manage_state: Dict[int, Dict[str, Any]] = {}
fake_otp_state: Dict[int, Dict[str, Any]] = {}
exchange_worker_add_state: Dict[int, Dict[str, Any]] = {}
exchange_user_state: Dict[int, Dict[str, Any]] = {}
exchange_number_delete_state: Dict[int, Dict[str, Any]] = {}
wallet_set_state: Dict[int, Dict[str, Any]] = {}
admin_rate_state: Dict[int, bool] = {}
admin_wd_screenshot: Dict[int, int] = {}
upload_reward_waiting: Dict[int, bool] = {}
_recent_prefixes_by_region: Dict[str, str] = {}

userbot_recent_chats: Dict[str, Dict[str, Any]] = {}
userbot_recent_chats_lock = threading.Lock()

extra_group_seen: Set[str] = set()
extra_group_seen_lock = threading.Lock()

_recent_otp_cache: Dict[str, float] = {}
_recent_otp_lock = threading.Lock()

_clone_otp_dedup: Dict[str, Dict[str, Any]] = {}
_clone_otp_dedup_lock = threading.Lock()

_pending_otp_sends: Dict[str, Dict[str, Any]] = {}
_pending_call_notifications: Dict[str, Dict[str, Any]] = {}
_pending_otp_sends_lock = threading.Lock()

api_status = {
    "extra_group_total_otps": 0,
    "userbot_total_otps": 0,
    "userbot_total_seen": 0,
    "userbot_total_skipped": 0,
    "userbot_status": "not_activated",
    "userbot_username": "",
    "userbot_error": "",
    "userbot_total_all": 0,
    "userbot_queue_size": 0,
    "forwarder_total_otps": 0,
    "duplicate_otps_skipped": 0,
    "last_skip_reason": "",
    "clone_otp_dedup_skipped": 0,
    "auto_total_otps": 0,
    "auto_total_skipped": 0,
}

recent_skips: List[str] = []
recent_skips_lock = threading.Lock()

_shared_bot = None
_shared_forwarder_bot = None

_exchange_lock = threading.Lock()
_EXCHANGE_DEFAULT = {"workers": [], "numbers": [], "requests": [], "next_number_id": 1, "next_request_id": 1}


def _load_exchange_store() -> Dict[str, Any]:
    if not os.path.exists(EXCHANGE_STORE_FILE):
        return json.loads(json.dumps(_EXCHANGE_DEFAULT))
    try:
        with _exchange_lock:
            with open(EXCHANGE_STORE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        for k, v in _EXCHANGE_DEFAULT.items():
            if k not in data:
                data[k] = json.loads(json.dumps(v))
        return data
    except Exception as e:
        logger.error(f"Exchange load error: {e}")
        return json.loads(json.dumps(_EXCHANGE_DEFAULT))


def _save_exchange_store(data: Dict[str, Any]):
    try:
        with _exchange_lock:
            with open(EXCHANGE_STORE_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        logger.error(f"Exchange save error: {e}")


def _request_to_tuple(req: Dict[str, Any]) -> Tuple:
    return (
        req.get("id"), req.get("user_id"), req.get("worker_id"),
        req.get("exchange_number_id"), req.get("given_service"),
        req.get("wanted_service"), req.get("worker_phone"),
        req.get("user_phone"), req.get("step1_otp"), req.get("step2_otp"),
        req.get("status"), req.get("step1_2fa"), req.get("step2_2fa"),
        req.get("created_at"), req.get("updated_at"),
    )


def db_number_exists_in_service(phone: str, service: str) -> bool:
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT 1 FROM numbers WHERE phone = ? AND LOWER(source) = LOWER(?)", (phone, service))
        return c.fetchone() is not None
    with db_lock:
        return bool(_db_exec(_op))


def db_get_number_sources(phone: str) -> List[str]:
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT DISTINCT source FROM numbers WHERE phone = ?", (phone,))
        return [r[0] for r in c.fetchall() if r[0]]
    with db_lock:
        return _db_exec(_op) or []


def db_get_all_rewards() -> List[float]:
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT DISTINCT reward FROM numbers WHERE reward > 0")
        return [float(r[0]) for r in c.fetchall()]
    with db_lock:
        return _db_exec(_op) or []


def get_unknown_otp_rate_pkr() -> float:
    now = time.time()
    last_set = float(config.get("unknown_rate_set_at", 0))
    rate = float(config.get("unknown_rate_pkr", 0.0))
    if rate > 0 and (now - last_set) < UNKNOWN_RATE_LOCK_SECONDS:
        return rate
    all_rewards = db_get_all_rewards()
    if not all_rewards:
        base = DEFAULT_OTP_REWARD_PKR
    else:
        base = random.choice(all_rewards)
    multiplier = random.choice([1.2, 1.3, 1.5])
    new_rate = round(base * multiplier, 6)
    config["unknown_rate_pkr"] = new_rate
    config["unknown_rate_set_at"] = now
    save_config()
    logger.info(f"New Unknown OTP rate locked: {new_rate} PKR (base {base}, mult {multiplier})")
    return new_rate

def db_add_exchange_worker(user_id):
    data = _load_exchange_store()
    if user_id not in data["workers"]:
        data["workers"].append(user_id)
        _save_exchange_store(data)


def db_remove_exchange_worker(user_id):
    data = _load_exchange_store()
    data["workers"] = [w for w in data["workers"] if w != user_id]
    data["numbers"] = [n for n in data["numbers"] if n.get("worker_id") != user_id]
    _save_exchange_store(data)


def db_is_exchange_worker(user_id) -> bool:
    data = _load_exchange_store()
    return user_id in data["workers"]


def db_get_exchange_workers() -> List[int]:
    data = _load_exchange_store()
    return list(data["workers"])


def db_add_exchange_number(worker_id, country, country_code, given_service, phone, quantity):
    data = _load_exchange_store()
    num_id = data["next_number_id"]
    data["next_number_id"] = num_id + 1
    data["numbers"].append({
        "id": num_id, "worker_id": worker_id, "country": country,
        "country_code": country_code, "given_service": given_service,
        "phone": phone, "quantity": quantity,
        "created_at": datetime.now().isoformat(),
    })
    _save_exchange_store(data)
    return num_id


def db_remove_exchange_number(num_id, worker_id=None) -> bool:
    data = _load_exchange_store()
    original_len = len(data["numbers"])
    if worker_id:
        data["numbers"] = [n for n in data["numbers"] if not (n["id"] == num_id and n["worker_id"] == worker_id)]
    else:
        data["numbers"] = [n for n in data["numbers"] if n["id"] != num_id]
    if len(data["numbers"]) == original_len:
        return False
    _save_exchange_store(data)
    return True


def db_get_worker_exchange_numbers(worker_id) -> List[Tuple]:
    data = _load_exchange_store()
    result = []
    for n in data["numbers"]:
        if n["worker_id"] == worker_id:
            result.append((n["id"], n["country"], n["country_code"],
                           n["given_service"], n["phone"], n["quantity"]))
    result.sort(key=lambda x: x[0], reverse=True)
    return result


def db_get_exchange_countries(given_service, wanted_service) -> Dict[str, Dict[str, Any]]:
    data = _load_exchange_store()
    out = {}
    for n in data["numbers"]:
        if (n["given_service"] or "").lower() == (wanted_service or "").lower() and n["quantity"] > 0:
            cc = n["country_code"]
            if cc in out:
                out[cc]["qty"] += n["quantity"]
            else:
                out[cc] = {"country": n["country"], "qty": n["quantity"]}
    return out


def db_get_exchange_numbers_by_country(given_service, wanted_service, country_code) -> List[Tuple]:
    data = _load_exchange_store()
    result = []
    for n in data["numbers"]:
        if ((n["given_service"] or "").lower() == (wanted_service or "").lower()
                and (n["country_code"] or "").upper() == country_code.upper()
                and n["quantity"] > 0):
            result.append((n["id"], n["worker_id"], n["phone"], n["quantity"]))
    random.shuffle(result)
    return result


def db_get_exchange_number_by_id(num_id) -> Optional[Tuple]:
    data = _load_exchange_store()
    for n in data["numbers"]:
        if n["id"] == num_id:
            return (n["id"], n["worker_id"], n["country"], n["country_code"],
                    n["given_service"], n["phone"], n["quantity"])
    return None


def db_decrement_exchange_quantity(num_id):
    data = _load_exchange_store()
    for n in data["numbers"]:
        if n["id"] == num_id and n["quantity"] > 0:
            n["quantity"] -= 1
            break
    _save_exchange_store(data)


def db_create_exchange_request(user_id, worker_id, exchange_number_id, given_service, wanted_service,
                                worker_phone, status="pending_worker_accept") -> int:
    data = _load_exchange_store()
    req_id = data["next_request_id"]
    data["next_request_id"] = req_id + 1
    now = datetime.now().isoformat()
    data["requests"].append({
        "id": req_id, "user_id": user_id, "worker_id": worker_id,
        "exchange_number_id": exchange_number_id,
        "given_service": given_service, "wanted_service": wanted_service,
        "worker_phone": worker_phone, "user_phone": None,
        "step1_otp": None, "step2_otp": None, "status": status,
        "step1_2fa": None, "step2_2fa": None,
        "created_at": now, "updated_at": now,
    })
    _save_exchange_store(data)
    return req_id


def db_update_exchange_request(req_id, **kwargs):
    data = _load_exchange_store()
    for req in data["requests"]:
        if req["id"] == req_id:
            for k, v in kwargs.items():
                req[k] = v
            req["updated_at"] = datetime.now().isoformat()
            break
    _save_exchange_store(data)


def db_get_exchange_request(req_id) -> Optional[Tuple]:
    data = _load_exchange_store()
    for req in data["requests"]:
        if req["id"] == req_id:
            return _request_to_tuple(req)
    return None


def db_get_user_active_exchange(user_id) -> Optional[Tuple]:
    data = _load_exchange_store()
    for req in reversed(data["requests"]):
        if req["user_id"] == user_id and req["status"] not in ("completed", "cancelled", "declined"):
            return _request_to_tuple(req)
    return None


def db_get_worker_active_requests(worker_id) -> List[Tuple]:
    data = _load_exchange_store()
    result = []
    for req in data["requests"]:
        if req["worker_id"] == worker_id and req["status"] not in ("completed", "cancelled", "declined"):
            result.append(_request_to_tuple(req))
    result.sort(key=lambda x: x[0], reverse=True)
    return result


def db_get_user_completed_exchanges(user_id) -> int:
    data = _load_exchange_store()
    return sum(1 for r in data["requests"] if r["user_id"] == user_id and r["status"] == "completed")


def record_skip(reason: str):
    try:
        api_status["last_skip_reason"] = reason
        with recent_skips_lock:
            recent_skips.append(reason)
            if len(recent_skips) > 30:
                recent_skips.pop(0)
    except Exception:
        pass


def get_recent_skips(limit: int = 10) -> List[str]:
    with recent_skips_lock:
        return list(recent_skips[-limit:])


def is_duplicate_recent(key: str) -> bool:
    now = time.time()
    with _recent_otp_lock:
        cutoff = now - OTP_DEDUP_WINDOW
        for k in list(_recent_otp_cache.keys()):
            if _recent_otp_cache[k] < cutoff:
                del _recent_otp_cache[k]
        if key in _recent_otp_cache:
            return True
        _recent_otp_cache[key] = now
        return False
    

def is_clone_otp_duplicate(number: str, otp: str) -> bool:
    now = time.time()
    key = f"{number}|{otp}"
    with _clone_otp_dedup_lock:
        cutoff = now - CLONE_OTP_DEDUP_WINDOW
        for k in list(_clone_otp_dedup.keys()):
            if _clone_otp_dedup[k]["ts"] < cutoff:
                del _clone_otp_dedup[k]
        if key in _clone_otp_dedup:
            api_status["clone_otp_dedup_skipped"] = api_status.get("clone_otp_dedup_skipped", 0) + 1
            return True
        _clone_otp_dedup[key] = {"ts": now}
        return False


def make_otp_signature(number_norm: Optional[str], otp: str, text: str, ts: int = 0) -> str:
    bucket = ts // 300
    if number_norm:
        return f"num:{number_norm}|{otp}|{bucket}"
    normalized = _normalize_for_mask(text or "")
    m = re.search(rf"(\d{{2,8}}){MASK_CLASS}{{2,15}}(\d{{2,7}})", normalized)
    if m:
        return f"mask:{m.group(1)}|{m.group(2)}|{otp}|{bucket}"
    prs_region, _, prs_suffix = extract_plus_region_suffix(text or "")
    if prs_region and prs_suffix:
        return f"prs:{prs_region}|{prs_suffix}|{otp}|{bucket}"
    rps_region, _, rps_suffix = extract_region_prefix_suffix(text or "")
    if rps_region and rps_suffix:
        return f"rps:{rps_region}|{rps_suffix}|{otp}|{bucket}"
    text_hash = hashlib.md5((text or "").encode("utf-8", errors="ignore")).hexdigest()[:12]
    return f"otp:{otp}:{text_hash}|{bucket}"

def get_service_score(text: str, service: str) -> int:
    if not text:
        return 1
    if _is_whatsapp_related(text):
        return 3
    m = re.search(r"(?:Service|Svc|App)\s*[:\-]\s*([A-Za-z0-9][A-Za-z0-9\s\.\-]{1,30})", text, re.IGNORECASE)
    if m:
        candidate = m.group(1).strip().split("\n")[0].strip()
        if candidate and 2 <= len(candidate) <= 25 and not _looks_like_garbage_service(candidate):
            return 3
    low = text.lower()
    for k in SERVICE_KEYWORDS.keys():
        if re.search(r"\b" + re.escape(k) + r"\b", low):
            return 2
    return 1


def rstyle():
    return random.choice(["danger", "success", "primary", "danger", "success"])


def btn(text, style=None, **kw):
    if _HAS_STYLE:
        kw["style"] = style or rstyle()
    return InlineKeyboardButton(text, **kw)


def btn_ok(text, **kw):
    return btn(text, style="success", **kw)


def btn_bad(text, **kw):
    return btn(text, style="danger", **kw)


def btn_pri(text, **kw):
    return btn(text, style="primary", **kw)


def build_http_request():
    return HTTPXRequest(
        connection_pool_size=8,
        connect_timeout=CONNECT_TIMEOUT,
        read_timeout=READ_TIMEOUT,
        write_timeout=WRITE_TIMEOUT,
        pool_timeout=POOL_TIMEOUT,
    )


def extract_username(url: str) -> str:
    m = re.search(r"(?:t\.me|telegram\.me)/([a-zA-Z0-9_]+)", url)
    return m.group(1) if m else ""


def load_json(file, default=None):
    if default is None:
        default = {}
    if not os.path.exists(file):
        return default
    try:
        with json_lock:
            with open(file, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception as e:
        logger.error(f"Error loading {file}: {e}")
        return default


def save_json(file, data):
    try:
        with json_lock:
            with open(file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        logger.error(f"Error saving {file}: {e}")

_users_cache: Optional[Dict[str, Dict[str, Any]]] = None
_users_cache_lock = threading.RLock()


def load_users() -> Dict[str, Dict[str, Any]]:
    global _users_cache
    with _users_cache_lock:
        if _users_cache is not None:
            return _users_cache
        if not os.path.exists(USERS_FILE):
            _users_cache = {}
            return _users_cache
        try:
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                raw = f.read()
            if not raw or not raw.strip():
                _users_cache = {}
                return _users_cache
            data = json.loads(raw)
            if isinstance(data, dict):
                _users_cache = data
                logger.info(f"Loaded {len(data)} users from {USERS_FILE} (cached)")
                return _users_cache
            if isinstance(data, list):
                converted = {}
                for item in data:
                    if isinstance(item, dict):
                        uid = item.get("user_id")
                        if uid is not None:
                            converted[str(uid)] = item
                _users_cache = converted
                return _users_cache
            _users_cache = {}
            return _users_cache
        except json.JSONDecodeError as e:
            logger.error(f"USERS_FILE CORRUPT JSON: {e}")
            _users_cache = {}
            return _users_cache
        except Exception as e:
            logger.error(f"load_users error: {e}")
            _users_cache = {}
            return _users_cache


def save_users(users: Dict[str, Dict[str, Any]]):
    global _users_cache
    with _users_cache_lock:
        _users_cache = users
        try:
            with open(USERS_FILE, "w", encoding="utf-8") as f:
                json.dump(users, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Failed to save users.json: {e}")


def db_add_user(user_id, first_name, username):
    users = load_users()
    key = str(user_id)
    is_new = key not in users
    existing = users.get(key, {})
    users[key] = {
        "user_id": user_id,
        "first_name": first_name or "",
        "username": username or "",
        "blocked": existing.get("blocked", False),
        "referred_by": existing.get("referred_by"),
        "currency": existing.get("currency"),
        "balance_pkr": existing.get("balance_pkr", 0.0),
        "wallet_type": existing.get("wallet_type"),
        "wallet_data": existing.get("wallet_data"),
        "update_pending": existing.get("update_pending", False),
    }
    save_users(users)
    if is_new:
        logger.info(f"NEW_USER | id={user_id} | total={len(users)} | file={USERS_FILE}")
    return is_new


def get_user_record(user_id) -> Dict[str, Any]:
    return load_users().get(str(user_id), {})


def update_user_record(user_id, **kwargs) -> bool:
    users = load_users()
    key = str(user_id)
    if key not in users:
        return False
    users[key].update(kwargs)
    save_users(users)
    return True


def get_user_currency(user_id) -> str:
    return get_user_record(user_id).get("currency") or DEFAULT_CURRENCY


def get_user_balance_pkr(user_id) -> float:
    return float(get_user_record(user_id).get("balance_pkr", 0.0))


def add_user_balance_pkr(user_id, amount_pkr: float) -> bool:
    users = load_users()
    key = str(user_id)
    if key not in users:
        users[key] = {
            "user_id": user_id, "first_name": "", "username": "",
            "blocked": False, "referred_by": None, "currency": None,
            "balance_pkr": 0.0, "wallet_type": None, "wallet_data": None,
            "update_pending": False,
        }
    users[key]["balance_pkr"] = float(users[key].get("balance_pkr", 0.0)) + float(amount_pkr)
    save_users(users)
    return True


def deduct_user_balance_pkr(user_id, amount_pkr: float) -> bool:
    users = load_users()
    key = str(user_id)
    if key not in users:
        return False
    bal = float(users[key].get("balance_pkr", 0.0))
    if bal < amount_pkr:
        return False
    users[key]["balance_pkr"] = bal - float(amount_pkr)
    save_users(users)
    return True


def convert_pkr(amount_pkr: float, currency: str) -> float:
    if currency == "USD":
        return float(amount_pkr) / get_usd_rate()
    return float(amount_pkr)

def get_usd_rate() -> float:
    try:
        rate = float(config.get("usd_to_pkr", USD_TO_PKR))
        return rate if rate > 0 else USD_TO_PKR
    except Exception:
        return USD_TO_PKR

def format_reward_both(pkr_amount: float) -> str:
    rate = get_usd_rate()
    usd = float(pkr_amount) / rate if rate > 0 else 0.0
    micro = usd * 1_000_000
    return f"₨{pkr_amount:.6f} · ${usd:.8f} ({micro:.2f} μ$)"

def format_amount(amount_pkr: float, currency: str, decimals=None) -> str:
    val = convert_pkr(amount_pkr, currency)
    if decimals is None:
        decimals = 4 if currency == "PKR" else 8
    sym = CURRENCY_SYMBOLS.get(currency, "")
    return f"{sym}{val:.{decimals}f} {currency}"


def _load_withdrawals() -> Dict[str, Any]:
    if not os.path.exists(WITHDRAWALS_FILE):
        return {"next_id": 1, "requests": []}
    try:
        with json_lock:
            with open(WITHDRAWALS_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
        if "next_id" not in d:
            d["next_id"] = 1
        if "requests" not in d:
            d["requests"] = []
        return d
    except Exception:
        return {"next_id": 1, "requests": []}


def _save_withdrawals(data):
    try:
        with json_lock:
            with open(WITHDRAWALS_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        logger.error(f"Withdrawal save error: {e}")


def db_create_withdrawal(user_id, amount_pkr, currency, wallet_type, wallet_data) -> int:
    data = _load_withdrawals()
    wid = data["next_id"]
    data["next_id"] = wid + 1
    data["requests"].append({
        "id": wid, "user_id": user_id,
        "amount_pkr": float(amount_pkr),
        "amount_display": format_amount(amount_pkr, currency),
        "currency": currency,
        "wallet_type": wallet_type,
        "wallet_data": wallet_data,
        "status": "pending",
        "screenshot": None,
        "created_at": datetime.now().isoformat(),
    })
    _save_withdrawals(data)
    return wid


def db_get_withdrawal(wid) -> Optional[Dict[str, Any]]:
    data = _load_withdrawals()
    for r in data["requests"]:
        if r["id"] == wid:
            return r
    return None


def db_update_withdrawal(wid, **kwargs):
    data = _load_withdrawals()
    for r in data["requests"]:
        if r["id"] == wid:
            r.update(kwargs)
            break
    _save_withdrawals(data)


def db_get_pending_withdrawals() -> List[Dict[str, Any]]:
    data = _load_withdrawals()
    return [r for r in data["requests"] if r["status"] == "pending"]


def db_get_all_users() -> List[int]:
    users = load_users()
    out = []
    for k in users.keys():
        try:
            out.append(int(k))
        except Exception:
            pass
    return out


def db_get_user_count() -> int:
    return len(load_users())


def is_user_blocked(user_id: int) -> bool:
    users = load_users()
    return bool(users.get(str(user_id), {}).get("blocked", False))


def set_user_blocked(user_id: int, blocked: bool) -> bool:
    users = load_users()
    key = str(user_id)
    if key in users:
        users[key]["blocked"] = blocked
        save_users(users)
        return True
    return False


def get_user_referrals(user_id: int) -> int:
    users = load_users()
    return sum(1 for v in users.values() if v.get("referred_by") == user_id)


def ensure_debug_file():
    try:
        if not os.path.exists(USERBOT_DEBUG_FILE):
            with open(USERBOT_DEBUG_FILE, "w", encoding="utf-8") as f:
                f.write("")
    except Exception:
        pass


def _rotate_debug_if_large():
    try:
        if os.path.exists(USERBOT_DEBUG_FILE) and os.path.getsize(USERBOT_DEBUG_FILE) > MAX_DEBUG_FILE_BYTES:
            backup = USERBOT_DEBUG_FILE + ".old"
            try:
                if os.path.exists(backup):
                    os.remove(backup)
                os.replace(USERBOT_DEBUG_FILE, backup)
            except Exception:
                try:
                    with open(USERBOT_DEBUG_FILE, "w", encoding="utf-8") as f:
                        f.write("")
                except Exception:
                    pass
    except Exception:
        pass


def record_chat(chat_id, title, username=""):
    try:
        with userbot_recent_chats_lock:
            key = str(chat_id)
            existing = userbot_recent_chats.get(key, {})
            userbot_recent_chats[key] = {
                "chat_id": chat_id,
                "title": title or existing.get("title", ""),
                "username": username or existing.get("username", ""),
                "count": existing.get("count", 0) + 1,
                "last_seen": int(time.time()),
            }
    except Exception:
        pass


def get_recent_chats(limit: int = 30) -> List[Dict[str, Any]]:
    with userbot_recent_chats_lock:
        items = list(userbot_recent_chats.values())
    items.sort(key=lambda x: x.get("last_seen", 0), reverse=True)
    return items[:limit]


def append_userbot_debug(entry: Dict[str, Any]):
    try:
        ensure_debug_file()
        _rotate_debug_if_large()
        with json_lock:
            with open(USERBOT_DEBUG_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception as e:
        logger.error(f"Userbot debug write failed: {e}")


def read_userbot_debug(last_n: int = 5) -> List[str]:
    try:
        ensure_debug_file()
        with open(USERBOT_DEBUG_FILE, "rb") as f:
            f.seek(0, os.SEEK_END)
            size = f.tell()
            read_size = min(size, MAX_DEBUG_READ_BYTES)
            f.seek(size - read_size)
            data = f.read().decode("utf-8", errors="ignore")
        lines = data.strip().split("\n")
        if read_size < size:
            lines = lines[1:]
        lines = [line for line in lines if line.strip()]
        return lines[-last_n:] if len(lines) > last_n else lines
    except Exception as e:
        return [f"Error: {e}"]


config = load_json(CONFIG_FILE, {
    "api_alerts_enabled": True, "clone_enabled": True,
    "maintenance_mode": False, "otp_paused": False,
    "userbot_session": "", "activated": False, "update_mode": False,"otp_source": "userbot",
})
for k, v in [("clone_enabled", True), ("maintenance_mode", False),
             ("api_alerts_enabled", True), ("otp_paused", False),
             ("userbot_session", ""), ("activated", False), ("update_mode", False), ("otp_source", "userbot"),]:
    if k not in config:
        config[k] = v


def save_config():
    save_json(CONFIG_FILE, config)


def is_bot_activated() -> bool:
    return bool(config.get("activated", False)) and bool(config.get("userbot_session", "").strip())


def get_saved_session() -> str:
    return (config.get("userbot_session", "") or "").strip()


def set_session(session: str):
    config["userbot_session"] = session.strip()
    config["activated"] = True
    save_config()


def clear_session():
    config["userbot_session"] = ""
    config["activated"] = False
    save_config()


_db_holder = {"conn": None}


def init_db():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False, timeout=30.0)
    try:
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        conn.execute("PRAGMA busy_timeout=30000")
    except Exception:
        pass
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS numbers
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, country TEXT,
                  phone TEXT, source TEXT DEFAULT 'other',
                  added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  reward REAL DEFAULT 0.0035,
                  otp_type TEXT DEFAULT 'sms',
                  UNIQUE(phone, source))""")

    c.execute("PRAGMA table_info(numbers)")
    columns = [col[1] for col in c.fetchall()]

    if "otp_type" not in columns:
        try:
            c.execute("ALTER TABLE numbers ADD COLUMN otp_type TEXT DEFAULT 'sms'")
            conn.commit()
            logger.info("Added otp_type column to numbers table")
        except Exception as e:
            logger.error(f"otp_type column add failed: {e}")

    if 'source' not in columns:
        try:
            c.execute("ALTER TABLE numbers ADD COLUMN source TEXT DEFAULT 'other'")
            conn.commit()
            logger.info("Added source column to numbers table")
        except Exception as e:
            logger.error(f"source column add failed: {e}")

    if 'reward' not in columns:
        try:
            c.execute(f"ALTER TABLE numbers ADD COLUMN reward REAL DEFAULT {DEFAULT_OTP_REWARD_PKR}")
            conn.commit()
            logger.info("Added reward column to numbers table")
        except Exception as e:
            logger.error(f"reward column add failed: {e}")

    c.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='numbers'")
    sql_row = c.fetchone()
    if sql_row and "phone TEXT UNIQUE" in (sql_row[0] or ""):
        try:
            logger.info("Migrating numbers table for multi-service support...")
            c.execute("""CREATE TABLE numbers_new
                         (id INTEGER PRIMARY KEY AUTOINCREMENT, country TEXT,
                          phone TEXT, source TEXT DEFAULT 'other',
                          added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                          reward REAL DEFAULT 0.0035,
                          otp_type TEXT DEFAULT 'sms',
                          UNIQUE(phone, source))""")
            c.execute("""INSERT OR IGNORE INTO numbers_new
                         (id, country, phone, source, added_at, reward, otp_type)
                         SELECT id, country, phone, source, added_at, reward, COALESCE(otp_type, 'sms') FROM numbers""")
            c.execute("DROP TABLE numbers")
            c.execute("ALTER TABLE numbers_new RENAME TO numbers")
            logger.info("Numbers table migrated successfully")
        except Exception as e:
            logger.error(f"Numbers migration failed: {e}")

    c.execute("""CREATE TABLE IF NOT EXISTS otp_history
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, number TEXT, service TEXT,
                  otp TEXT, source TEXT, received_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    c.execute("""CREATE TABLE IF NOT EXISTS number_assignments
                 (user_id INTEGER, phone TEXT, bot_token TEXT,
                  assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  PRIMARY KEY (user_id, phone))""")
    c.execute("PRAGMA table_info(number_assignments)")
    columns = [col[1] for col in c.fetchall()]
    if 'bot_token' not in columns:
        try:
            c.execute("ALTER TABLE number_assignments ADD COLUMN bot_token TEXT")
            conn.commit()
        except Exception as e:
            logger.error(f"bot_token add failed: {e}")
    c.execute("""CREATE TABLE IF NOT EXISTS seen_otps
                 (unique_key TEXT PRIMARY KEY, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    c.execute("""CREATE TABLE IF NOT EXISTS tickets
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, token TEXT UNIQUE,
                  user_id INTEGER, username TEXT, message TEXT, photo_id TEXT,
                  status TEXT DEFAULT 'open', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    c.execute("""CREATE TABLE IF NOT EXISTS channels
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE,
                  url TEXT, added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    c.execute("""CREATE TABLE IF NOT EXISTS source_groups
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id TEXT UNIQUE,
                  title TEXT, added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    c.execute("""CREATE TABLE IF NOT EXISTS user_activity
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
                  action TEXT, timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    c.execute("""CREATE TABLE IF NOT EXISTS user_otp_deliveries
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
                  number TEXT, service TEXT, otp TEXT,
                  delivered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    for u, url in [("oldzappy", TG_CHANNEL_URL),
                   ("old_zappy_support", SUPPORT_GROUP_URL),
                   ("zm_bot_otps", OTP_GROUP_URL),
                   ("zm_number_updates", NUMBER_UPDATES_URL)]:
        c.execute("INSERT OR IGNORE INTO channels (username, url) VALUES (?, ?)", (u, url))
    c.execute("CREATE INDEX IF NOT EXISTS idx_numbers_phone ON numbers(phone)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_numbers_country ON numbers(country)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_numbers_source ON numbers(source)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_otp_history_number ON otp_history(number)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_assignments_phone ON number_assignments(phone)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_activity_user ON user_activity(user_id)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_deliveries_user ON user_otp_deliveries(user_id)")
    c.execute("""CREATE TABLE IF NOT EXISTS service_push_queue
                (id INTEGER PRIMARY KEY AUTOINCREMENT, path TEXT, payload TEXT,
                method TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    conn.commit()
    return conn


def get_db():
    if _db_holder["conn"] is None:
        _db_holder["conn"] = init_db()
    return _db_holder["conn"]


def db_reconnect():
    try:
        old = _db_holder.get("conn")
        if old is not None:
            try:
                old.close()
            except Exception:
                pass
    except Exception:
        pass
    _db_holder["conn"] = None
    return get_db()


def _db_exec(fn):
    try:
        return fn(_db_holder["conn"])
    except sqlite3.DatabaseError as e:
        msg = str(e).lower()
        if "malformed" in msg or "corrupt" in msg:
            logger.error(f"DB corrupt — reconnecting: {e}")
            try:
                fresh = db_reconnect()
                return fn(fresh)
            except Exception as e2:
                logger.error(f"DB reconnect+retry failed: {e2}")
                return None
        logger.error(f"DB error: {e}")
        return None
    except Exception as e:
        logger.error(f"DB unexpected: {e}")
        return None


_db_holder["conn"] = init_db()
ensure_debug_file()
if not os.path.exists(USERS_FILE):
    save_users({})
if not os.path.exists(EXCHANGE_STORE_FILE):
    _save_exchange_store(json.loads(json.dumps(_EXCHANGE_DEFAULT)))
if not os.path.exists(WITHDRAWALS_FILE):
    _save_withdrawals({"next_id": 1, "requests": []})


def db_log_activity(user_id, action):
    def _op(conn):
        c = conn.cursor()
        c.execute("INSERT INTO user_activity (user_id, action) VALUES (?, ?)", (user_id, action))
        conn.commit()
    with db_lock:
        _db_exec(_op)


def db_log_otp_delivery(user_id, number, service, otp):
    def _op(conn):
        c = conn.cursor()
        c.execute(
            "INSERT INTO user_otp_deliveries (user_id, number, service, otp) VALUES (?, ?, ?, ?)",
            (user_id, number, service, otp or "N/A")
        )
        conn.commit()
    with db_lock:
        _db_exec(_op)


def db_get_user_history(user_id: int) -> Dict[str, Any]:
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT action, timestamp FROM user_activity WHERE user_id = ? ORDER BY timestamp DESC LIMIT 25", (user_id,))
        activities = c.fetchall()
        c.execute("SELECT COUNT(*) FROM user_otp_deliveries WHERE user_id = ?", (user_id,))
        otp_count = c.fetchone()[0] or 0
        c.execute("SELECT COUNT(*) FROM number_assignments WHERE user_id = ?", (user_id,))
        numbers_assigned = c.fetchone()[0] or 0
        return {"activities": activities, "otp_count": otp_count, "numbers_assigned": numbers_assigned}
    with db_lock:
        return _db_exec(_op) or {"activities": [], "otp_count": 0, "numbers_assigned": 0}


def get_channels():
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT username, url FROM channels ORDER BY id")
        return [(r[0], r[1]) for r in c.fetchall()]
    with db_lock:
        return _db_exec(_op) or []

def _has_proper_otp(text: str) -> bool:
    if not text:
        return False
    cleaned = re.sub(r"\+\d{1,4}[xX*•●○◉·._#?~%^¤§°]{2,}\d{2,6}", " ", text)
    if re.search(
        r"\b(?:otp|code|pin|password|verification|passcode)\b\s*(?:is\s+)?[:\-]?\s*\d{4,8}",
        cleaned, re.IGNORECASE
    ):
        return True
    if re.search(
        r"\byour\s+(?:\w+\s+){0,3}(?:code|otp|pin)\s+(?:is\s+)?[:\-]?\s*\d{4,8}",
        cleaned, re.IGNORECASE
    ):
        return True
    for m in re.finditer(r"(?<![\d.])(\d{4,6})(?![\d.])", cleaned):
        return True
    return False

def _extract_region_fallback(text: str) -> Optional[str]:
    if not text:
        return None
    for m in re.finditer(r"\+\d{8,15}", text):
        try:
            parsed = phonenumbers.parse(m.group(0), None)
            rc = phonenumbers.region_code_for_number(parsed)
            if rc and rc != "XX":
                return rc
        except Exception:
            continue
    m = re.search(r"\+(\d{1,4})\*{2,}", text)
    if m:
        prefix = m.group(1)
        for suffix_len in (9, 8, 7, 6):
            try:
                test_num = f"+{prefix}{'0' * suffix_len}"
                parsed = phonenumbers.parse(test_num, None)
                rc = phonenumbers.region_code_for_number(parsed)
                if rc and rc != "XX":
                    return rc
            except Exception:
                continue
    low = text.lower()
    for country_name, region_code in _COUNTRY_NAME_TO_REGION.items():
        if len(country_name) >= 4 and country_name in low:
            return region_code
    return None

def _detect_call_notification(text: str) -> Optional[str]:
    if not text:
        return None
    low = text.lower()
    call_keywords = [
        "call", "detected", "voice", "incoming", "ringing",
        "recording", "answer", "called", "processing",
        "dialing", "calling", "missed"
    ]
    if not any(ind in low for ind in call_keywords):
        return None
    m = re.search(r"\+\d{1,4}[xX*•●○◉·._#?~%^¤§°]{2,}\d{2,6}", text)
    if not m:
        return None
    if _has_proper_otp(text):
        return None
    return m.group(0)


async def _delete_call_notification(number: str, user_id: int) -> bool:
    key = f"{number}:{user_id}"
    notif = _pending_call_notifications.pop(key, None)
    if not notif:
        return False
    try:
        target_bot = get_clone_bot(notif["bot_token"]) if notif["bot_token"] else get_bot()
        if target_bot:
            await target_bot.delete_message(chat_id=notif["chat_id"], message_id=notif["message_id"])
            logger.info(f"CALL_NOTIF_DELETED | user={user_id} num={number}")
    except Exception as e:
        logger.debug(f"Call notif delete failed: {e}")
    return True

async def _send_fake_call_notification(number, user_id, bot_token, service):
    try:
        masked_display = mask_phone(number)
        msg = (
            f"📞 <b>ᴄᴀʟʟ ᴅᴇᴛᴇᴄᴛᴇᴅ</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"📱 <b>Number:</b> <code>{esc(masked_display)}</code>\n"
            f"📲 <b>Service:</b> {esc(service)}\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"🔴 <b>Recording...</b>\n"
            f"⏳ <b>Waiting for OTP...</b>"
        )
        target_bot = get_clone_bot(bot_token) if bot_token else get_bot()
        if not target_bot:
            return
        await target_bot.send_message(chat_id=user_id, text=msg, parse_mode="HTML")
        logger.info(f"FAKE_CALL_NOTIF_SENT | user={user_id} num={number}")
    except Exception as e:
        logger.error(f"fake call notif failed: {e}")

def _get_cached_voice() -> Optional[str]:
    try:
        if not os.path.exists("voice_cache"):
            return None
        files = []
        for fname in os.listdir("voice_cache"):
            path = os.path.join("voice_cache", fname)
            if os.path.isfile(path) and not fname.startswith("."):
                try:
                    files.append((path, os.path.getmtime(path), os.path.getsize(path)))
                except Exception:
                    pass
        if not files:
            return None
        files.sort(key=lambda x: x[1], reverse=True)
        for path, _, size in files:
            if size > 100:
                return path
        return files[0][0]
    except Exception as e:
        logger.debug(f"_get_cached_voice error: {e}")
        return None

async def _handle_call_notification(event, text: str, source_title: str):
    try:
        full_number = await asyncio.to_thread(db_find_unique_masked_phone, text, None)
        if not full_number:
            full_number = await asyncio.to_thread(db_find_best_masked_phone, text, None)
        if not full_number:
            try:
                m = re.search(r"(\d{2,6})(?!\d)", _normalize_for_mask(text))
                if m:
                    suffix = m.group(1)
                    candidates = await asyncio.to_thread(db_get_suffix_candidates, suffix, None)
                    if len(candidates) == 1:
                        full_number = candidates[0]
                    elif candidates:
                        assigned = await asyncio.to_thread(db_get_assigned_from_candidates, candidates)
                        if len(assigned) == 1:
                            full_number = assigned[0]
            except Exception:
                pass
        if not full_number:
            logger.info(f"CALL_DETECTED no match | src={source_title}")
            return

        otp_type = await asyncio.to_thread(db_get_number_otp_type, full_number)
        if otp_type != "voice":
            logger.info(f"CALL_DETECTED skipped — not voice | num={full_number} type={otp_type}")
            return

        users = await asyncio.to_thread(db_get_all_users_by_number, full_number)
        if not users:
            logger.info(f"CALL_DETECTED no users | num={full_number}")
            return

        service = await asyncio.to_thread(detect_service, text)
        service = normalize_service_name(service, "WhatsApp")
        masked_display = mask_phone(full_number)

        for user_id, bot_token in users:
            try:
                old_notif = _pending_call_notifications.get(f"{full_number}:{user_id}")
                if old_notif:
                    try:
                        old_bot = get_clone_bot(old_notif["bot_token"]) if old_notif["bot_token"] else get_bot()
                        if old_bot:
                            await old_bot.delete_message(chat_id=old_notif["chat_id"], message_id=old_notif["message_id"])
                    except Exception:
                        pass

                msg = (
                    f"📞 <b>ᴄᴀʟʟ ᴅᴇᴛᴇᴄᴛᴇᴅ</b>\n"
                    f"━━━━━━━━━━━━━━━━━━━━\n"
                    f"📱 <b>Number:</b> <code>{esc(masked_display)}</code>\n"
                    f"📲 <b>Service:</b> {esc(service)}\n"
                    f"━━━━━━━━━━━━━━━━━━━━\n"
                    f"🔴 <b>Recording...</b>\n"
                    f"⏳ <b>Waiting for OTP...</b>"
                )
                target_bot = get_clone_bot(bot_token) if bot_token else get_bot()
                if not target_bot:
                    continue
                sent = await target_bot.send_message(chat_id=user_id, text=msg, parse_mode="HTML")
                _pending_call_notifications[f"{full_number}:{user_id}"] = {
                    "user_id": user_id,
                    "message_id": sent.message_id,
                    "chat_id": user_id,
                    "bot_token": bot_token,
                    "ts": time.time(),
                }
                logger.info(f"CALL_NOTIF_SENT | user={user_id} num={full_number}")
            except Exception as e:
                logger.error(f"Call notif send failed: {e}")
    except Exception as e:
        logger.error(f"_handle_call_notification error: {e}")


def add_channel(username, url):
    def _op(conn):
        c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO channels (username, url) VALUES (?, ?)", (username, url))
        conn.commit()
        return True
    with db_lock:
        return bool(_db_exec(_op))


def remove_channel(username):
    def _op(conn):
        c = conn.cursor()
        c.execute("DELETE FROM channels WHERE username = ?", (username,))
        conn.commit()
    with db_lock:
        _db_exec(_op)


def get_source_groups():
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT chat_id, title FROM source_groups ORDER BY id")
        return [(r[0], r[1]) for r in c.fetchall()]
    with db_lock:
        return _db_exec(_op) or []


def add_source_group(chat_id, title):
    def _op(conn):
        c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO source_groups (chat_id, title) VALUES (?, ?)",
                  (str(chat_id), title or ""))
        conn.commit()
        return True
    with db_lock:
        return bool(_db_exec(_op))


def remove_source_group(chat_id):
    def _op(conn):
        c = conn.cursor()
        c.execute("DELETE FROM source_groups WHERE chat_id = ?", (str(chat_id),))
        conn.commit()
    with db_lock:
        _db_exec(_op)


def is_source_group(chat_id) -> bool:
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT 1 FROM source_groups WHERE chat_id = ?", (str(chat_id),))
        return c.fetchone() is not None
    with db_lock:
        return bool(_db_exec(_op))


def db_create_ticket(user_id, username, message, photo_id=None):
    token = f"TKT-{int(time.time())}-{user_id}"
    def _op(conn):
        c = conn.cursor()
        c.execute("INSERT INTO tickets (token, user_id, username, message, photo_id, status) VALUES (?,?,?,?,?, 'open')",
                  (token, user_id, username, message, photo_id))
        conn.commit()
    with db_lock:
        _db_exec(_op)
    return token


def db_get_tickets(status=None):
    def _op(conn):
        c = conn.cursor()
        if status:
            c.execute("SELECT * FROM tickets WHERE status = ? ORDER BY created_at DESC", (status,))
        else:
            c.execute("SELECT * FROM tickets ORDER BY created_at DESC")
        return c.fetchall()
    with db_lock:
        return _db_exec(_op) or []


def db_get_ticket_by_token(token):
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT * FROM tickets WHERE token = ?", (token,))
        return c.fetchone()
    with db_lock:
        return _db_exec(_op)


def db_update_ticket_status(token, status):
    def _op(conn):
        c = conn.cursor()
        c.execute("UPDATE tickets SET status = ? WHERE token = ?", (status, token))
        conn.commit()
    with db_lock:
        _db_exec(_op)


def db_is_seen(key):
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT 1 FROM seen_otps WHERE unique_key = ?", (key,))
        return c.fetchone() is not None
    with db_lock:
        return bool(_db_exec(_op))


def db_mark_seen(key):
    def _op(conn):
        c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO seen_otps (unique_key) VALUES (?)", (key,))
        conn.commit()
    with db_lock:
        _db_exec(_op)

def db_get_otp_types_for_service(service: str) -> List[str]:
    def _op(conn):
        c = conn.cursor()
        c.execute(
            "SELECT DISTINCT otp_type FROM numbers WHERE LOWER(source) = LOWER(?) AND otp_type IS NOT NULL",
            (service,)
        )
        return [r[0] for r in c.fetchall() if r[0]]
    with db_lock:
        return _db_exec(_op) or []


def db_get_countries_by_service_and_type(service: str, otp_type: str):
    def _op(conn):
        c = conn.cursor()
        c.execute(
            "SELECT country, COUNT(*) FROM numbers WHERE LOWER(source) = LOWER(?) AND LOWER(COALESCE(otp_type, 'sms')) = LOWER(?) GROUP BY country",
            (service, otp_type)
        )
        return {row[0]: row[1] for row in c.fetchall()}
    with db_lock:
        return _db_exec(_op) or {}


def db_get_random_numbers_by_country_and_type(country, limit, source, otp_type):
    def _op(conn):
        c = conn.cursor()
        c.execute(
            "SELECT phone FROM numbers WHERE country = ? AND LOWER(source) = LOWER(?) AND LOWER(COALESCE(otp_type, 'sms')) = LOWER(?) ORDER BY RANDOM() LIMIT ?",
            (country, source, otp_type, limit)
        )
        return [row[0] for row in c.fetchall()]
    with db_lock:
        return _db_exec(_op) or []


def db_get_number_otp_type(phone: str) -> Optional[str]:
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT COALESCE(otp_type, 'sms') FROM numbers WHERE phone = ? LIMIT 1", (phone,))
        row = c.fetchone()
        return row[0] if row else None
    with db_lock:
        return _db_exec(_op)

def db_add_numbers(country, nums, source='other', reward=DEFAULT_OTP_REWARD_PKR, otp_type='sms'):
    if not nums:
        return
    def _op(conn):
        c = conn.cursor()
        c.executemany(
            "INSERT OR IGNORE INTO numbers (country, phone, source, reward, otp_type) VALUES (?, ?, ?, ?, ?)",
            [(country, n, source, reward, otp_type) for n in nums]
        )
        conn.commit()
    with db_lock:
        _db_exec(_op)

def db_get_existing_reward(country: str, service: str) -> Optional[float]:
    def _op(conn):
        c = conn.cursor()
        c.execute(
            "SELECT reward FROM numbers WHERE country = ? AND LOWER(source) = LOWER(?) AND reward > 0 LIMIT 1",
            (country, service)
        )
        row = c.fetchone()
        return float(row[0]) if row and row[0] is not None else None
    with db_lock:
        return _db_exec(_op)

def db_get_number_reward(phone: str, service: Optional[str] = None) -> float:
    def _op(conn):
        c = conn.cursor()
        if service:
            c.execute(
                "SELECT reward FROM numbers WHERE phone = ? AND LOWER(source) = LOWER(?)",
                (phone, service),
            )
            row = c.fetchone()
            if row and row[0] is not None:
                return float(row[0])
        c.execute("SELECT reward FROM numbers WHERE phone = ? LIMIT 1", (phone,))
        row = c.fetchone()
        return (float(row[0]) if row and row[0] is not None else None)
    with db_lock:
        r = _db_exec(_op)
    return float(r) if r is not None else DEFAULT_OTP_REWARD_PKR


def db_get_all_phones() -> Set[str]:
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT phone FROM numbers")
        return {row[0] for row in c.fetchall()}
    with db_lock:
        return _db_exec(_op) or set()


def db_number_exists(phone: str) -> bool:
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT 1 FROM numbers WHERE phone = ?", (phone,))
        return c.fetchone() is not None
    with db_lock:
        return bool(_db_exec(_op))


def db_phone_is_assigned(phone: str) -> bool:
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT 1 FROM number_assignments WHERE phone = ? LIMIT 1", (phone,))
        return c.fetchone() is not None
    with db_lock:
        return bool(_db_exec(_op))


def region_has_numbers(region_code: Optional[str]) -> bool:
    if not region_code or region_code == "XX" or len(region_code) != 2:
        return False
    rc = region_code.upper()
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT 1 FROM numbers WHERE UPPER(country) = ? LIMIT 1", (rc,))
        return c.fetchone() is not None
    with db_lock:
        return bool(_db_exec(_op))


def number_already_otpd(phone: str) -> bool:
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT 1 FROM otp_history WHERE number = ? LIMIT 1", (phone,))
        return c.fetchone() is not None
    with db_lock:
        return bool(_db_exec(_op))


def filter_numbers_by_otp_history(phones: List[str]) -> Tuple[List[str], List[str]]:
    if not phones:
        return [], []
    def _op(conn):
        c = conn.cursor()
        otp_set = set()
        chunk = 500
        for i in range(0, len(phones), chunk):
            batch = phones[i:i+chunk]
            placeholders = ",".join("?" * len(batch))
            c.execute(f"SELECT DISTINCT number FROM otp_history WHERE number IN ({placeholders})", batch)
            for row in c.fetchall():
                otp_set.add(row[0])
        used = [p for p in phones if p in otp_set]
        clean = [p for p in phones if p not in otp_set]
        return clean, used
    with db_lock:
        res = _db_exec(_op)
    if not res:
        return phones, []
    return res


def cleanup_otpd_numbers_from_pool() -> int:
    def _op(conn):
        c = conn.cursor()
        c.execute("DELETE FROM numbers WHERE phone IN (SELECT DISTINCT number FROM otp_history)")
        deleted = c.rowcount
        conn.commit()
        return deleted
    with db_lock:
        return int(_db_exec(_op) or 0)


def db_get_number_source(phone: str) -> Optional[str]:
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT source FROM numbers WHERE phone = ?", (phone,))
        row = c.fetchone()
        return row[0] if row else None
    with db_lock:
        return _db_exec(_op)


def db_find_lone_number(region: Optional[str] = None) -> Optional[str]:
    def _op(conn):
        c = conn.cursor()
        if region and len(region) == 2:
            c.execute("SELECT phone FROM numbers WHERE UPPER(country) = ? LIMIT 2", (region.upper(),))
        else:
            c.execute("SELECT phone FROM numbers LIMIT 2")
        rows = c.fetchall()
        if len(rows) == 1:
            return rows[0][0]
        return None
    with db_lock:
        return _db_exec(_op)


def db_find_lone_assignment(region: Optional[str] = None) -> Optional[str]:
    def _op(conn):
        c = conn.cursor()
        if region and len(region) == 2:
            c.execute(
                "SELECT DISTINCT na.phone FROM number_assignments na "
                "JOIN numbers n ON na.phone = n.phone "
                "WHERE UPPER(n.country) = ? LIMIT 2",
                (region.upper(),)
            )
        else:
            c.execute("SELECT DISTINCT phone FROM number_assignments LIMIT 2")
        rows = c.fetchall()
        if len(rows) == 1:
            return rows[0][0]
        return None
    with db_lock:
        return _db_exec(_op)


def _pick_best_from_candidates(candidates: List[str]) -> Optional[str]:
    if not candidates:
        return None
    if len(candidates) == 1:
        return candidates[0]
    def _op(conn):
        c = conn.cursor()
        assigned = []
        for cand in candidates:
            c.execute("SELECT 1 FROM number_assignments WHERE phone = ? LIMIT 1", (cand,))
            if c.fetchone():
                assigned.append(cand)
        if len(assigned) == 1:
            return assigned[0]
        if len(assigned) > 1:
            placeholders = ",".join("?" * len(assigned))
            c.execute(
                f"SELECT phone FROM number_assignments WHERE phone IN ({placeholders}) ORDER BY assigned_at DESC LIMIT 1",
                assigned
            )
            row = c.fetchone()
            if row:
                return row[0]
        placeholders = ",".join("?" * len(candidates))
        c.execute(
            f"SELECT phone FROM numbers WHERE phone IN ({placeholders}) ORDER BY added_at DESC LIMIT 1",
            candidates
        )
        row = c.fetchone()
        return row[0] if row else None
    with db_lock:
        return _db_exec(_op)


def db_find_best_masked_phone(text: str, region_hint: Optional[str] = None) -> Optional[str]:
    if not text:
        return None
    normalized = _normalize_for_mask(text)
    scoped = region_hint if region_hint and len(region_hint) == 2 else None

    masks_with_suffix = re.findall(
        rf"(?<!\d)\+?(\d{{2,8}})\s*{MASK_CLASS}{{2,15}}\s*(\d{{2,7}})(?!\d)",
        normalized,
    )
    for prefix, suffix in masks_with_suffix:
        matches = _db_find_by_suffix(prefix, suffix, scoped)
        if not matches and scoped:
            matches = _db_find_by_suffix(prefix, suffix)
        unique = list(dict.fromkeys(matches))
        if unique:
            best = _pick_best_from_candidates(unique)
            if best:
                return best

    prefix_masks = re.findall(
        rf"(?<!\d)\+?(\d{{2,15}})\s*({MASK_CLASS}{{2,15}})(?!\d)(?!{MASK_CLASS})",
        normalized,
    )
    for prefix, mask_chars in prefix_masks:
        matches = _db_find_by_prefix(prefix, scoped)
        if not matches and scoped:
            matches = _db_find_by_prefix(prefix)
        unique = list(dict.fromkeys(matches))
        if unique:
            target_len = len(prefix) + len(mask_chars)
            filtered = [m for m in unique if len(re.sub(r"\D", "", m)) == target_len]
            if filtered:
                unique = filtered
            if unique:
                best = _pick_best_from_candidates(unique)
                if best:
                    return best

    return None


def _normalize_for_mask(text: str) -> str:
    if not text:
        return ""
    cleaned = re.sub(r'[\(\)\[\]\{\}]', '', text)
    cleaned = re.sub(r'(?<=\d)[\s\-\.]+(?=\d)', '', cleaned)
    cleaned = re.sub(rf'(?<=[{MASK_INNER}\d])[\s]+(?=[{MASK_INNER}\d])', '', cleaned)
    return cleaned


def extract_explicit_prefix(text: str) -> Optional[str]:
    if not text:
        return None
    patterns = [
        r'(?:Prefix|Pref)[:\s]*(?:\/[a-zA-Z]*\s*)?(\+?\d{4,12})',
        r'\/pre\s*(\+?\d{4,12})',
    ]
    for p in patterns:
        m = re.search(p, text, re.IGNORECASE)
        if m:
            digits = re.sub(r'\D', '', m.group(1))
            if 4 <= len(digits) <= 12:
                return digits
    return None


def extract_region_prefix_suffix(text: str) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    if not text:
        return None, None, None
    rm = re.search(r"#([A-Za-z]{2})\b", text)
    if not rm:
        return None, None, None
    region = rm.group(1).upper()
    if region not in REGION_NAME_MAP:
        return None, None, None
    try:
        cc = phonenumbers.country_code_for_region(region)
    except Exception:
        return None, None, None
    if not cc:
        return None, None, None
    prefix = str(cc)
    suffix = None
    m = re.search(r"(?:--|—|–)\s*(\d{2,6})\b", text)
    if m:
        suffix = m.group(1)
    else:
        stripped = text.strip()
        m2 = re.search(r"(?<!\d)(\d{2,4})$", stripped)
        if m2:
            suffix = m2.group(1)
    return region, prefix, suffix


def extract_plus_region_suffix(text: str) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    if not text:
        return None, None, None
    patterns = [
        r"\+([A-Za-z]{2})[-\s](?:[A-Za-z0-9_]+[-\s])+(\d{2,6})\b",
        r"\+([A-Za-z]{2})[-\s](\d{2,6})\b",
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            region = m.group(1).upper()
            if region in REGION_NAME_MAP:
                try:
                    cc = phonenumbers.country_code_for_region(region)
                    if cc:
                        return region, str(cc), m.group(2)
                except Exception:
                    pass
    return None, None, None


def extract_region_suffix_any(text: str, region_hint: Optional[str] = None) -> Tuple[Optional[str], Optional[str]]:
    if text:
        prs_region, _, prs_suffix = extract_plus_region_suffix(text)
        if prs_region and prs_suffix:
            return prs_region, prs_suffix
        rps_region, _, rps_suffix = extract_region_prefix_suffix(text)
        if rps_region and rps_suffix:
            return rps_region, rps_suffix
    if region_hint and region_hint != "XX" and len(region_hint) == 2:
        if text:
            sm = re.search(r"(?:--|—|–|-)\s*(\d{3,6})\b", text)
            if sm:
                return region_hint, sm.group(1)
    return None, None


def build_display_number(region: Optional[str], suffix: Optional[str], raw: str) -> str:
    if raw and raw not in ("Unknown", ""):
        return raw
    if region and region != "XX" and len(region) == 2:
        try:
            cc = phonenumbers.country_code_for_region(region)
            if cc:
                if suffix:
                    s = suffix[-3:] if len(suffix) >= 3 else suffix
                    return f"+{cc}**{s}"
                return f"+{cc}**"
        except Exception:
            pass
        if suffix:
            s = suffix[-3:] if len(suffix) >= 3 else suffix
            return f"+{region}**{s}"
        return f"+{region}**"
    return raw or "Unknown"


def extract_letter_masked(text: str) -> Optional[Tuple[str, str]]:
    if not text:
        return None
    m = re.search(
        rf'(?<!\d)\+?(\d{{2,8}}){LETTER_MASK_CLASS}{{1,15}}(\d{{2,7}})(?!\d)',
        text
    )
    if m:
        return (m.group(1), m.group(2))
    return None


def _db_find_by_suffix(prefix: str, suffix: str, country: Optional[str] = None) -> List[str]:
    def _op(conn):
        c = conn.cursor()
        sql = "SELECT phone FROM numbers WHERE phone LIKE ? AND phone LIKE ?"
        params: List[str] = [f"+{prefix}%", f"%{suffix}"]
        if country:
            sql += " AND UPPER(country) = ?"
            params.append(country.upper())
        c.execute(sql, params)
        return [row[0] for row in c.fetchall()]
    with db_lock:
        return _db_exec(_op) or []


def _db_find_by_prefix(prefix: str, country: Optional[str] = None) -> List[str]:
    def _op(conn):
        c = conn.cursor()
        sql = "SELECT phone FROM numbers WHERE phone LIKE ?"
        params: List[str] = [f"+{prefix}%"]
        if country:
            sql += " AND UPPER(country) = ?"
            params.append(country.upper())
        c.execute(sql, params)
        return [row[0] for row in c.fetchall()]
    with db_lock:
        return _db_exec(_op) or []

def db_get_suffix_candidates(suffix: str, region: Optional[str] = None) -> List[str]:
    if not suffix or len(suffix) < 3:
        return []
    def _op(conn):
        c = conn.cursor()
        sql = "SELECT DISTINCT phone FROM numbers WHERE phone LIKE ?"
        params: List[str] = [f"%{suffix}"]
        if region and len(region) == 2:
            sql += " AND UPPER(country) = ?"
            params.append(region.upper())
        c.execute(sql, params)
        return [r[0] for r in c.fetchall()]
    with db_lock:
        return _db_exec(_op) or []


def db_get_assigned_from_candidates(candidates: List[str]) -> List[str]:
    if not candidates:
        return []
    def _op(conn):
        c = conn.cursor()
        placeholders = ",".join("?" * len(candidates))
        c.execute(
            f"SELECT DISTINCT phone FROM number_assignments WHERE phone IN ({placeholders})",
            candidates,
        )
        return [r[0] for r in c.fetchall()]
    with db_lock:
        return _db_exec(_op) or []


def db_delete_numbers_bulk(phones: List[str]) -> int:
    if not phones:
        return 0
    def _op(conn):
        c = conn.cursor()
        placeholders = ",".join("?" * len(phones))
        c.execute(f"DELETE FROM numbers WHERE phone IN ({placeholders})", phones)
        c.execute(f"DELETE FROM number_assignments WHERE phone IN ({placeholders})", phones)
        deleted = c.rowcount
        conn.commit()
        return deleted
    with db_lock:
        return int(_db_exec(_op) or 0)

def db_find_premium_emoji_phone(text: str, otp: Optional[str] = None) -> Optional[str]:
    if not text:
        return None
    work_text = text
    if otp:
        otp_clean = re.sub(r"\D", "", otp)
        if otp_clean:
            work_text = work_text.replace(otp, " ")
            if len(otp_clean) == 6:
                work_text = work_text.replace(f"{otp_clean[:3]}-{otp_clean[3:]}", " ")
    pattern = r"(?<!\d)(\d{5,10})[^\d]{1,60}?(\d{2,4})(?!\d)"
    for m in re.finditer(pattern, work_text):
        frag1, frag2 = m.group(1), m.group(2)
        if len(frag1) + len(frag2) < 8:
            continue
        prefix_tries = [frag1]
        if len(frag1) > 3:
            prefix_tries.append(frag1[:3])
            prefix_tries.append(frag1[-3:])
        for prefix_try in prefix_tries:
            results = _db_find_by_suffix(prefix_try, frag2)
            if len(results) == 1:
                logger.info(f"PREMIUM_MATCH | frag1={frag1} frag2={frag2} -> {results[0]}")
                return results[0]
            if len(results) > 1:
                best = _pick_best_from_candidates(results)
                if best:
                    logger.info(f"PREMIUM_MATCH_BEST | frag1={frag1} frag2={frag2} -> {best}")
                    return best
    return None

def _db_find_by_suffix_only(suffix: str, region: Optional[str] = None) -> List[str]:
    if not suffix:
        return []
    def _op(conn):
        c = conn.cursor()
        sql = "SELECT DISTINCT phone FROM numbers WHERE phone LIKE ?"
        params: List[str] = [f"%{suffix}"]
        if region and len(region) == 2:
            sql += " AND UPPER(country) = ?"
            params.append(region.upper())
        c.execute(sql, params)
        return [r[0] for r in c.fetchall()]
    with db_lock:
        return _db_exec(_op) or []

def db_find_unique_masked_phone(text: str, region_hint: Optional[str] = None) -> Optional[str]:
    if not text:
        return None
    normalized = _normalize_for_mask(text)
    scoped = region_hint if region_hint and len(region_hint) == 2 else None

    masks_with_suffix = re.findall(
        rf"(?<!\d)\+?(\d{{2,8}})\s*{MASK_CLASS}{{2,15}}\s*(\d{{2,7}})(?!\d)",
        normalized,
    )
    for prefix, suffix in masks_with_suffix:
        matches = _db_find_by_suffix(prefix, suffix, scoped)
        if not matches and scoped:
            matches = _db_find_by_suffix(prefix, suffix)
        unique = list(dict.fromkeys(matches))
        if len(unique) == 1:
            return unique[0]

    prefix_masks = re.findall(
        rf"(?<!\d)\+?(\d{{2,15}})\s*({MASK_CLASS}{{2,15}})(?!\d)(?!{MASK_CLASS})",
        normalized,
    )
    for prefix, mask_chars in prefix_masks:
        matches = _db_find_by_prefix(prefix, scoped)
        if not matches and scoped:
            matches = _db_find_by_prefix(prefix)
        unique = list(dict.fromkeys(matches))
        if len(unique) == 1:
            return unique[0]
        if len(unique) > 1:
            target_len = len(prefix) + len(mask_chars)
            filtered = [m for m in unique if len(re.sub(r"\D", "", m)) == target_len]
            if len(filtered) == 1:
                return filtered[0]

    return None


def resolve_active_number(raw_number: str, text: str = "", region_hint: Optional[str] = None) -> Tuple[Optional[str], str]:
    normalized = normalize_phone(raw_number) if raw_number else None
    if normalized and db_number_exists(normalized):
        return normalized, "exact"

    if text:
        explicit_prefix = extract_explicit_prefix(text)
        letter_mask = extract_letter_masked(text)

        if explicit_prefix and letter_mask:
            _, suffix = letter_mask
            matches = _db_find_by_suffix(explicit_prefix, suffix, region_hint)
            if not matches and region_hint:
                matches = _db_find_by_suffix(explicit_prefix, suffix)
            unique = list(dict.fromkeys(matches))
            if len(unique) == 1:
                return unique[0], "explicit-prefix-mask"

        if explicit_prefix and not letter_mask:
            matches = _db_find_by_prefix(explicit_prefix, region_hint)
            if not matches and region_hint:
                matches = _db_find_by_prefix(explicit_prefix)
            unique = list(dict.fromkeys(matches))
            if len(unique) == 1:
                return unique[0], "explicit-prefix-only"

    if text:
        masked_match = db_find_unique_masked_phone(text, region_hint)
        if masked_match:
            return masked_match, "masked-text"

    if text:
        prs_region, prs_prefix, prs_suffix = extract_plus_region_suffix(text)
        if prs_region and prs_prefix and prs_suffix:
            matches = _db_find_by_suffix(prs_prefix, prs_suffix, prs_region)
            unique = list(dict.fromkeys(matches))
            if len(unique) == 1:
                return unique[0], "plus-region-suffix"

    if text:
        rps_region, rps_prefix, rps_suffix = extract_region_prefix_suffix(text)
        if rps_region and rps_prefix and rps_suffix:
            matches = _db_find_by_suffix(rps_prefix, rps_suffix, rps_region)
            unique = list(dict.fromkeys(matches))
            if len(unique) == 1:
                return unique[0], "region-prefix-suffix"

    if raw_number and raw_number != "Unknown":
        masked_match = db_find_unique_masked_phone(raw_number, region_hint)
        if masked_match:
            return masked_match, "masked-input"

    if text:
        for m in re.finditer(r"\+?\d{10,15}", _normalize_for_mask(text)):
            candidate = normalize_phone(m.group(0))
            if candidate and db_number_exists(candidate):
                return candidate, "text-scan"

    if text:
        letter_mask = extract_letter_masked(text)
        if letter_mask:
            prefix, suffix = letter_mask
            matches = _db_find_by_suffix(prefix, suffix, region_hint)
            if not matches and region_hint:
                matches = _db_find_by_suffix(prefix, suffix)
            unique = list(dict.fromkeys(matches))
            if len(unique) == 1:
                return unique[0], "letter-mask"

    return None, "unmatched"


def get_range_from_number(phone: str) -> Optional[str]:
    if not phone or phone == "Unknown":
        return None
    s = str(phone)
    if "**" in s or "*" in s:
        try:
            cleaned = re.sub(r"[^\d+]", "", s.replace("*", "0"))
            if cleaned and len(cleaned) > 3:
                parsed = phonenumbers.parse(cleaned if cleaned.startswith("+") else "+" + cleaned, None)
                rc = phonenumbers.region_code_for_number(parsed) or "XX"
                if rc != "XX" and rc in _recent_prefixes_by_region:
                    return _recent_prefixes_by_region[rc]
        except Exception:
            pass
        return None
    try:
        parsed = phonenumbers.parse(s if s.startswith("+") else "+" + s, None)
        cc = str(parsed.country_code)
        national = str(parsed.national_number)
        if len(national) < 5:
            return None
        prefix = f"{cc}{national[:5]}"
        rc = phonenumbers.region_code_for_number(parsed) or "XX"
        if rc != "XX":
            _recent_prefixes_by_region[rc] = prefix
        return prefix
    except Exception:
        return None


def db_get_numbers_by_range(prefix: str, limit: int = 20) -> List[str]:
    if not prefix:
        return []
    prefix = re.sub(r"\D", "", prefix)
    if not prefix:
        return []
    def _op(conn):
        c = conn.cursor()
        c.execute(
            "SELECT phone FROM numbers WHERE phone LIKE ? ORDER BY RANDOM() LIMIT ?",
            (f"+{prefix}%", limit)
        )
        return [row[0] for row in c.fetchall()]
    with db_lock:
        return _db_exec(_op) or []


def _queue_service_push(path: str, payload: Optional[dict], method: str = "POST"):
    if not SERVICE_API_URL or not SERVICE_API_KEY:
        return
    try:
        payload_str = json.dumps(payload) if payload else ""
        def _op(conn):
            c = conn.cursor()
            c.execute("INSERT INTO service_push_queue (path, payload, method) VALUES (?, ?, ?)",
                      (path, payload_str, method))
            conn.commit()
        with db_lock:
            _db_exec(_op)
    except Exception as e:
        logger.error(f"Failed to queue service push: {e}")


def _fire_service_push(path: str, payload: Optional[dict], method: str = "POST"):
    _queue_service_push(path, payload, method)


async def service_push_worker():
    logger.info("Service push worker started")
    while True:
        try:
            await asyncio.sleep(2)
            if not SERVICE_API_URL or not SERVICE_API_KEY:
                continue

            def _get_batch():
                def _op(conn):
                    c = conn.cursor()
                    c.execute("SELECT id, path, payload, method FROM service_push_queue ORDER BY id ASC LIMIT 50")
                    return c.fetchall()
                with db_lock:
                    return _db_exec(_op) or []

            batch = await asyncio.to_thread(_get_batch)
            if not batch:
                continue

            success_ids = []
            for row in batch:
                row_id, path, payload_str, method = row
                payload = json.loads(payload_str) if payload_str else None
                url = f"{SERVICE_API_URL}/{path.lstrip('/')}"
                headers = {"x-api-key": SERVICE_API_KEY, "Content-Type": "application/json"}
                try:
                    if method == "DELETE":
                        r = await asyncio.to_thread(requests.delete, url, headers=headers, timeout=10)
                    else:
                        r = await asyncio.to_thread(requests.post, url, json=payload, headers=headers, timeout=10)
                    if r.status_code == 200:
                        success_ids.append(row_id)
                    else:
                        logger.warning(f"Service push failed ({path}) -> HTTP {r.status_code}")
                except Exception as e:
                    logger.error(f"Service push error ({path}): {e}")

            if success_ids:
                def _delete_batch():
                    def _op(conn):
                        c = conn.cursor()
                        placeholders = ",".join("?" * len(success_ids))
                        c.execute(f"DELETE FROM service_push_queue WHERE id IN ({placeholders})", success_ids)
                        conn.commit()
                    with db_lock:
                        _db_exec(_op)
                await asyncio.to_thread(_delete_batch)

        except Exception as e:
            logger.error(f"service_push_worker error: {e}")


def db_remove_number(phone: str, sync_panel: bool = True):
    def _op(conn):
        c = conn.cursor()
        c.execute("DELETE FROM numbers WHERE phone = ?", (phone,))
        c.execute("DELETE FROM number_assignments WHERE phone = ?", (phone,))
        conn.commit()
    with db_lock:
        _db_exec(_op)
    if sync_panel:
        _fire_service_push("api/numbers", {"action": "delete", "phone": phone})


def db_clear_all_numbers(sync_panel: bool = False):
    def _op(conn):
        c = conn.cursor()
        c.execute("DELETE FROM numbers")
        c.execute("DELETE FROM number_assignments")
        conn.commit()
    with db_lock:
        _db_exec(_op)


def db_remove_numbers_by_country(country: str, sync_panel: bool = False) -> int:
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT phone FROM numbers WHERE country = ?", (country,))
        phones = [row[0] for row in c.fetchall()]
        c.execute("DELETE FROM numbers WHERE country = ?", (country,))
        for phone in phones:
            c.execute("DELETE FROM number_assignments WHERE phone = ?", (phone,))
        conn.commit()
        return phones
    with db_lock:
        phones = _db_exec(_op) or []
    return len(phones)


def db_remove_numbers_by_service_and_country(service: str, country: str, sync_panel: bool = False) -> Tuple[int, List[str]]:
    def _op(conn):
        c = conn.cursor()
        c.execute(
            "SELECT phone FROM numbers WHERE country = ? AND LOWER(source) = LOWER(?)",
            (country, service),
        )
        phones = [row[0] for row in c.fetchall()]
        c.execute(
            "DELETE FROM numbers WHERE country = ? AND LOWER(source) = LOWER(?)",
            (country, service),
        )
        for phone in phones:
            c.execute("DELETE FROM number_assignments WHERE phone = ?", (phone,))
        conn.commit()
        return phones
    with db_lock:
        phones = _db_exec(_op) or []
    return len(phones), phones


def db_get_countries_with_counts():
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT country, COUNT(*) FROM numbers GROUP BY country")
        return {row[0]: row[1] for row in c.fetchall()}
    with db_lock:
        return _db_exec(_op) or {}


def db_get_services_with_counts():
    def _op(conn):
        c = conn.cursor()
        placeholders = ",".join("?" * len(NON_SERVICE_SOURCES))
        c.execute(f"SELECT source, COUNT(*) FROM numbers WHERE source NOT IN ({placeholders}) GROUP BY source",
                  NON_SERVICE_SOURCES)
        return {row[0]: row[1] for row in c.fetchall()}
    with db_lock:
        return _db_exec(_op) or {}


def db_get_countries_by_service(service: str):
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT country, COUNT(*) FROM numbers WHERE LOWER(source) = LOWER(?) GROUP BY country",
                  (service,))
        return {row[0]: row[1] for row in c.fetchall()}
    with db_lock:
        return _db_exec(_op) or {}


def db_get_random_numbers_by_country(country, limit=3, source_type=None):
    def _op(conn):
        c = conn.cursor()
        if source_type:
            c.execute("SELECT phone FROM numbers WHERE country = ? AND LOWER(source) = LOWER(?) ORDER BY RANDOM() LIMIT ?",
                      (country, source_type, limit))
        else:
            c.execute("SELECT phone FROM numbers WHERE country = ? ORDER BY RANDOM() LIMIT ?", (country, limit))
        return [row[0] for row in c.fetchall()]
    with db_lock:
        return _db_exec(_op) or []


def db_save_otp_history(number, service, otp, source):
    def _op(conn):
        c = conn.cursor()
        c.execute("INSERT INTO otp_history (number, service, otp, source) VALUES (?, ?, ?, ?)",
                  (number, service, otp or "N/A", source))
        conn.commit()
    with db_lock:
        _db_exec(_op)


def db_clear_otp_history(sync_panel: bool = True) -> int:
    def _op(conn):
        c = conn.cursor()
        c.execute("DELETE FROM otp_history")
        deleted = c.rowcount
        c.execute("DELETE FROM seen_otps")
        conn.commit()
        return deleted
    with db_lock:
        deleted = int(_db_exec(_op) or 0)
    save_json(OTP_STORE_FILE, {})
    if sync_panel:
        _fire_service_push("api/otps", None, method="DELETE")
    return deleted


def db_get_otp_count():
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM otp_history")
        row = c.fetchone()
        return row[0] if row else 0
    with db_lock:
        return int(_db_exec(_op) or 0)


def db_assign_number(user_id, phone, bot_token=None):
    def _op(conn):
        c = conn.cursor()
        c.execute("INSERT OR REPLACE INTO number_assignments (user_id, phone, bot_token) VALUES (?, ?, ?)",
                  (user_id, phone, bot_token))
        conn.commit()
    with db_lock:
        _db_exec(_op)


def db_get_all_users_by_number(phone):
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT user_id, bot_token FROM number_assignments WHERE phone = ?", (phone,))
        return c.fetchall()
    with db_lock:
        return _db_exec(_op) or []


def db_get_user_assignments(user_id) -> List[str]:
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT phone FROM number_assignments WHERE user_id = ?", (user_id,))
        return [row[0] for row in c.fetchall()]
    with db_lock:
        return _db_exec(_op) or []


def db_get_user_assignments_filtered(user_id, country, service, otp_type=None) -> List[str]:
    def _op(conn):
        c = conn.cursor()
        if otp_type:
            c.execute(
                "SELECT na.phone FROM number_assignments na "
                "JOIN numbers n ON na.phone = n.phone "
                "WHERE na.user_id = ? AND n.country = ? AND LOWER(n.source) = LOWER(?) AND LOWER(COALESCE(n.otp_type, 'sms')) = LOWER(?)",
                (user_id, country, service, otp_type),
            )
        else:
            c.execute(
                "SELECT na.phone FROM number_assignments na "
                "JOIN numbers n ON na.phone = n.phone "
                "WHERE na.user_id = ? AND n.country = ? AND LOWER(n.source) = LOWER(?)",
                (user_id, country, service),
            )
        return [row[0] for row in c.fetchall()]
    with db_lock:
        return _db_exec(_op) or []


def db_clear_user_assignments(user_id) -> List[str]:
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT phone FROM number_assignments WHERE user_id = ?", (user_id,))
        phones = [row[0] for row in c.fetchall()]
        c.execute("DELETE FROM number_assignments WHERE user_id = ?", (user_id,))
        conn.commit()
        return phones
    with db_lock:
        return _db_exec(_op) or []


def db_find_otps_by_pattern(prefix: str, suffix: str) -> List[Tuple[str, str, str, str, str]]:
    def _op(conn):
        c = conn.cursor()
        c.execute(
            "SELECT number, service, otp, source, received_at FROM otp_history "
            "WHERE number LIKE ? AND number LIKE ? ORDER BY received_at DESC LIMIT 50",
            (f"+{prefix}%", f"%{suffix}")
        )
        return c.fetchall()
    with db_lock:
        return _db_exec(_op) or []


def db_get_services_from_history() -> List[str]:
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT DISTINCT service FROM otp_history WHERE service IS NOT NULL AND service != ''")
        rows = c.fetchall()
        services = []
        for (svc,) in rows:
            if svc:
                norm = normalize_service_name(svc)
                if norm and norm not in services:
                    services.append(norm)
        return sorted(services)
    with db_lock:
        return _db_exec(_op) or []


def db_get_countries_from_history(service: Optional[str] = None) -> Dict[str, int]:
    def _op(conn):
        c = conn.cursor()
        if service:
            c.execute("SELECT number FROM otp_history WHERE LOWER(service) = LOWER(?)", (service,))
        else:
            c.execute("SELECT number FROM otp_history")
        rows = c.fetchall()
        countries: Dict[str, int] = {}
        for (num,) in rows:
            if not num or num == "Unknown":
                continue
            try:
                rc = phonenumbers.region_code_for_number(phonenumbers.parse(num, None)) or "XX"
            except Exception:
                rc = "XX"
            if rc != "XX" and rc in REGION_NAME_MAP:
                countries[rc] = countries.get(rc, 0) + 1
        return countries
    with db_lock:
        return _db_exec(_op) or {}


def db_search_otps_any(user_input: str) -> List[Tuple[str, str, str, str, str]]:
    if not user_input:
        return []
    clean = re.sub(r"[^\d]", "", user_input or "")
    if not clean or len(clean) < 2:
        return []
    def _op(conn):
        c = conn.cursor()
        results = []
        seen = set()

        if len(clean) >= 10:
            c.execute(
                "SELECT number, service, otp, source, received_at FROM otp_history "
                "WHERE number = ? ORDER BY received_at DESC LIMIT 30",
                (f"+{clean}",)
            )
            for row in c.fetchall():
                if row[0] not in seen:
                    seen.add(row[0])
                    results.append(row)

        c.execute(
            "SELECT number, service, otp, source, received_at FROM otp_history "
            "WHERE number LIKE ? ORDER BY received_at DESC LIMIT 30",
            (f"%{clean}",)
        )
        for row in c.fetchall():
            if row[0] not in seen:
                seen.add(row[0])
                results.append(row)

        if len(results) < 15:
            c.execute(
                "SELECT number, service, otp, source, received_at FROM otp_history "
                "ORDER BY received_at DESC LIMIT 800"
            )
            for row in c.fetchall():
                num = row[0] or ""
                if num in seen:
                    continue
                num_pattern = re.escape(num)
                num_pattern = num_pattern.replace(r"\*\*", r"\d+")
                num_pattern = num_pattern.replace(r"\*", r"\d")
                for candidate in (f"+{clean}", clean):
                    try:
                        if re.fullmatch(num_pattern, candidate):
                            seen.add(num)
                            results.append(row)
                            break
                    except Exception:
                        pass

        return results[:30]
    with db_lock:
        return _db_exec(_op) or []


def db_get_traffic_by_country() -> Dict[str, int]:
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT number FROM otp_history")
        rows = c.fetchall()
        counts = {}
        for (num,) in rows:
            if not num:
                continue
            try:
                rc = phonenumbers.region_code_for_number(phonenumbers.parse(num, None)) or "XX"
            except Exception:
                rc = "XX"
            counts[rc] = counts.get(rc, 0) + 1
        return counts
    with db_lock:
        return _db_exec(_op) or {}


def esc(text: Any) -> str:
    return html.escape(str(text or ""), quote=False)


def normalize_phone(raw: str) -> Optional[str]:
    digits = re.sub(r"\D", "", raw or "")
    if not digits:
        return None
    if digits.startswith("00"):
        digits = digits[2:]
    if len(digits) < 8 or len(digits) > 15:
        return None
    return "+" + digits


def get_flag_emoji(region_code: str) -> str:
    if not region_code or len(region_code) != 2:
        return "🌍"
    return chr(ord(region_code[0]) + 127397) + chr(ord(region_code[1]) + 127397)


def region_to_flag(region_code: str) -> str:
    return get_flag_emoji(region_code)


def flag_to_region(flag: str) -> Optional[str]:
    if not flag:
        return None
    try:
        chars = [c for c in flag]
        if len(chars) >= 2:
            r1 = chr(ord(chars[0]) - 127397)
            r2 = chr(ord(chars[1]) - 127397)
            if r1.isalpha() and r2.isalpha():
                return (r1 + r2).upper()
    except Exception:
        pass
    return None


def parse_country_from_text(text: str) -> Tuple[str, str]:
    region_code = "XX"
    flag_emoji = "🌍"
    if not text:
        return region_code, flag_emoji
    hash_match = re.search(r"#([A-Za-z]{2})\b", text)
    if hash_match:
        candidate = hash_match.group(1).upper()
        if candidate in REGION_NAME_MAP:
            return candidate, region_to_flag(candidate)
    flag_pattern = re.compile(r"[\U0001F1E6-\U0001F1FF]{2}")
    flag_match = flag_pattern.search(text)
    if flag_match:
        flag_emoji = flag_match.group(0)
        rc = flag_to_region(flag_emoji)
        if rc and rc in REGION_NAME_MAP:
            return rc, flag_emoji
    return region_code, flag_emoji

_COUNTRY_NAME_TO_REGION: Dict[str, str] = {}
for _rc, _cn in REGION_NAME_MAP.items():
    _COUNTRY_NAME_TO_REGION[_cn.strip().lower()] = _rc

_COUNTRY_NAME_TO_REGION.update({
    "ivory coast": "CI", "cote d'ivoire": "CI", "côte d'ivoire": "CI",
    "uk": "GB", "united kingdom": "GB", "great britain": "GB",
    "usa": "US", "united states": "US", "united states of america": "US",
    "uae": "AE", "united arab emirates": "AE",
    "cambodia": "KH", "mali": "ML", "senegal": "SN", "guinea": "GN",
    "dominican rep": "DO", "dr congo": "CD", "south korea": "KR",
    "north korea": "KP", "russia": "RU",
})


def country_name_to_region(name: str) -> Optional[str]:
    if not name:
        return None
    key = name.strip().lower()
    if key in _COUNTRY_NAME_TO_REGION:
        return _COUNTRY_NAME_TO_REGION[key]
    for k, v in _COUNTRY_NAME_TO_REGION.items():
        if key in k or k in key:
            return v
    return None


def _load_auto_last_id() -> int:
    try:
        if os.path.exists(AUTO_LAST_ID_FILE):
            with open(AUTO_LAST_ID_FILE, "r", encoding="utf-8") as f:
                return int(json.load(f).get("last_id", 0))
    except Exception as e:
        logger.error(f"load auto_last_id failed: {e}")
    return 0


def _save_auto_last_id(last_id: int):
    try:
        with open(AUTO_LAST_ID_FILE, "w", encoding="utf-8") as f:
            json.dump({"last_id": int(last_id)}, f)
    except Exception as e:
        logger.error(f"save auto_last_id failed: {e}")


def _auto_fetch_latest_id() -> int:
    try:
        r = requests.get(
            f"{AUTO_SOURCE_URL}/api/latest",
            params={"limit": 1, "token": AUTO_SOURCE_TOKEN},
            timeout=10,
        )
        if r.status_code != 200:
            logger.warning(f"auto source HTTP {r.status_code}")
            return 0
        data = r.json()
        if isinstance(data, list) and data:
            return int(data[0].get("id", 0))
        if isinstance(data, dict):
            otps = data.get("otps") or []
            if otps:
                return int(otps[0].get("id", 0))
    except Exception as e:
        logger.error(f"_auto_fetch_latest_id error: {e}")
    return 0


def get_country_name_from_region(region_code: str) -> str:
    if not region_code or len(region_code) != 2:
        return "Unknown"
    if region_code in REGION_NAME_MAP:
        return REGION_NAME_MAP[region_code]
    try:
        country_code = phonenumbers.country_code_for_region(region_code)
        dummy = phonenumbers.parse(f"+{country_code}123456789")
        return phonenumbers.geocoder.description_for_number(dummy, "en") or region_code
    except Exception:
        return region_code


def mask_phone(number_str: str) -> str:
    if not number_str:
        return str(number_str or "")
    s = str(number_str)
    if "**" in s:
        return s
    digits = re.sub(r"\D", "", s)
    if not digits:
        return s
    try:
        parsed = phonenumbers.parse(s if s.startswith("+") else "+" + s, None)
        cc = str(parsed.country_code)
        national = str(parsed.national_number)
    except Exception:
        cc = digits[:3] if digits[0] == "1" else digits[:2]
        national = digits[len(cc):]
    if len(national) < 3:
        return f"+{cc}**"
    return f"+{cc}**{national[-3:]}"


def get_country_name(region_code: str) -> str:
    return get_country_name_from_region(region_code)


def _strip_prefix_lines_for_otp(message: str) -> str:
    if not message:
        return message
    cleaned = re.sub(
        r'(?:#️⃣\s*)?(?:Prefix|Pref)[:\s]*(?:\/[a-zA-Z]*\s*)?\+?\d{4,15}',
        ' ', message, flags=re.IGNORECASE
    )
    cleaned = re.sub(r'/pre\s*\+?\d{4,15}', ' ', cleaned, flags=re.IGNORECASE)
    return cleaned


def extract_otp(message: str) -> Optional[str]:
    if not message:
        return None
    cleaned_msg = _strip_prefix_lines_for_otp(message)
    labeled = [
        (r"(?:otp|code|pin|password|verification|verify|passcode|token|auth)\s*[:\-]?\s*(\d{3})[\- ](\d{3})(?!\d)", "split"),
        (r"(?:otp|code|pin|password|verification|verify|passcode|token|auth)\s*[:\-]?\s*(\d{4})[\- ](\d{4})(?!\d)", "split"),
        (r"(?:otp|code|pin|password|verification|verify|passcode|token|auth)\s*[:\-]?\s*(\d{6})(?!\d)", "single"),
        (r"(?:otp|code|pin|password|verification|verify|passcode|token|auth)\s*[:\-]?\s*(\d{5})(?!\d)", "single"),
        (r"(?:otp|code|pin|password|verification|verify|passcode|token|auth)\s*[:\-]?\s*(\d{8})(?!\d)", "single"),
        (r"(?:otp|code|pin|password|verification|verify|passcode|token|auth)\s*[:\-]?\s*(\d{4})(?!\d)", "single"),
    ]
    reverse_labeled = [
        (r"(?<!\d)(\d{3})[\- ](\d{3})\s+(?:is\s+)?(?:your\s+)?[\w\s]{0,40}(?:otp|code|verification|pin|passcode)", "split"),
        (r"(?<!\d)(\d{4})[\- ](\d{4})\s+(?:is\s+)?(?:your\s+)?[\w\s]{0,40}(?:otp|code|verification|pin|passcode)", "split"),
        (r"(?<!\d)(\d{6})\s+(?:is\s+)?(?:your\s+)?[\w\s]{0,40}(?:otp|code|verification|pin|passcode)", "single"),
        (r"(?<!\d)(\d{5})\s+(?:is\s+)?(?:your\s+)?[\w\s]{0,40}(?:otp|code|verification|pin|passcode)", "single"),
        (r"(?<!\d)(\d{4})\s+(?:is\s+)?(?:your\s+)?[\w\s]{0,40}(?:otp|code|verification|pin|passcode)", "single"),
        (r"(?<!\d)(\d{8})\s+(?:is\s+)?(?:your\s+)?[\w\s]{0,40}(?:otp|code|verification|pin|passcode)", "single"),
    ]
    for pattern_list in (labeled, reverse_labeled):
        for pat, kind in pattern_list:
            m = re.search(pat, cleaned_msg, re.IGNORECASE)
            if m:
                return m.group(1) + m.group(2) if kind == "split" else m.group(1)
    m = re.search(r"(?<![\d+])(\d{3})[\- ](\d{3})(?!\d)", cleaned_msg)
    if m:
        return m.group(1) + m.group(2)
    m = re.search(r"(?<![\d+])(\d{4})[\- ](\d{4})(?!\d)", cleaned_msg)
    if m:
        return m.group(1) + m.group(2)
    for length in (6, 5, 8):
        for m in re.finditer(rf"(?<![\d+])\d{{{length}}}(?!\d)", cleaned_msg):
            return m.group(0)
    return None


def extract_all_button_texts(message_obj) -> List[str]:
    texts: List[str] = []
    try:
        buttons = getattr(message_obj, "buttons", None)
        if buttons:
            for row in buttons:
                for b in row:
                    t = getattr(b, "text", None)
                    if t:
                        texts.append(str(t))
    except Exception:
        pass
    try:
        rm = getattr(message_obj, "reply_markup", None)
        if rm:
            d = rm.to_dict() if hasattr(rm, "to_dict") else None
            if d and isinstance(d, dict):
                for r in d.get("rows", []):
                    for b in r.get("buttons", []):
                        for k in ("text", "copy_text", "data", "url"):
                            v = b.get(k)
                            if v is None:
                                continue
                            if isinstance(v, dict):
                                v = v.get("text", "")
                            if isinstance(v, str) and v:
                                texts.append(v)
    except Exception:
        pass
    seen = []
    for t in texts:
        if t and t not in seen:
            seen.append(t)
    return seen


def extract_otp_from_buttons(message_obj) -> Optional[str]:
    for t in extract_all_button_texts(message_obj):
        otp = extract_otp(t)
        if otp:
            return otp
    return None


def extract_number_from_text(text: str) -> Optional[str]:
    if not text:
        return None
    cleaned = re.sub(r'[\(\)\[\]\{\}]', '', text)
    cleaned = re.sub(r'(?<=\d)[\s\-\.]+(?=\d)', '', cleaned)
    for p in [r"\+\d{10,15}", r"(?<!\d)\d{11,15}(?!\d)", r"(?<!\d)\d{10}(?!\d)"]:
        for m in re.finditer(p, cleaned):
            val = m.group(0)
            digits = re.sub(r"\D", "", val)
            if 10 <= len(digits) <= 15:
                return "+" + digits
    return None


def extract_masked_number(text: str) -> Optional[str]:
    if not text:
        return None
    normalized = _normalize_for_mask(text)
    patterns = [
        rf"\+?(\d{{2,8}}){MASK_CLASS}{{2,15}}(\d{{2,7}})",
        rf"(?:Number|Num|Range)[:\s]+(\+?\d{{2,7}}){MASK_CLASS}{{2,10}}(\d{{2,6}})",
        rf"\+?(\d{{2,8}}){LETTER_MASK_CLASS}{{1,15}}(\d{{2,7}})",
    ]
    for p in patterns:
        m = re.search(p, normalized)
        if m:
            prefix = re.sub(r"\D", "", m.group(1))
            suffix = re.sub(r"\D", "", m.group(2))
            if len(prefix) >= 2 and len(suffix) >= 2:
                return f"+{prefix}••••{suffix[-3:]}"
    return None


def _is_whatsapp_related(text: str) -> bool:
    if not text:
        return False
    low = text.lower()
    if "whatsapp" in low or "what's app" in low or "whats app" in low:
        return True
    if re.search(r"\bwa\b", low):
        return True
    if re.search(r"\bwa[\s\-_]*business\b", low):
        return True
    if re.search(r"\bwa[\s\-_]*biz\b", low):
        return True
    if re.search(r"\bwhatsapp[\s\-_]*business\b", low):
        return True
    if re.search(r"\bbusiness[\s\-_]*whatsapp\b", low):
        return True
    return False


def _looks_like_garbage_service(candidate: str) -> bool:
    if not candidate:
        return True
    low = candidate.lower().strip()
    if len(low) > 25:
        return True
    garbage_words = {
        "account", "register", "registered", "registering", "being",
        "message", "sms", "otp", "verification", "verify", "code",
        "password", "login", "signin", "signup", "sign", "pin",
        "you", "your", "yours", "this", "that", "the", "is", "was",
        "has", "have", "been", "will", "now", "just", "new", "old",
    }
    tokens = re.findall(r"[a-z]+", low)
    if not tokens:
        return True
    for t in tokens:
        if t in garbage_words:
            return True
    if len(tokens) > 3:
        return True
    return False


def normalize_service_name(value: Optional[str], default: str = "Unknown") -> str:
    candidate = re.sub(r"\s+", " ", str(value or "")).strip(" -:|•")
    if not candidate:
        return default
    low = candidate.lower()
    if _is_whatsapp_related(candidate):
        return "WhatsApp"
    for keyword, canonical in SERVICE_KEYWORDS.items():
        if re.search(r"\b" + re.escape(keyword) + r"\b", low):
            return canonical
    if low in {"unknown", "n/a", "na", "none", "other", ""}:
        return default
    if _looks_like_garbage_service(candidate):
        return default
    candidate = re.sub(r"[^A-Za-z0-9 .&+_'\-]", "", candidate).strip()
    return candidate[:25] if len(candidate) >= 2 else default


def _service_display_name(src: str) -> str:
    if not src:
        return "Mixed"
    normalized = normalize_service_name(src, "")
    if not normalized or normalized == "Unknown":
        return src.strip().capitalize() if src.strip() else "Mixed"
    return normalized


def detect_service(text: str, default: str = "Unknown") -> str:
    if not text:
        return "Unknown"
    if _is_whatsapp_related(text):
        return "WhatsApp"
    m = re.search(r"(?:Service|Svc|App)\s*[:\-]\s*([A-Za-z0-9][A-Za-z0-9\s\.\-]{1,30})", text, re.IGNORECASE)
    if m:
        candidate = m.group(1).strip().split("\n")[0].strip()
        if candidate and 2 <= len(candidate) <= 25 and not _looks_like_garbage_service(candidate):
            norm = normalize_service_name(candidate, "")
            if norm and norm != "Unknown":
                return norm
    low = text.lower()
    for k, v in SERVICE_KEYWORDS.items():
        if re.search(r"\b" + re.escape(k) + r"\b", low):
            return v
    return "Unknown"


def format_otp_code(otp: Optional[str]) -> str:
    code = re.sub(r"\D", "", str(otp or ""))
    if not code:
        return "N/A"
    if len(code) == 6:
        return f"{code[:3]}-{code[3:]}"
    return code


def _format_number_display(cc: str, service: str, numbers: List[str], prefix: Optional[str] = None, price_display: Optional[str] = None) -> str:
    flag = get_flag_emoji(cc) if cc and cc != "XX" else "🌍"
    cname = get_country_name(cc) if cc and cc != "XX" else "Global"
    srv_clean = service if service else "Mixed"
    emoji = SERVICE_EMOJI_MAP.get(srv_clean, "🌟")
    lines = [f"{flag} <b>{esc(cname)}</b> — {emoji} <b>{esc(srv_clean)}</b>"]
    lines.append("━━━━━━━━━━━━━━━━━━━━")
    for n in numbers:
        lines.append(f"📞 <code>{esc(n)}</code>")
    lines.append("━━━━━━━━━━━━━━━━━━━━")
    lines.append("⏳ <b>Waiting for OTP...</b>")
    if prefix:
        lines.append(f"🔑 <b>Prefix:</b> <code>{esc(prefix)}xxxx</code>")
    if price_display:
        lines.append(f"💵 <b>Price:</b> {esc(price_display)}")
    return "\n".join(lines)


def _derive_region_from_prefix_or_numbers(prefix: Optional[str], numbers: List[str]) -> str:
    if numbers:
        try:
            parsed = phonenumbers.parse(numbers[0], None)
            rc = phonenumbers.region_code_for_number(parsed)
            if rc:
                return rc
        except Exception:
            pass
    if prefix:
        try:
            parsed = phonenumbers.parse(f"+{prefix}0000000", None)
            rc = phonenumbers.region_code_for_number(parsed)
            if rc:
                return rc
        except Exception:
            pass
    return "XX"


def format_otp_rich(number, service, otp, sms_text, timestamp=None,
                    source_label=None, region_override=None, flag_override=None):
    if timestamp is None:
        timestamp = datetime.now()
    if region_override and region_override != "XX":
        region = region_override
        flag = flag_override or get_flag_emoji(region_override)
        country_name = get_country_name_from_region(region_override)
    else:
        try:
            parsed = phonenumbers.parse(number if number.startswith("+") else "+" + number)
            region = phonenumbers.region_code_for_number(parsed) or "XX"
        except Exception:
            region = "XX"
        flag = get_flag_emoji(region)
        country_name = get_country_name(region) if region != "XX" else "Unknown"
    masked_num = mask_phone(number) if number and number != "Unknown" else "Unknown"
    service_clean = normalize_service_name(service)
    otp_display = format_otp_code(otp)
    return (
        f"<b>⚡ OTP RECEIVED</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{flag} <b>Country:</b> #{region} ({esc(country_name)})\n"
        f"📞 <b>Number:</b> <code>{esc(masked_num)}</code>\n"
        f"📲 <b>Service:</b> {esc(service_clean)}\n"
        f"🔑 <b>OTP:</b> <code>{esc(otp_display)}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🕒 <code>{timestamp.strftime('%Y-%m-%d %H:%M:%S')}</code>"
    )


def format_otp_official_group(number, service, region=None, flag=None, otp_type=None):
    if not region or region == "XX":
        try:
            parsed = phonenumbers.parse(number if number.startswith("+") else "+" + number)
            region = phonenumbers.region_code_for_number(parsed) or "XX"
        except Exception:
            region = "XX"
    if not flag:
        flag = get_flag_emoji(region)
    masked_num = mask_phone(number) if number and number != "Unknown" else "Unknown"
    service_clean = normalize_service_name(service)
    srv_cap = service_clean.capitalize() if service_clean else "Other"
    emoji = SERVICE_EMOJI_MAP.get(srv_cap, "🌟")
    range_str = get_range_from_number(number) if number and number != "Unknown" else None
    if not range_str:
        range_str = _recent_prefixes_by_region.get(region) if region and region != "XX" else None
    if not range_str:
        try:
            if region and region != "XX":
                cc = phonenumbers.country_code_for_region(region)
                if cc:
                    range_str = f"{cc}XXXX"
        except Exception:
            pass
    if not range_str:
        range_str = "XXXX"

    spoiler_line = ""
    if otp_type == "voice":
        spoiler_line = "\n<tg-spoiler>📞 Sent via Voice Call</tg-spoiler>"
    elif otp_type == "sms":
        spoiler_line = "\n<tg-spoiler>💬 Sent via SMS</tg-spoiler>"

    body = (
        f"{flag} <b>#{region}</b>  ┃  {emoji} <b>{esc(service_clean)}</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"📱 <code>{esc(masked_num)}</code>\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"<blockquote>/pre {range_str}</blockquote>"
        f"{spoiler_line}"
    )
    return body


def official_group_keyboard(otp: Optional[str], range_str: Optional[str] = None) -> InlineKeyboardMarkup:
    row1 = []
    if otp and otp != "N/A":
        row1.append(btn_ok("📋 ᴄᴏᴘʏ ᴏᴛᴘ", copy_text=CopyTextButton(otp)))
    row1.append(btn_pri("📢 ᴄʜᴀɴɴᴇʟ", url=NUMBER_UPDATES_URL))
    buttons = [row1]
    if range_str:
        get_url = f"{BOT_URL}?start=pre_{range_str}"
    else:
        get_url = f"{BOT_URL}?start=number"
    buttons.append([btn_ok("📱 ɢᴇᴛ ɴᴜᴍʙᴇʀ", url=get_url)])
    return InlineKeyboardMarkup(buttons)


def format_otp_personal_official(number, service, otp, timestamp=None, region_override=None, flag_override=None):
    if timestamp is None:
        timestamp = datetime.now()
    if region_override and region_override != "XX":
        region = region_override
        flag = flag_override or get_flag_emoji(region_override)
    else:
        try:
            parsed = phonenumbers.parse(number if number.startswith("+") else "+" + number)
            region = phonenumbers.region_code_for_number(parsed) or "XX"
        except Exception:
            region = "XX"
        flag = get_flag_emoji(region)
    full_num = number if number and number != "Unknown" else "Unknown"
    service_clean = normalize_service_name(service)
    srv_cap = service_clean.capitalize() if service_clean else "Other"
    emoji = SERVICE_EMOJI_MAP.get(srv_cap, "🌟")
    otp_display = format_otp_code(otp)
    return (
        f"<b>╔══════════════════════╗</b>\n"
        f"  <b>{flag} #{region}</b>  │  <code>{esc(full_num)}</code>  │  <b>{emoji} {esc(service_clean)}</b>\n"
        f"<b>╚══════════════════════╝</b>"
    )


def otp_full_keyboard(otp: Optional[str]) -> InlineKeyboardMarkup:
    buttons = []
    if otp and otp != "N/A":
        buttons.append([btn_ok(f"📋 ᴄᴏᴘʏ ᴏᴛᴘ  •  {otp}", copy_text=CopyTextButton(otp))])
    buttons.append([btn_pri("🤖 ʙᴏᴛ", url=BOT_URL), btn_pri("📢 ᴄʜᴀɴɴᴇʟ", url=TG_CHANNEL_URL)])
    buttons.append([btn_pri("📥 ɴᴜᴍʙᴇʀ ᴜᴘᴅᴀᴛᴇꜱ", url=NUMBER_UPDATES_URL)])
    buttons.append([btn_pri("👨‍💻 ᴅᴇᴠᴇʟᴏᴘᴇʀ", url=DEVELOPER_URL)])
    return InlineKeyboardMarkup(buttons)


def otp_personal_official_keyboard(otp: Optional[str], reward_display: Optional[str] = None, reward_pkr: float = 0.0) -> InlineKeyboardMarkup:
    buttons = []
    if otp and otp != "N/A":
        buttons.append([btn_ok(f"📋  {otp}", copy_text=CopyTextButton(otp))])
    if reward_display:
        reward_key = f"{reward_pkr:.6f}"
        buttons.append([btn_ok(f"💰 ᴀᴅᴅᴇᴅ: {reward_display}", callback_data=f"already_added:{reward_display}")])
    else:
        buttons.append([btn_pri("📢 ᴜᴘᴅᴀᴛᴇ ᴄʜᴀɴɴᴇʟ", url=NUMBER_UPDATES_URL)])
    return InlineKeyboardMarkup(buttons)

async def already_added_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    try:
        amount_text = q.data.split(":", 1)[1]
    except Exception:
        amount_text = ""
    await q.answer(f"✅ Already Added: {amount_text}", show_alert=True)

def clone_otp_keyboard(otp: Optional[str], bot_username: Optional[str] = None,
                        channel_url: Optional[str] = None,
                        support_url: Optional[str] = None,
                        bot_url: Optional[str] = None,
                        reward_display: Optional[str] = None) -> InlineKeyboardMarkup:
    buttons = []
    if otp and otp != "N/A":
        buttons.append([btn_ok(f"📋 ᴄᴏᴘʏ ᴏᴛᴘ  •  {otp}", copy_text=CopyTextButton(otp))])
    if reward_display:
        buttons.append([btn_ok(f"💰 ᴀᴅᴅᴇᴅ: {reward_display}", callback_data=f"already_added:{reward_display}")])
    real_bot_url = bot_url or (f"https://t.me/{bot_username}" if bot_username else BOT_URL)
    buttons.append([btn_pri("🤖 ʙᴏᴛ", url=real_bot_url)])
    if channel_url:
        buttons.append([btn_pri("📢 ᴄʜᴀɴɴᴇʟ", url=channel_url)])
    if support_url:
        buttons.append([btn_pri("🎧 ꜱᴜᴘᴘᴏʀᴛ", url=support_url)])
    return InlineKeyboardMarkup(buttons)


async def send_typing(update, context):
    try:
        if update.effective_chat:
            await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    except Exception:
        pass


def get_bot() -> Bot:
    global _shared_bot
    if _shared_bot is None:
        _shared_bot = Bot(token=BOT_TOKEN, request=build_http_request())
    return _shared_bot


def get_forwarder_bot() -> Optional[Bot]:
    global _shared_forwarder_bot
    if not FORWARDER_BOT_TOKEN or not FORWARDER_BOT_TOKEN.strip():
        return None
    if _shared_forwarder_bot is None:
        try:
            _shared_forwarder_bot = Bot(token=FORWARDER_BOT_TOKEN.strip(), request=build_http_request())
        except Exception as e:
            logger.error(f"Failed to create forwarder bot: {e}")
            return None
    return _shared_forwarder_bot


def get_clone_bot(bot_token: str) -> Optional[Bot]:
    if not bot_token:
        return None
    if bot_token in clone_bot_cache:
        return clone_bot_cache[bot_token]
    try:
        b = Bot(token=bot_token, request=build_http_request())
        clone_bot_cache[bot_token] = b
        return b
    except Exception as e:
        logger.error(f"Failed to create clone bot: {e}")
        return None


def get_clone_features(clone: Dict[str, Any]) -> Dict[str, bool]:
    feats = clone.get("features", {}) if clone else {}
    merged = dict(DEFAULT_CLONE_FEATURES)
    if isinstance(feats, dict):
        for k in DEFAULT_CLONE_FEATURES.keys():
            if k in feats:
                merged[k] = bool(feats[k])
    return merged


def save_clone_features(cid: str, features: Dict[str, bool]):
    clones = load_json(CLONES_FILE, {})
    if cid in clones:
        clones[cid]["features"] = features
        save_json(CLONES_FILE, clones)


def get_main_reply_keyboard(is_worker: bool = False):
    keyboard = [
        [KeyboardButton(REPLY_GET_NUMBER, style="primary"), KeyboardButton(REPLY_TRAFFIC, style="danger")],
        [KeyboardButton(REPLY_SEARCH, style="success"), KeyboardButton(REPLY_CLONE, style="primary")],
        [KeyboardButton(REPLY_EXCHANGE, style="success")],
        [KeyboardButton(REPLY_SUPPORT, style="danger"), KeyboardButton(REPLY_HELP, style="success")],
        [KeyboardButton(REPLY_PROFILE, style="primary"), KeyboardButton(REPLY_REFERRAL, style="success")],
    ]
    if is_worker:
        keyboard.append([KeyboardButton(REPLY_EXCHANGE_PANEL, style="primary")])
    return ReplyKeyboardMarkup(
        keyboard, resize_keyboard=True, one_time_keyboard=False,
        input_field_placeholder="ᴄʜᴏᴏꜱᴇ ᴀɴ ᴀᴄᴛɪᴏɴ...",
    )


async def get_main_reply_keyboard_async(user_id=None):
    is_worker = False
    if user_id:
        try:
            is_worker = await asyncio.to_thread(db_is_exchange_worker, user_id)
        except Exception:
            is_worker = False
    return get_main_reply_keyboard(is_worker)


def get_clone_reply_keyboard(features: Optional[Dict[str, bool]] = None):
    feats = features or DEFAULT_CLONE_FEATURES
    keyboard = []
    row1 = [KeyboardButton(REPLY_GET_NUMBER)]
    if feats.get("traffic_visible", True):
        row1.append(KeyboardButton(REPLY_TRAFFIC))
    keyboard.append(row1)
    row2 = []
    if feats.get("search_otp", True):
        row2.append(KeyboardButton(REPLY_SEARCH))
    if feats.get("show_clone_btn", True):
        row2.append(KeyboardButton(REPLY_CLONE))
    if row2:
        keyboard.append(row2)
    row3 = []
    if feats.get("support_visible", True):
        row3.append(KeyboardButton(REPLY_SUPPORT))
    row3.append(KeyboardButton(REPLY_HELP))
    keyboard.append(row3)
    keyboard.append([KeyboardButton(REPLY_PROFILE), KeyboardButton(REPLY_REFERRAL)])
    return ReplyKeyboardMarkup(
        keyboard, resize_keyboard=True, one_time_keyboard=False,
        input_field_placeholder="ᴄʜᴏᴏꜱᴇ ᴀɴ ᴀᴄᴛɪᴏɴ...",
    )

DOWNLOADABLE_FILES = {
    "main.py", "numbers.db", "users.json", "config.json",
    "clones.json", "withdrawals.json", "otp_store.json",
    "exchange_store.json", "forwarder.log", "userbot_debug.jsonl",
    "auto_last_id.json",
}


async def send_file_to_admin(filename: str, from_callback=False, q=None):
    if filename not in DOWNLOADABLE_FILES:
        msg = "❌ File not allowed."
        if from_callback and q:
            await q.answer(msg, show_alert=True)
        else:
            await notify_admin(msg)
        return
    if not os.path.exists(filename):
        msg = f"❌ File <code>{filename}</code> not found."
        if from_callback and q:
            await q.answer(f"{filename} not found", show_alert=True)
        else:
            await notify_admin(msg)
        return
    try:
        size = os.path.getsize(filename)
        bot = get_bot()
        with open(filename, "rb") as f:
            await bot.send_document(
                chat_id=ADMIN_USER_ID,
                document=f,
                filename=filename,
                caption=f"📥 <code>{filename}</code>\n📦 <b>Size:</b> {size} bytes"
            )
    except Exception as e:
        logger.error(f"Send file error: {e}")
        await notify_admin(f"❌ Failed to send <code>{filename}</code>: {esc(str(e)[:200])}")


async def download_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_USER_ID:
        return
    if context.args and context.args[0]:
        await send_file_to_admin(context.args[0])
        return
    kb = []
    for fname in sorted(DOWNLOADABLE_FILES):
        if os.path.exists(fname):
            kb.append([btn_pri(f"📄 {fname}", callback_data=f"dl_file:{fname}")])
    kb.append([btn_bad("❌ Cancel", callback_data="admin_back")])
    await update.message.reply_text(
        "📥 <b>ᴅᴏᴡɴʟᴏᴀᴅ ꜰɪʟᴇꜱ</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "👇 Choose a file to download:",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(kb)
    )


async def dl_file_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer("📤 Sending file...")
    if q.from_user.id != ADMIN_USER_ID:
        return
    filename = q.data.split(":", 1)[1]
    await send_file_to_admin(filename, from_callback=True, q=q)

async def notify_admin(text: str):
    if ADMIN_USER_ID:
        try:
            await get_bot().send_message(chat_id=ADMIN_USER_ID, text=text, parse_mode="HTML")
        except Exception as e:
            logger.error(f"Failed to notify admin: {e}")


async def safe_edit(query, text, parse_mode="HTML", reply_markup=None):
    try:
        if query.message and query.message.text:
            await query.edit_message_text(text=text, parse_mode=parse_mode, reply_markup=reply_markup)
        elif query.message and query.message.caption:
            await query.edit_message_caption(caption=text, parse_mode=parse_mode, reply_markup=reply_markup)
        else:
            await query.message.reply_text(text=text, parse_mode=parse_mode, reply_markup=reply_markup)
    except telegram_error.BadRequest as e:
        if "not modified" in str(e).lower() or "no text" in str(e).lower():
            pass
        else:
            logger.error(f"safe_edit error: {e}")
    except Exception as e:
        logger.error(f"safe_edit unexpected: {e}")


async def safe_answer(query, text=None, show_alert=False):
    try:
        if text is None:
            await query.answer()
        else:
            await query.answer(text, show_alert=show_alert)
    except telegram_error.BadRequest as e:
        msg = str(e).lower()
        if "too old" in msg or "query id is invalid" in msg:
            pass
        else:
            logger.error(f"safe_answer error: {e}")
    except Exception as e:
        logger.error(f"safe_answer unexpected: {e}")


async def noop_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        await update.callback_query.answer()
    except Exception:
        pass


async def global_error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    err = context.error
    if isinstance(err, telegram_error.BadRequest):
        msg = str(err).lower()
        if "too old" in msg or "query id is invalid" in msg:
            logger.warning("Ignored stale callback query.")
            return
    logger.error(f"Update {getattr(update, 'update_id', None)} caused error: {err}", exc_info=err)


async def check_membership(user_id: int) -> Dict[str, str]:
    if user_id == ADMIN_USER_ID:
        return {}
    bot = get_bot()
    missing = {}
    channels = await asyncio.to_thread(get_channels)
    for username, url in channels:
        if not username:
            continue
        try:
            member = await bot.get_chat_member(chat_id=f"@{username}", user_id=user_id)
            if member.status in ['left', 'kicked']:
                missing[username] = url
        except Exception:
            missing[username] = url
    return missing


def build_join_keyboard(missing: Dict[str, str]) -> InlineKeyboardMarkup:
    keyboard = []
    for username, url in missing.items():
        keyboard.append([btn_pri(f"✨ ᴊᴏɪɴ @{username}", url=url)])
    keyboard.append([btn_pri("💬 ᴊᴏɪɴ ᴡʜᴀᴛꜱᴀᴘᴘ ᴄʜᴀɴɴᴇʟ", url=WHATSAPP_CHANNEL_URL)])
    keyboard.append([btn_ok("✅ ɪ ʜᴀᴠᴇ ᴊᴏɪɴᴇᴅ", callback_data="joined")])
    return InlineKeyboardMarkup(keyboard)


async def show_join_prompt(update: Update, context: ContextTypes.DEFAULT_TYPE, missing: Dict[str, str]):
    keyboard = build_join_keyboard(missing)
    caption = (
        f"💎 <b>ᴡᴇʟᴄᴏᴍᴇ ᴛᴏ {esc(BOT_NAME)}!</b>\n\n"
        f"⚡ <i>ᴘʀᴏꜰᴇꜱꜱɪᴏɴᴀʟ ᴏᴛᴘ ꜰᴏʀᴡᴀʀᴅᴇʀ ʙᴏᴛ</i>\n"
        f"📡 <i>ɢᴇᴛ ʀᴇᴀʟ ᴠɪʀᴛᴜᴀʟ ɴᴜᴍʙᴇʀꜱ ꜰᴏʀ ᴡʜᴀᴛꜱᴀᴘᴘ & ᴍᴏʀᴇ</i>\n\n"
        f"👇 <b>ᴊᴏɪɴ ᴏᴜʀ ᴄʜᴀɴɴᴇʟꜱ ᴀɴᴅ ɢʀᴏᴜᴘꜱ ꜰɪʀꜱᴛ:</b>\n"
        f"ᴛʜᴇɴ ᴄʟɪᴄᴋ ✅ <b>ɪ ʜᴀᴠᴇ ᴊᴏɪɴᴇᴅ</b> ᴛᴏ ᴀᴄᴄᴇꜱꜱ ᴛʜᴇ ʙᴏᴛ."
    )
    try:
        if update.callback_query:
            await update.callback_query.message.reply_photo(photo=JOIN_IMAGE_URL, caption=caption,
                                                            parse_mode="HTML", reply_markup=keyboard)
        else:
            await update.message.reply_photo(photo=JOIN_IMAGE_URL, caption=caption,
                                            parse_mode="HTML", reply_markup=keyboard)
    except Exception:
        try:
            if update.callback_query:
                await safe_edit(update.callback_query, caption, reply_markup=keyboard)
            else:
                await update.message.reply_text(text=caption, parse_mode="HTML", reply_markup=keyboard)
        except Exception as e:
            logger.error(f"show_join_prompt error: {e}")


async def show_maintenance_notice(update: Update, context: ContextTypes.DEFAULT_TYPE, custom_text: str = ""):
    text = custom_text or (
        "🛠️ <b>ʙᴏᴛ ᴜɴᴅᴇʀ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ</b>\n\n"
        "ᴡᴇ ᴀʀᴇ ᴄᴜʀʀᴇɴᴛʟʏ ᴜᴘɢʀᴀᴅɪɴɢ ᴛʜᴇ ʙᴏᴛ.\n"
        "ᴘʟᴇᴀꜱᴇ ᴛʀʏ ᴀɢᴀɪɴ ɪɴ ᴀ ʟɪᴛᴛʟᴇ ᴡʜɪʟᴇ. 🙏\n\n"
        f"🤖 <b>{esc(BOT_NAME)}</b> • <a href='{DEVELOPER_URL}'>{esc(DEV_NAME)}</a>"
    )
    if update.callback_query:
        try:
            await update.callback_query.answer("🛠 Maintenance", show_alert=True)
        except Exception:
            pass
        try:
            await safe_edit(update.callback_query, text)
        except Exception:
            pass
    else:
        try:
            await update.message.reply_text(text, parse_mode="HTML")
        except Exception:
            pass


def get_activation_notice_text() -> str:
    return (
        "🛠️ <b>ʙᴏᴛ ɪꜱ ᴜɴᴅᴇʀ ᴄᴏɴꜰɪɢᴜʀᴀᴛɪᴏɴ</b>\n\n"
        "ᴛʜᴇ ᴀᴅᴍɪɴ ɪꜱ ꜱᴇᴛᴛɪɴɢ ᴜᴘ ᴛʜᴇ ʙᴏᴛ.\n"
        "ᴘʟᴇᴀꜱᴇ ᴛʀʏ ᴀɢᴀɪɴ ɪɴ ᴀ ʟɪᴛᴛʟᴇ ᴡʜɪʟᴇ. 🙏\n\n"
        f"🤖 <b>{esc(BOT_NAME)}</b> • <a href='{DEVELOPER_URL}'>{esc(DEV_NAME)}</a>"
    )


async def is_maintenance_block(update, context) -> bool:
    user_id = update.effective_user.id if update.effective_user else None
    if user_id == ADMIN_USER_ID:
        return False
    if not is_bot_activated():
        await show_maintenance_notice(update, context, get_activation_notice_text())
        return True
    if config.get("maintenance_mode", False):
        await show_maintenance_notice(update, context)
        return True
    return False


async def ensure_joined(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user_id = update.effective_user.id
    if user_id == ADMIN_USER_ID:
        return True
    missing = await check_membership(user_id)
    if not missing:
        return True
    await show_join_prompt(update, context, missing)
    return False


async def forward_to_forwarder_bot(number, service, otp, text, ts, region, flag, source) -> bool:
    fb = get_forwarder_bot()
    if fb is None:
        return False
    try:
        msg = format_otp_official_group(number=number, service=service, region=region, flag=flag)
        range_str = get_range_from_number(number)
        forwarder_queue.put_nowait((msg, otp, range_str))
        return True
    except asyncio.QueueFull:
        logger.error("Forwarder queue FULL — dropping")
        return False
    except Exception as e:
        logger.error(f"Forwarder enqueue failed: {e}")
        return False


async def forwarder_otp_sender_worker():
    while True:
        try:
            item = await forwarder_queue.get()
        except Exception:
            await asyncio.sleep(1)
            continue
        try:
            voice_path = None
            if isinstance(item, tuple) and len(item) == 4:
                msg, otp, range_str, voice_path = item
            elif isinstance(item, tuple) and len(item) == 3:
                msg, otp, range_str = item
            elif isinstance(item, tuple):
                msg, otp = item
                range_str = None
            else:
                msg = item
                otp = None
                range_str = None

            if config.get("otp_paused", False):
                continue

            fb = get_forwarder_bot()
            kb = official_group_keyboard(otp, range_str=range_str)
            for gid in OTP_GROUP_IDS:
                success = False
                for attempt in range(3):
                    try:
                        if fb is None:
                            break
                        if voice_path and os.path.exists(voice_path):
                            with open(voice_path, "rb") as vf:
                                await fb.send_voice(chat_id=gid, voice=vf, caption=msg, parse_mode="HTML", reply_markup=kb)
                        else:
                            await fb.send_message(chat_id=gid, text=msg, parse_mode="HTML", reply_markup=kb)
                        success = True
                        break
                    except Exception as e:
                        err = str(e)
                        if "Flood control" in err or "Too Many Requests" in err:
                            m = re.search(r"Retry in (\d+) seconds", err)
                            wait = int(m.group(1)) if m else 3
                            await asyncio.sleep(wait)
                            continue
                        logger.error(f"Forwarder send {gid} failed (attempt {attempt+1}): {e}")
                        await asyncio.sleep(0.5)
                if not success:
                    try:
                        if voice_path and os.path.exists(voice_path):
                            with open(voice_path, "rb") as vf:
                                await get_bot().send_voice(chat_id=gid, voice=vf, caption=msg, parse_mode="HTML", reply_markup=kb)
                        else:
                            await get_bot().send_message(chat_id=gid, text=msg, parse_mode="HTML", reply_markup=kb)
                        logger.info(f"Forwarder failed — fallback main bot sent to {gid}")
                    except Exception as e:
                        logger.error(f"Main bot fallback also failed for {gid}: {e}")
                if success:
                    api_status["forwarder_total_otps"] = api_status.get("forwarder_total_otps", 0) + 1
        except Exception as e:
            logger.error(f"Forwarder worker error: {e}")
        finally:
            try:
                forwarder_queue.task_done()
            except Exception:
                pass


async def forwarder_start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or not update.message:
        return
    if user.id != ADMIN_USER_ID:
        try:
            await update.message.reply_text(
                "🚫 <b>ᴀᴄᴄᴇꜱꜱ ᴅᴇɴɪᴇᴅ</b>\n\n"
                "ʏᴏᴜ ᴀʀᴇ ɴᴏᴛ ᴀʟʟᴏᴡᴇᴅ ᴛᴏ ᴜꜱᴇ ᴛʜɪꜱ ʙᴏᴛ.\n\n"
                f"👉 ᴘʟᴇᴀꜱᴇ ᴜꜱᴇ ᴏᴜʀ ᴘᴜʙʟɪᴄ ʙᴏᴛ:\n"
                f"🤖 @zm_wa_otp_bot",
                parse_mode="HTML",
                reply_markup=InlineKeyboardMarkup([
                    [btn_ok("🤖 ᴏᴘᴇɴ ᴘᴜʙʟɪᴄ ʙᴏᴛ", url=BOT_URL)]
                ])
            )
        except Exception:
            pass
        return
    try:
        await update.message.reply_text(
            f"✅ <b>{esc(FORWARDER_BOT_NAME)}</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"🔀 <b>ᴘᴜʀᴘᴏꜱᴇ:</b> ꜰᴏʀᴡᴀʀᴅ ᴏᴛᴘꜱ ꜰᴏʀ ʀᴇɢɪꜱᴛᴇʀᴇᴅ ᴄᴏᴜɴᴛʀɪᴇꜱ\n"
            f"📥 <b>ᴛᴀʀɢᴇᴛ ɢʀᴏᴜᴘꜱ:</b> <code>{len(OTP_GROUP_IDS)}</code>\n"
            f"📊 <b>ǫᴜᴇᴜᴇ:</b> <code>{forwarder_queue.qsize()}</code>\n"
            f"✅ <b>ꜰᴏʀᴡᴀʀᴅᴇᴅ:</b> <code>{api_status.get('forwarder_total_otps', 0)}</code>\n"
            f"⏭ <b>ᴅᴜᴘʟɪᴄᴀᴛᴇꜱ:</b> <code>{api_status.get('duplicate_otps_skipped', 0)}</code>\n\n"
            f"ᴛʜɪꜱ ʙᴏᴛ ᴀᴜᴛᴏᴍᴀᴛɪᴄᴀʟʟʏ ꜰᴏʀᴡᴀʀᴅꜱ ᴏᴛᴘꜱ.",
            parse_mode="HTML"
        )
    except Exception:
        pass

async def _voice_cleanup_worker():
    while True:
        try:
            await asyncio.sleep(600)
            if os.path.exists("voice_cache"):
                now = time.time()
                files = []
                for fname in os.listdir("voice_cache"):
                    path = os.path.join("voice_cache", fname)
                    try:
                        if os.path.isfile(path):
                            files.append((path, os.path.getmtime(path)))
                    except Exception:
                        pass
                files.sort(key=lambda x: x[1], reverse=True)
                keep = set(p for p, _ in files[:5])
                removed = 0
                for path, mtime in files:
                    if path not in keep and now - mtime > 1800:
                        try:
                            os.remove(path)
                            removed += 1
                        except Exception:
                            pass
                if removed:
                    logger.info(f"VOICE_CLEANUP | removed={removed} kept={len(keep)}")
        except Exception as e:
            logger.error(f"voice cleanup error: {e}")

async def run_forwarder_bot_app():
    if not FORWARDER_BOT_TOKEN or not FORWARDER_BOT_TOKEN.strip():
        logger.warning("FORWARDER_BOT_TOKEN not set — forwarder bot disabled")
        return
    if FORWARDER_BOT_TOKEN.strip() == BOT_TOKEN.strip():
        logger.error("FORWARDER_BOT_TOKEN same as main BOT_TOKEN — disabled")
        return
    try:
        fapp = Application.builder().token(FORWARDER_BOT_TOKEN.strip()).request(build_http_request()).get_updates_request(build_http_request()).build()
    except Exception as e:
        logger.error(f"Failed to build forwarder app: {e}")
        return
    fapp.add_handler(CommandHandler("start", forwarder_start_command))
    fapp.add_error_handler(global_error_handler)
    for attempt in range(1, 6):
        try:
            await fapp.initialize()
            await fapp.start()
            await fapp.updater.start_polling(drop_pending_updates=True)
            logger.info("Forwarder bot polling started")
            return
        except telegram_error.Conflict as ce:
            logger.error(f"Forwarder CONFLICT attempt {attempt}: {ce}")
            await asyncio.sleep(15)
        except Exception as e:
            logger.error(f"Forwarder startup attempt {attempt} failed: {e}")
            await asyncio.sleep(5)
    logger.error("Forwarder bot failed to start")

async def fwdtest_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_USER_ID:
        return
    lines = ["<b>🔀 FORWARDER DEBUG</b>", "━━━━━━━━━━━━━━━━━━━━"]

    fb = get_forwarder_bot()
    lines.append(f"🤖 <b>Forwarder Bot:</b> {'✅ Ready' if fb else '❌ Not configured'}")

    if FORWARDER_BOT_TOKEN:
        lines.append(f"🔑 <b>Token:</b> <code>{FORWARDER_BOT_TOKEN[:25]}...</code>")
    else:
        lines.append(f"🔑 <b>Token:</b> ❌ Empty")

    if fb:
        try:
            me = await fb.get_me()
            lines.append(f"✅ <b>getMe OK:</b> @{esc(me.username or me.id)}")
        except Exception as e:
            lines.append(f"❌ <b>getMe FAIL:</b> <code>{esc(str(e)[:100])}</code>")

        for gid in OTP_GROUP_IDS:
            try:
                chat = await fb.get_chat(chat_id=gid)
                try:
                    member = await fb.get_chat_member(chat_id=gid, user_id=me.id)
                    lines.append(f"✅ <b>Group {gid}:</b> {member.status}")
                except Exception as e:
                    lines.append(f"⚠️ <b>Group {gid}:</b> {esc(str(e)[:60])}")
            except Exception as e:
                lines.append(f"❌ <b>Group {gid}:</b> {esc(str(e)[:60])}")

    lines.append(f"📊 <b>Queue size:</b> {forwarder_queue.qsize()}")
    lines.append(f"✅ <b>Total sent:</b> {api_status.get('forwarder_total_otps', 0)}")
    lines.append(f"⚠️ <b>Config otp_source:</b> {config.get('otp_source', 'userbot')}")

    try:
        test_otp = "123456"
        test_msg = format_otp_official_group(
            number="+1234567890", service="WhatsApp",
            region="XX", flag="🌍", otp_type="sms"
        )
        range_str = None
        test_item = (test_msg, test_otp, range_str, None)
        forwarder_queue.put_nowait(test_item)
        lines.append("🧪 <b>Test msg queued → check OTP group</b>")
    except Exception as e:
        lines.append(f"❌ <b>Test enqueue fail:</b> {esc(str(e)[:80])}")

    await update.message.reply_text("\n".join(lines), parse_mode="HTML")

async def fwdstatus_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_USER_ID:
        return
    fwd_bot = get_forwarder_bot()
    token_set = "✅" if (FORWARDER_BOT_TOKEN and FORWARDER_BOT_TOKEN.strip()) else "❌"
    bot_ready = "✅" if fwd_bot is not None else "❌"
    me_line = ""
    group_status = ""
    if fwd_bot is not None:
        try:
            me = await fwd_bot.get_me()
            me_line = f"\n🤖 <b>Bot:</b> @{esc(me.username or me.id)}"
        except Exception as e:
            me_line = f"\n🤖 <b>Bot:</b> ⚠️ getMe failed: {esc(str(e)[:100])}"
        for gid in OTP_GROUP_IDS:
            try:
                chat = await fwd_bot.get_chat(chat_id=gid)
                try:
                    member = await fwd_bot.get_chat_member(chat_id=gid, user_id=me.id)
                    status = member.status
                    group_status += f"\n✅ <b>{esc(chat.title or gid)}:</b> {status}"
                except Exception as e:
                    group_status += f"\n⚠️ <b>{esc(chat.title or gid)}:</b> member check failed ({esc(str(e)[:50])})"
            except Exception as e:
                group_status += f"\n❌ <b>{gid}:</b> not accessible ({esc(str(e)[:50])})"
    fwd_count = api_status.get("forwarder_total_otps", 0)
    text = (
        f"🔀 <b>ꜰᴏʀᴡᴀʀᴅᴇʀ ʙᴏᴛ ꜱᴛᴀᴛᴜꜱ</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🔑 <b>Token:</b> {token_set}\n"
        f"🤖 <b>Bot Ready:</b> {bot_ready}{me_line}\n"
        f"📥 <b>Target Groups:</b> <code>{len(OTP_GROUP_IDS)}</code>{group_status}\n"
        f"📊 <b>Queue:</b> <code>{forwarder_queue.qsize()}</code>\n"
        f"✅ <b>Forwarded:</b> <code>{fwd_count}</code>\n"
        f"⏭ <b>Duplicates skipped:</b> <code>{api_status.get('duplicate_otps_skipped', 0)}</code>"
    )
    await update.message.reply_text(text, parse_mode="HTML")


async def process_otp_event(number: str, service: str, otp: Optional[str], text: str,
                            ts: int, source: str, region_override: Optional[str] = None,
                            flag_override: Optional[str] = None,
                            voice_path: Optional[str] = None) -> bool:
    if not otp:
        record_skip(f"NO_OTP: {source} | {str(text or '')[:180]}")
        return False

    if _detect_call_notification(text) and not _has_proper_otp(text):
        record_skip(f"CALL_NOTIF_SKIP: {source} | {str(text or '')[:120]}")
        return False

    number_norm, match_type = await asyncio.to_thread(
        resolve_active_number, number, text, region_override
    )

    if not number_norm:
        retry_match = await asyncio.to_thread(db_find_unique_masked_phone, text, region_override)
        if retry_match:
            number_norm = retry_match
            match_type = "retry-masked"

    if not number_norm:
        best_match = await asyncio.to_thread(db_find_best_masked_phone, text, region_override)
        if best_match:
            number_norm = best_match
            match_type = "best-masked"

    if not number_norm and text:
        premium_match = await asyncio.to_thread(db_find_premium_emoji_phone, text, otp)
        if premium_match:
            number_norm = premium_match
            match_type = "premium-emoji"

    if not number_norm and text:
        suffix = None
        m = re.search(rf"(\d{{3,4}})(?!\d)", _normalize_for_mask(text))
        if m:
            suffix = m.group(1)
        if suffix:
            candidates = await asyncio.to_thread(db_get_suffix_candidates, suffix, region_override)
            if len(candidates) >= 2:
                signature = make_otp_signature(None, otp, text, ts)
                if is_duplicate_recent(signature):
                    api_status["duplicate_otps_skipped"] = api_status.get("duplicate_otps_skipped", 0) + 1
                    return False

                assigned = await asyncio.to_thread(db_get_assigned_from_candidates, candidates)

                if assigned:
                    to_delete = assigned
                    deliver_list = assigned
                else:
                    to_delete = candidates
                    deliver_list = []

                detected_service = service if service and service != "Unknown" else detect_service(text)
                detected_service = normalize_service_name(detected_service, "Unknown")

                for assigned_num in deliver_list:
                    try:
                        if region_override and region_override != "XX":
                            rc_local = region_override
                            flag_local = flag_override or get_flag_emoji(rc_local)
                        else:
                            try:
                                rc_local = phonenumbers.region_code_for_number(
                                    phonenumbers.parse(assigned_num, None)
                                ) or "XX"
                            except Exception:
                                rc_local = "XX"
                            flag_local = get_flag_emoji(rc_local)
                        db_sources = await asyncio.to_thread(db_get_number_sources, assigned_num)
                        svc_local = db_sources[0] if db_sources else detected_service
                        num_otp_type = await asyncio.to_thread(db_get_number_otp_type, assigned_num)
                        await deliver_private_otps(assigned_num, svc_local, otp, text, rc_local, flag_local, otp_type=num_otp_type, voice_path=voice_path)
                        logger.info(f"Ambiguous delivered to {assigned_num} (svc={svc_local})")
                    except Exception as e:
                        logger.error(f"Ambiguous deliver failed for {assigned_num}: {e}")

                deleted = await asyncio.to_thread(db_delete_numbers_bulk, to_delete)
                logger.info(
                    f"AMBIGUOUS suffix={suffix} candidates={candidates} "
                    f"assigned={assigned} deleted={deleted}"
                )

                display_num = number if number and number != "Unknown" else "Unknown"
                entry = {
                    "number_norm": None,
                    "number": display_num,
                    "service": detected_service,
                    "otp": otp,
                    "text": text,
                    "ts": ts,
                    "source": source,
                    "rc": region_override or "XX",
                    "flag": flag_override or "🌍",
                    "match_type": "ambiguous-suffix",
                    "voice_path": voice_path,
                }
                asyncio.create_task(_deliver_otp_realtime(entry))
                return True

    if not number_norm:
        if not region_override or region_override == "XX":
            rs_rc, _ = extract_region_suffix_any(text, region_override)
            if rs_rc:
                region_override = rs_rc
        if not region_override or region_override == "XX" or len(region_override) != 2:
            fb_rc = _extract_region_fallback(text)
            if fb_rc:
                region_override = fb_rc
        if not region_override or region_override == "XX" or len(region_override) != 2:
            record_skip(f"UNMATCHED_NO_REGION: {source} | num={number} | text={str(text or '')[:100]}")
            return False
        has_region = await asyncio.to_thread(region_has_numbers, region_override)
        if not has_region:
            record_skip(f"UNMATCHED_REGION_EMPTY: {source} | num={number} | rc={region_override}")
            return False
        detected_service = service if service and service != "Unknown" else detect_service(text)
        detected_service = normalize_service_name(detected_service, "Unknown")
        signature = make_otp_signature(None, otp, text, ts)
        if is_duplicate_recent(signature):
            api_status["duplicate_otps_skipped"] = api_status.get("duplicate_otps_skipped", 0) + 1
            return False
        display_num = number if number and number != "Unknown" else "Unknown"
        entry = {
            "number_norm": None,
            "number": display_num,
            "service": detected_service,
            "otp": otp,
            "text": text,
            "ts": ts,
            "source": source,
            "rc": region_override,
            "flag": flag_override or get_flag_emoji(region_override),
            "match_type": "unmatched",
            "voice_path": voice_path,
        }
        asyncio.create_task(_deliver_otp_realtime(entry))
        logger.info(f"Unmatched → forwarder | rc={region_override} otp={otp}")
        return True

    if region_override and region_override != "XX":
        rc = region_override
        flag = flag_override or get_flag_emoji(rc)
    else:
        try:
            rc = phonenumbers.region_code_for_number(phonenumbers.parse(number_norm, None)) or "XX"
        except Exception:
            rc = "XX"
        flag = get_flag_emoji(rc)

    db_sources = await asyncio.to_thread(db_get_number_sources, number_norm)
    if db_sources:
        detected_service = db_sources[0]
    elif service and service != "Unknown":
        detected_service = normalize_service_name(service, "Unknown")
    else:
        detected_service = normalize_service_name(detect_service(text), "Unknown")

    signature = make_otp_signature(number_norm, otp, text, ts)
    if is_duplicate_recent(signature):
        api_status["duplicate_otps_skipped"] = api_status.get("duplicate_otps_skipped", 0) + 1
        logger.info(f"Duplicate OTP skipped: {otp} sig={signature} from {source}")
        return False

    entry = {
        "number_norm": number_norm,
        "number": number,
        "service": detected_service,
        "otp": otp,
        "text": text,
        "ts": ts,
        "source": source,
        "rc": rc,
        "flag": flag,
        "match_type": match_type,
        "voice_path": voice_path,
    }
    asyncio.create_task(_deliver_otp_realtime(entry))
    return True

def _db_find_by_suffix_only(suffix: str, region: Optional[str] = None) -> List[str]:
    if not suffix:
        return []
    def _op(conn):
        c = conn.cursor()
        sql = "SELECT DISTINCT phone FROM numbers WHERE phone LIKE ?"
        params: List[str] = [f"%{suffix}"]
        if region and len(region) == 2:
            sql += " AND UPPER(country) = ?"
            params.append(region.upper())
        c.execute(sql, params)
        return [r[0] for r in c.fetchall()]
    with db_lock:
        return _db_exec(_op) or []


async def _send_to_clones_realtime(msg: str, otp: str, number_norm: str,
                                    service: str, rc: str, flag: str, voice_path=None):
    try:
        clones = load_json(CLONES_FILE, {})
        if not clones:
            return
        for clone_id, clone in clones.items():
            otp_group = clone.get("otp_group")
            bot_token = clone.get("bot_token")
            if not otp_group or not bot_token:
                continue
            features = get_clone_features(clone)
            if not features.get("services_active", True):
                continue
            chat_username = otp_group.lstrip("@")
            clone_bot = get_clone_bot(bot_token)
            if not clone_bot:
                continue
            channel = clone.get("channel")
            bot_username = clone.get("bot_username", "")
            channel_url = f"https://t.me/{channel.lstrip('@')}" if channel else None
            support = clone.get("support_group")
            support_url = f"https://t.me/{support.lstrip('@')}" if support else None
            clone_bot_url = f"https://t.me/{bot_username}" if bot_username else BOT_URL
            kb = clone_otp_keyboard(
                otp,
                bot_username=bot_username,
                channel_url=channel_url,
                support_url=support_url,
                bot_url=clone_bot_url,
            )
            asyncio.create_task(_send_to_clone_group(clone_bot, chat_username, msg, kb, clone_id, voice_path=voice_path))
    except Exception as e:
        logger.error(f"Clone realtime failed: {e}")


async def _post_delivery_db(number_norm: str, service: str, otp: str, text: str,
                             source: str, ts: int, rc: str):
    try:
        norm_source = normalize_source(source)
        await asyncio.to_thread(db_save_otp_history, number_norm, service, otp, norm_source)
        store = await asyncio.to_thread(load_json, OTP_STORE_FILE)
        store[number_norm] = otp
        await asyncio.to_thread(save_json, OTP_STORE_FILE, store)
        otp_payload = {
            "number": number_norm,
            "service": service,
            "otp": otp,
            "region": rc,
            "country": get_country_name(rc) if rc != "XX" else "",
            "source": norm_source,
            "message": text[:500],
            "timestamp": ts,
        }
        _fire_service_push("api/otps", otp_payload)
        _fire_service_push("api/numbers", {"action": "delete", "phone": number_norm})
        await asyncio.to_thread(db_remove_number, number_norm, False)
    except Exception as e:
        logger.error(f"Post delivery DB failed: {e}")


async def _enqueue_forwarder(display_num, service, otp, rc, flag, otp_type=None, voice_path=None) -> bool:
    fb = get_forwarder_bot()
    if fb is None:
        return False
    try:
        if not otp_type:
            otp_type = "voice" if voice_path else "sms"
        msg = format_otp_official_group(
            number=display_num, service=service, region=rc, flag=flag, otp_type=otp_type
        )
        range_str = get_range_from_number(display_num) if display_num and display_num != "Unknown" else None
        forwarder_queue.put_nowait((msg, otp, range_str, voice_path))
        return True
    except asyncio.QueueFull:
        logger.error("Forwarder queue FULL")
        return False
    except Exception as e:
        logger.error(f"Forwarder enqueue failed: {e}")
        return False


async def _post_delivery_db_unmatched(display_num, service, otp, text, source, ts, rc):
    try:
        norm_source = normalize_source(source)
        await asyncio.to_thread(db_save_otp_history, display_num, service, otp, norm_source)
        otp_payload = {
            "number": display_num,
            "service": service,
            "otp": otp,
            "region": rc,
            "country": get_country_name(rc) if rc != "XX" else "",
            "source": norm_source,
            "message": text[:500],
            "timestamp": ts,
        }
        _fire_service_push("api/otps", otp_payload)
    except Exception as e:
        logger.error(f"Post delivery unmatched failed: {e}")

async def _otp_batch_sender():
    while True:
        try:
            await asyncio.sleep(0.05)
            now = time.time()
            to_send = []
            with _pending_otp_sends_lock:
                for key, entry in list(_pending_otp_sends.items()):
                    if entry["send_at"] <= now:
                        to_send.append(entry)
                        del _pending_otp_sends[key]
            for entry in to_send:
                asyncio.create_task(_deliver_batched_otp(entry))
        except Exception as e:
            logger.error(f"Batch sender error: {e}")


async def _deliver_batched_otp(entry: Dict[str, Any]):
    number_norm = entry["number_norm"]
    service = entry["service"]
    otp = entry["otp"]
    text = entry["text"]
    ts = entry["ts"]
    source = entry["source"]
    rc = entry["rc"]
    flag = entry["flag"]

    if not number_norm:
        logger.info(f"Skipping OTP — number not in DB: {entry.get('number')} ({source})")
        return

    norm_source = normalize_source(source)
    try:
        await asyncio.to_thread(db_save_otp_history, number_norm, service, otp, norm_source)
        store = await asyncio.to_thread(load_json, OTP_STORE_FILE)
        store[number_norm] = otp
        await asyncio.to_thread(save_json, OTP_STORE_FILE, store)
        await deliver_private_otps(number_norm, service, otp, text, rc, flag)
        rich_msg = format_otp_rich(
            number_norm, service, otp, text,
            timestamp=datetime.fromtimestamp(ts),
            source_label=source,
            region_override=rc,
            flag_override=flag,
        )
        await send_otp_to_groups(rich_msg, otp, raw_data={
            "number": number_norm,
            "service": service,
            "region": rc,
            "flag": flag,
        })
        otp_payload = {
            "number": number_norm,
            "service": service,
            "otp": otp,
            "region": rc,
            "country": get_country_name(rc) if rc != "XX" else "",
            "source": norm_source,
            "message": text[:500],
            "timestamp": ts,
        }
        _fire_service_push("api/otps", otp_payload)
        _fire_service_push("api/numbers", {"action": "delete", "phone": number_norm})
        await asyncio.to_thread(db_remove_number, number_norm, False)
        logger.info("Delivered %s OTP for %s (%s) from %s", service, number_norm, entry["match_type"], source)
    except Exception as e:
        logger.error(f"Deliver failed for {number_norm}: {e}")
        record_skip(f"ERROR: {number_norm} | {str(e)[:180]}")

async def _enqueue_forwarder(display_num, service, otp, rc, flag, otp_type=None, voice_path=None) -> bool:
    fb = get_forwarder_bot()
    if fb is None:
        return False
    try:
        if not otp_type:
            otp_type = "voice" if voice_path else "sms"
        msg = format_otp_official_group(
            number=display_num, service=service, region=rc, flag=flag, otp_type=otp_type
        )
        range_str = get_range_from_number(display_num) if display_num and display_num != "Unknown" else None
        forwarder_queue.put_nowait((msg, otp, range_str, voice_path))
        return True
    except asyncio.QueueFull:
        logger.error("Forwarder queue FULL")
        return False
    except Exception as e:
        logger.error(f"Forwarder enqueue failed: {e}")
        return False


async def _post_delivery_db(number_norm: str, service: str, otp: str, text: str,
                             source: str, ts: int, rc: str):
    try:
        norm_source = normalize_source(source)
        await asyncio.to_thread(db_save_otp_history, number_norm, service, otp, norm_source)
        store = await asyncio.to_thread(load_json, OTP_STORE_FILE)
        store[number_norm] = otp
        await asyncio.to_thread(save_json, OTP_STORE_FILE, store)
        otp_payload = {
            "number": number_norm,
            "service": service,
            "otp": otp,
            "region": rc,
            "country": get_country_name(rc) if rc != "XX" else "",
            "source": norm_source,
            "message": text[:500],
            "timestamp": ts,
        }
        _fire_service_push("api/otps", otp_payload)
        _fire_service_push("api/numbers", {"action": "delete", "phone": number_norm})
        await asyncio.to_thread(db_remove_number, number_norm, False)
    except Exception as e:
        logger.error(f"Post delivery DB failed: {e}")


async def _post_delivery_db_unmatched(display_num, service, otp, text, source, ts, rc):
    try:
        norm_source = normalize_source(source)
        await asyncio.to_thread(db_save_otp_history, display_num, service, otp, norm_source)
        otp_payload = {
            "number": display_num,
            "service": service,
            "otp": otp,
            "region": rc,
            "country": get_country_name(rc) if rc != "XX" else "",
            "source": norm_source,
            "message": text[:500],
            "timestamp": ts,
        }
        _fire_service_push("api/otps", otp_payload)
    except Exception as e:
        logger.error(f"Post delivery unmatched failed: {e}")


async def _send_to_clones_realtime(msg: str, otp: str, number_norm: str,
                                    service: str, rc: str, flag: str, voice_path=None):
    try:
        clones = load_json(CLONES_FILE, {})
        if not clones:
            return
        for clone_id, clone in clones.items():
            otp_group = clone.get("otp_group")
            bot_token = clone.get("bot_token")
            if not otp_group or not bot_token:
                continue
            features = get_clone_features(clone)
            if not features.get("services_active", True):
                continue
            chat_username = otp_group.lstrip("@")
            clone_bot = get_clone_bot(bot_token)
            if not clone_bot:
                continue
            channel = clone.get("channel")
            bot_username = clone.get("bot_username", "")
            channel_url = f"https://t.me/{channel.lstrip('@')}" if channel else None
            support = clone.get("support_group")
            support_url = f"https://t.me/{support.lstrip('@')}" if support else None
            clone_bot_url = f"https://t.me/{bot_username}" if bot_username else BOT_URL
            kb = clone_otp_keyboard(
                otp,
                bot_username=bot_username,
                channel_url=channel_url,
                support_url=support_url,
                bot_url=clone_bot_url,
            )
            asyncio.create_task(_send_to_clone_group(clone_bot, chat_username, msg, kb, clone_id, voice_path=voice_path))
    except Exception as e:
        logger.error(f"Clone realtime failed: {e}")


async def _deliver_otp_realtime(entry: Dict[str, Any]):
    number_norm = entry["number_norm"]
    service = entry["service"]
    otp = entry["otp"]
    text = entry["text"]
    ts = entry["ts"]
    source = entry["source"]
    rc = entry["rc"]
    flag = entry["flag"]
    match_type = entry.get("match_type", "")
    voice_path = entry.get("voice_path")

    otp_type = None
    if number_norm:
        try:
            otp_type = await asyncio.to_thread(db_get_number_otp_type, number_norm)
        except Exception:
            otp_type = "sms"

    if otp_type == "voice" and (not voice_path or not os.path.exists(voice_path)):
        cached = _get_cached_voice()
        if cached:
            voice_path = cached
            logger.info(f"VOICE_FALLBACK | num={number_norm} using cached {cached}")

    if match_type == "ambiguous-suffix":
        display_num = entry["number"] if entry["number"] and entry["number"] != "Unknown" else "Unknown"
        try:
            official_msg = format_otp_official_group(display_num, service, rc, flag, otp_type=otp_type)
            range_str = get_range_from_number(display_num) if display_num != "Unknown" else None
            official_kb = official_group_keyboard(otp, range_str=range_str)
            bot = get_bot()
            for gid in OTP_GROUP_IDS:
                if voice_path and os.path.exists(voice_path):
                    asyncio.create_task(_send_voice_to_group(bot, gid, voice_path, official_msg, official_kb))
                else:
                    asyncio.create_task(_send_to_main_group(bot, gid, official_msg, official_kb))
        except Exception as e:
            logger.error(f"Ambiguous group send failed: {e}")
        try:
            rich_msg = format_otp_rich(
                display_num, service, otp, text,
                timestamp=datetime.fromtimestamp(ts),
                source_label=source,
                region_override=rc,
                flag_override=flag,
            )
            asyncio.create_task(_send_to_clones_realtime(rich_msg, otp, display_num, service, rc, flag, voice_path=voice_path))
        except Exception as e:
            logger.error(f"Ambiguous clone failed: {e}")
        asyncio.create_task(_post_delivery_db_unmatched(display_num, service, otp, text, source, ts, rc))
        return

    if not number_norm:
        display_num = entry["number"] if entry["number"] and entry["number"] != "Unknown" else "Unknown"
        fwd_otp_type = "voice" if voice_path else "sms"
        sent = await _enqueue_forwarder(display_num, service, otp, rc, flag, otp_type=fwd_otp_type, voice_path=voice_path)
        if not sent:
            try:
                official_msg = format_otp_official_group(display_num, service, rc, flag, otp_type=otp_type)
                range_str = get_range_from_number(display_num) if display_num != "Unknown" else None
                official_kb = official_group_keyboard(otp, range_str=range_str)
                bot = get_bot()
                for gid in OTP_GROUP_IDS:
                    if voice_path and os.path.exists(voice_path):
                        asyncio.create_task(_send_voice_to_group(bot, gid, voice_path, official_msg, official_kb))
                    else:
                        asyncio.create_task(_send_to_main_group(bot, gid, official_msg, official_kb))
            except Exception as e:
                logger.error(f"Fallback main bot failed: {e}")
        try:
            rich_msg = format_otp_rich(
                display_num, service, otp, text,
                timestamp=datetime.fromtimestamp(ts),
                source_label=source,
                region_override=rc,
                flag_override=flag,
            )
            asyncio.create_task(_send_to_clones_realtime(rich_msg, otp, display_num, service, rc, flag, voice_path=voice_path))
        except Exception as e:
            logger.error(f"Clone unmatched failed: {e}")
        asyncio.create_task(_post_delivery_db_unmatched(display_num, service, otp, text, source, ts, rc))
        return

    try:
        official_msg = format_otp_official_group(number_norm, service, rc, flag, otp_type=otp_type)
        range_str = get_range_from_number(number_norm)
        official_kb = official_group_keyboard(otp, range_str=range_str)
        bot = get_bot()
        for gid in OTP_GROUP_IDS:
            if voice_path and os.path.exists(voice_path):
                asyncio.create_task(_send_voice_to_group(bot, gid, voice_path, official_msg, official_kb))
            else:
                asyncio.create_task(_send_to_main_group(bot, gid, official_msg, official_kb))
        logger.info(f"DLV_GROUP | num={number_norm} svc={service} otp={otp} rc={rc} src={source} voice={bool(voice_path)}")
    except Exception as e:
        logger.error(f"Main group send failed: {e}")

    try:
        rich_msg = format_otp_rich(
            number_norm, service, otp, text,
            timestamp=datetime.fromtimestamp(ts),
            source_label=source,
            region_override=rc,
            flag_override=flag,
        )
        asyncio.create_task(_send_to_clones_realtime(rich_msg, otp, number_norm, service, rc, flag, voice_path=voice_path))
    except Exception as e:
        logger.error(f"Clone matched failed: {e}")

    try:
        await deliver_private_otps(number_norm, service, otp, text, rc, flag, otp_type=otp_type, voice_path=voice_path)
        logger.info(f"DLV_PRIVATE | num={number_norm} otp={otp}")
    except Exception as e:
        logger.error(f"Private deliver failed: {e}")

    asyncio.create_task(_post_delivery_db(number_norm, service, otp, text, source, ts, rc))

async def userbot_otp_processor():
    while True:
        item = None
        try:
            item = await userbot_process_queue.get()
            api_status["userbot_queue_size"] = userbot_process_queue.qsize()

            chat_id = item["chat_id"]
            event_id = item["event_id"]
            source_title = item["source_title"]
            full_text = item["full_text"]
            button_otp = item.get("button_otp")
            button_blob = item.get("button_blob", "")
            ts = item["ts"]
            replied_text = item.get("replied_text", "")
            text = item.get("text", "")
            voice_path = item.get("voice_path")

            otp = button_otp
            if not otp:
                otp = await asyncio.to_thread(extract_otp, full_text)
            if not otp and button_blob:
                otp = await asyncio.to_thread(extract_otp, button_blob)

            if not otp:
                api_status["userbot_total_skipped"] = api_status.get("userbot_total_skipped", 0) + 1
                record_skip(f"NO_OTP_UB: {source_title} | {full_text[:180]}")
                if voice_path and os.path.exists(voice_path):
                    try:
                        os.remove(voice_path)
                    except Exception:
                        pass
                continue

            region_code, flag_emoji = await asyncio.to_thread(parse_country_from_text, full_text)
            raw_number = await asyncio.to_thread(extract_number_from_text, full_text)
            masked_num = None
            if not raw_number:
                masked_num = await asyncio.to_thread(extract_masked_number, full_text)
            if not raw_number and not masked_num and button_blob:
                raw_number = await asyncio.to_thread(extract_number_from_text, button_blob)
                if not raw_number:
                    masked_num = await asyncio.to_thread(extract_masked_number, button_blob)

            service = await asyncio.to_thread(detect_service, full_text)
            uniq = f"userbot-{chat_id}-{event_id}-{otp}"

            matched = await process_otp_event(
                raw_number or masked_num or "Unknown",
                service, otp, full_text, ts, f"UB:{source_title}",
                region_override=region_code if region_code != "XX" else None,
                flag_override=flag_emoji if region_code != "XX" else None,
                voice_path=voice_path,
            )
            if matched:
                api_status["userbot_total_otps"] = api_status.get("userbot_total_otps", 0) + 1
                try:
                    await asyncio.to_thread(db_mark_seen, uniq)
                except Exception:
                    pass
            else:
                api_status["userbot_total_skipped"] = api_status.get("userbot_total_skipped", 0) + 1
                if voice_path and os.path.exists(voice_path):
                    try:
                        os.remove(voice_path)
                    except Exception:
                        pass

        except Exception as e:
            logger.error(f"OTP processor error: {e}")
        finally:
            try:
                userbot_process_queue.task_done()
            except Exception:
                pass

async def _process_auto_otp(o: dict):
    otp_id = o.get("id")
    seen_key = f"auto_otp_{otp_id}"
    if await asyncio.to_thread(db_is_seen, seen_key):
        logger.info(f"AUTO_OTP_DUP | id={otp_id} already delivered")
        return  
    try:
        raw_number = (o.get("number") or "").strip()
        otp_raw = (o.get("otp") or "").strip()
        otp = re.sub(r"\D", "", otp_raw)
        if not otp:
            record_skip(f"AUTO_NO_OTP: id={o.get('id')} num={raw_number}")
            return

        service = normalize_service_name(o.get("service") or "WhatsApp", "WhatsApp")
        country_name = (o.get("country") or "").strip()
        flag = (o.get("flag") or "").strip()
        sms_full = (o.get("sms_full") or "")
        panel = (o.get("panel") or "").strip() or "Auto"
        received_str = o.get("received") or o.get("date") or ""

        try:
            ts = int(datetime.strptime(received_str, "%Y-%m-%d %H:%M:%S").timestamp())
        except Exception:
            ts = int(time.time())

        region = country_name_to_region(country_name)
        if not flag and region:
            flag = get_flag_emoji(region)

        number_norm = normalize_phone(raw_number) if raw_number else None

        logger.info(
            f"AUTO_OTP_IN | id={o.get('id')} num={number_norm} svc={service} "
            f"otp={otp} country={country_name} rc={region}"
        )

        matched = await process_otp_event(
            number_norm or "Unknown",
            service, otp, sms_full, ts,
            f"AUTO:{panel}",
            region_override=region,
            flag_override=flag or None,
        )

        await asyncio.to_thread(db_mark_seen, f"auto_otp_{o.get('id')}")

        if matched:
            api_status["auto_total_otps"] = api_status.get("auto_total_otps", 0) + 1
            logger.info(f"AUTO_OTP_OK | num={number_norm} svc={service} otp={otp}")
        else:
            api_status["auto_total_skipped"] = api_status.get("auto_total_skipped", 0) + 1
            logger.info(f"AUTO_OTP_SKIP | num={number_norm} svc={service} otp={otp}")
    except Exception as e:
        logger.error(f"_process_auto_otp error id={o.get('id')}: {e}")
        raise


async def auto_source_poller():
    logger.info("Auto source poller started")
    last_id = await asyncio.to_thread(_load_auto_last_id)
    prev = config.get("otp_source", "userbot")

    while True:
        try:
            current = config.get("otp_source", "userbot")

            if current == "auto" and prev != "auto":
                logger.info("Auto source active — initializing cursor")
                try:
                    latest = await asyncio.to_thread(_auto_fetch_latest_id)
                    if latest > 0:
                        last_id = latest
                        await asyncio.to_thread(_save_auto_last_id, last_id)
                        logger.info(f"Auto source cursor set at id={last_id}")
                    else:
                        logger.warning("Auto source cursor set at id=0")
                except Exception as e:
                    logger.error(f"auto init error: {e}")
                prev = current

            prev = current

            if current != "auto":
                await asyncio.sleep(3)
                continue

            try:
                r = await asyncio.to_thread(
                    requests.get,
                    f"{AUTO_SOURCE_URL}/api/otps",
                    params={"after": last_id, "limit": 100, "token": AUTO_SOURCE_TOKEN},
                    timeout=15,
                )
                if r.status_code == 403:
                    logger.error("Auto source 403 — token invalid")
                    await asyncio.sleep(30)
                    continue
                if r.status_code == 503:
                    logger.warning("Auto source 503 — off by owner")
                    await asyncio.sleep(15)
                    continue
                if r.status_code != 200:
                    logger.warning(f"Auto source HTTP {r.status_code}")
                    await asyncio.sleep(5)
                    continue

                data = r.json()
                otps = data.get("otps") or []
                new_count = 0
                max_id = last_id

                for o in reversed(otps):
                    try:
                        oid = int(o.get("id", 0))
                        if oid <= last_id:
                            continue
                        await _process_auto_otp(o)
                        max_id = max(max_id, oid)
                        new_count += 1
                    except Exception as e:
                        logger.error(f"auto item error id={o.get('id')}: {e}")
                    break

                if max_id > last_id:
                    last_id = max_id
                    await asyncio.to_thread(_save_auto_last_id, last_id)
                if new_count:
                    logger.info(f"AUTO_POLL_IN | count={new_count} last_id={last_id}")

            except requests.exceptions.Timeout:
                logger.warning("Auto source timeout — retrying")
                await asyncio.sleep(3)
                continue
            except requests.exceptions.ConnectionError:
                logger.warning("Auto source connection error — retrying")
                await asyncio.sleep(5)
                continue
            except Exception as e:
                logger.error(f"auto poll error: {e}")
                await asyncio.sleep(5)
                continue

            await asyncio.sleep(AUTO_POLL_INTERVAL)

        except asyncio.CancelledError:
            logger.info("Auto source poller cancelled")
            return
        except Exception as e:
            logger.error(f"auto poller fatal: {e}")
            await asyncio.sleep(5)


async def userbot_worker(session_str: str):
    api_status["userbot_status"] = "starting"
    api_status["userbot_error"] = ""
    logger.info("=" * 60)
    logger.info("USERBOT WORKER STARTING")
    logger.info("=" * 60)

    if not USERBOT_API_ID or USERBOT_API_ID == 1234567:
        api_status["userbot_status"] = "api_id_missing"
        api_status["userbot_error"] = "USERBOT_API_ID not configured"
        logger.error("❌ USERBOT_API_ID missing")
        return
    if not USERBOT_API_HASH:
        api_status["userbot_status"] = "api_hash_missing"
        api_status["userbot_error"] = "USERBOT_API_HASH not configured"
        logger.error("❌ USERBOT_API_HASH missing")
        return
    if not session_str or not session_str.strip():
        api_status["userbot_status"] = "session_missing"
        api_status["userbot_error"] = "No session configured"
        logger.error("❌ Session string empty")
        return

    logger.info(f"✅ Config valid | API_ID={USERBOT_API_ID} | session_len={len(session_str.strip())}")

    def build_watch_set() -> Set[int]:
        result: Set[int] = set()
        for g in WATCH_GROUPS:
            try:
                gid = int(g)
                if gid in OTP_GROUP_IDS or gid == NUMBERS_GROUP_ID:
                    continue
                result.add(gid)
            except Exception:
                pass
        try:
            for gid, _title in get_source_groups():
                try:
                    gid_int = int(gid)
                    if gid_int in OTP_GROUP_IDS or gid_int == NUMBERS_GROUP_ID:
                        continue
                    result.add(gid_int)
                except Exception:
                    pass
        except Exception:
            pass
        return result

    logger.info(f"📋 Watch groups configured: {len(build_watch_set())}")

    proxy_host = os.getenv("TELEGRAM_PROXY_HOST", "").strip()
    proxy_port_str = os.getenv("TELEGRAM_PROXY_PORT", "").strip()
    proxy_type = os.getenv("TELEGRAM_PROXY_TYPE", "socks5").strip()
    proxy_user = os.getenv("TELEGRAM_PROXY_USER", "").strip()
    proxy_pass = os.getenv("TELEGRAM_PROXY_PASS", "").strip()

    proxy_config = None
    if proxy_host and proxy_port_str:
        try:
            proxy_port = int(proxy_port_str)
            if proxy_user and proxy_pass:
                proxy_config = (proxy_type, proxy_host, proxy_port, True, proxy_user, proxy_pass)
            else:
                proxy_config = (proxy_type, proxy_host, proxy_port)
            logger.info(f"🔒 Using proxy: {proxy_type}://{proxy_host}:{proxy_port}")
        except ValueError:
            logger.warning(f"⚠️ Invalid proxy port '{proxy_port_str}' — using direct")
            proxy_config = None
    else:
        logger.info("🔓 Direct connection (no proxy)")

    try:
        client = TelegramClient(
            StringSession(session_str.strip()),
            USERBOT_API_ID, USERBOT_API_HASH,
            connection_retries=5,
            retry_delay=2,
            auto_reconnect=True,
            request_retries=5,
            timeout=20,
            flood_sleep_threshold=60,
            proxy=proxy_config,
        )
        userbot_client_holder["client"] = client
        logger.info("✅ TelegramClient created")
    except Exception as e:
        api_status["userbot_status"] = "client_create_error"
        api_status["userbot_error"] = str(e)[:300]
        logger.error(f"❌ TelegramClient creation failed: {e}")
        return

    @client.on(events.NewMessage())
    async def handler(event):
        try:
            chat_id = event.chat_id
            if chat_id in OTP_GROUP_IDS or chat_id == NUMBERS_GROUP_ID:
                return
            if config.get("otp_source", "userbot") != "userbot":
                return

            text = event.message.message or ""
            api_status["userbot_total_all"] = api_status.get("userbot_total_all", 0) + 1

            watch_now = build_watch_set()
            if chat_id not in watch_now:
                return

            api_status["userbot_total_seen"] = api_status.get("userbot_total_seen", 0) + 1
            logger.info(f"📨 MSG_SEEN | chat={chat_id} | text={text[:80]}")

            if _detect_call_notification(text):
                source_title = "Unknown"
                try:
                    chat = await event.get_chat()
                    source_title = getattr(chat, "title", None) or "Unknown"
                except Exception:
                    pass
                await _handle_call_notification(event, text, source_title)
                return

            voice_path = None
            try:
                if event.message.voice or event.message.audio or event.message.video_note:
                    os.makedirs("voice_cache", exist_ok=True)
                    voice_path = await asyncio.wait_for(
                        event.download_media(file=f"voice_cache/voice_{event.id}.ogg"),
                        timeout=30
                    )
                    logger.info(f"VOICE_DOWNLOADED | path={voice_path}")
            except asyncio.TimeoutError:
                logger.warning(f"VOICE_TIMEOUT | event_id={event.id}")
                voice_path = None
            except Exception as e:
                logger.error(f"Voice download failed: {e}")
                voice_path = None

            source_title = "Unknown"
            source_username = ""
            try:
                chat = await event.get_chat()
                source_title = getattr(chat, "title", None) or getattr(chat, "first_name", None) or "Unknown"
                source_username = getattr(chat, "username", "") or ""
            except Exception:
                pass

            record_chat(chat_id, source_title, source_username)

            replied_text = ""
            if event.message.reply_to_msg_id:
                try:
                    replied = await event.get_reply_message()
                    if replied:
                        replied_text = replied.message or ""
                        replied_btn = extract_otp_from_buttons(replied)
                        if replied_btn and not replied_text:
                            replied_text = replied_btn
                except Exception:
                    pass

            combined_text = (replied_text + "\n" + text) if replied_text else text
            button_texts = extract_all_button_texts(event.message)
            button_otp = None
            for bt in button_texts:
                o = extract_otp(bt)
                if o:
                    button_otp = o
                    break
            button_blob = "\n".join(button_texts)

            full_text = combined_text
            if button_blob:
                full_text = full_text + "\n" + button_blob

            try:
                append_userbot_debug({
                    "chat_id": chat_id, "chat_title": source_title,
                    "message_id": event.id, "sender_id": event.sender_id,
                    "ts": int(time.time()), "text": text[:500],
                    "replied_text": replied_text[:500],
                    "button_texts": button_texts[:10], "button_otp": button_otp,
                    "voice": bool(voice_path),
                })
            except Exception:
                pass

            queue_item = {
                "chat_id": chat_id,
                "event_id": event.id,
                "source_title": source_title,
                "full_text": full_text,
                "button_otp": button_otp,
                "button_blob": button_blob,
                "ts": int(time.time()),
                "replied_text": replied_text,
                "text": text,
                "voice_path": voice_path,
            }
            try:
                userbot_process_queue.put_nowait(queue_item)
                api_status["userbot_queue_size"] = userbot_process_queue.qsize()
                logger.info(f"📥 QUEUED | src={source_title} | qsize={userbot_process_queue.qsize()}")
            except asyncio.QueueFull:
                logger.error("OTP process queue FULL — dropping message!")
                record_skip(f"QUEUE_FULL: {source_title}")
                if voice_path and os.path.exists(voice_path):
                    try:
                        os.remove(voice_path)
                    except Exception:
                        pass

        except Exception as e:
            logger.error(f"Userbot handler error: {e}")

    connect_attempt = 0
    while True:
        connect_attempt += 1
        try:
            logger.info(f"🔌 Connect attempt #{connect_attempt}...")
            api_status["userbot_status"] = "connecting"

            try:
                await asyncio.wait_for(client.connect(), timeout=30)
                logger.info(f"✅ Connected (attempt #{connect_attempt})")
            except asyncio.TimeoutError:
                api_status["userbot_status"] = "connect_timeout"
                api_status["userbot_error"] = "Connection timeout after 30s"
                logger.error(f"❌ Connect TIMEOUT attempt #{connect_attempt} — retry in 10s")
                await asyncio.sleep(10)
                continue
            except Exception as e:
                api_status["userbot_status"] = "connect_error"
                api_status["userbot_error"] = str(e)[:300]
                logger.error(f"❌ Connect error attempt #{connect_attempt}: {e}")
                await asyncio.sleep(10)
                continue

            try:
                authorized = await asyncio.wait_for(client.is_user_authorized(), timeout=15)
                logger.info(f"🔐 Authorization: {authorized}")
            except Exception as e:
                logger.error(f"⚠️ Auth check failed: {e}")
                authorized = False

            if not authorized:
                api_status["userbot_status"] = "session_invalid"
                api_status["userbot_error"] = "Session expired — re-authenticate"
                logger.error("🚨 USERBOT SESSION INVALID — re-auth needed")
                try:
                    await notify_admin(
                        "🚨 <b>Userbot Session Invalid!</b>\n\n"
                        "Admin panel se naya session set karein:\n"
                        "🔐 <b>Admin → Session</b>"
                    )
                except Exception:
                    pass
                await asyncio.sleep(30)
                continue

            try:
                me = await client.get_me()
                api_status["userbot_status"] = "running"
                api_status["userbot_username"] = me.username or str(me.id)
                api_status["userbot_error"] = ""
                logger.info(f"✅ Userbot active as @{me.username or me.id}")
                connect_attempt = 0
            except Exception as e:
                api_status["userbot_status"] = "getme_error"
                api_status["userbot_error"] = str(e)[:300]
                logger.error(f"❌ get_me failed: {e}")
                await asyncio.sleep(10)
                continue

            try:
                logger.info("👂 Listening for messages...")
                await client.run_until_disconnected()
                logger.warning("⚠️ Userbot disconnected — reconnect in 3s")
                await asyncio.sleep(3)
            except asyncio.CancelledError:
                logger.info("Userbot task cancelled")
                raise
            except Exception as e:
                logger.error(f"❌ Run error: {e}")
                await asyncio.sleep(5)

            try:
                await client.disconnect()
            except Exception:
                pass

        except asyncio.CancelledError:
            logger.info("Userbot outer cancelled")
            raise
        except Exception as e:
            logger.error(f"❌ Outer loop error: {e}")
            await asyncio.sleep(10)

def normalize_source(source: str) -> str:
    if not source:
        return "ZM-OTP-Service"
    s = source.strip()
    low = s.lower()
    if low.startswith("manual"):
        return "manual"
    return "ZM-OTP-Service"


async def deliver_private_otps(number, service, otp, text, region_override=None, flag_override=None, otp_type=None, voice_path=None):
    try:
        users = await asyncio.to_thread(db_get_all_users_by_number, number)
        if not users:
            logger.info(f"PVT_NONE | num={number} otp={otp}")
            return
        if service == "Unknown":
            reward_pkr = await asyncio.to_thread(get_unknown_otp_rate_pkr)
        else:
            reward_pkr = await asyncio.to_thread(db_get_number_reward, number, service)

        if otp_type is None:
            otp_type = await asyncio.to_thread(db_get_number_otp_type, number)
        is_voice = (otp_type == "voice")

        users_with_pending = set()
        for user_id, bot_token in users:
            had_pending = await _delete_call_notification(number, user_id)
            if had_pending:
                users_with_pending.add(user_id)

        async def process_one_user(user_id, bot_token):
            try:
                if is_voice and user_id not in users_with_pending:
                    await _send_fake_call_notification(number, user_id, bot_token, service)
                    await asyncio.sleep(3)

                reward_display = None
                if not bot_token:
                    try:
                        currency = await asyncio.to_thread(get_user_currency, user_id)
                        reward_display = format_amount(reward_pkr, currency)
                    except Exception:
                        reward_display = None

                ok = await send_private_otp(
                    user_id, number, service, otp, text, bot_token,
                    region_override, flag_override, reward_display, reward_pkr,
                    otp_type=otp_type, voice_path=voice_path
                )
                if ok:
                    if not bot_token:
                        try:
                            await asyncio.to_thread(add_user_balance_pkr, user_id, reward_pkr)
                        except Exception as e:
                            logger.error(f"Reward add failed user={user_id}: {e}")
                    try:
                        await asyncio.to_thread(db_log_otp_delivery, user_id, number, service, otp)
                    except Exception:
                        pass
                else:
                    logger.warning(f"PVT_MISS | user={user_id} num={number} otp={otp}")
            except Exception as e:
                logger.error(f"process_one_user error user={user_id}: {e}")

        tasks = [process_one_user(uid, tok) for uid, tok in users]
        await asyncio.gather(*tasks, return_exceptions=True)
    except Exception as e:
        logger.error(f"deliver_private_otps failed: {e}")
async def send_private_otp(user_id, number, service, otp, sms_text, bot_token=None,
                           region_override=None, flag_override=None, reward_display=None, reward_pkr=0.0,
                           otp_type=None, voice_path=None):
    try:
        clones = load_json(CLONES_FILE, {})
        clone_data = None
        if bot_token:
            for _cid, c in clones.items():
                if c.get("bot_token", "").strip() == bot_token.strip():
                    clone_data = c
                    break
        text = format_otp_personal_official(
            number, service, otp,
            timestamp=datetime.now(),
            region_override=region_override,
            flag_override=flag_override,
        )
        if clone_data:
            ch = clone_data.get("channel")
            sup = clone_data.get("support_group")
            clone_channel_url = f"https://t.me/{ch.lstrip('@')}" if ch else None
            clone_support_url = f"https://t.me/{sup.lstrip('@')}" if sup else None
            clone_username = clone_data.get("bot_username", "")
            clone_bot_url = f"https://t.me/{clone_username}" if clone_username else BOT_URL
            kb = clone_otp_keyboard(
                otp,
                bot_username=clone_username,
                channel_url=clone_channel_url,
                support_url=clone_support_url,
                bot_url=clone_bot_url,
                reward_display=reward_display,
            )
        else:
            kb = otp_personal_official_keyboard(otp, reward_display, reward_pkr)

        target_bot = None
        if bot_token:
            target_bot = get_clone_bot(bot_token)
            if target_bot is None:
                try:
                    target_bot = Bot(token=bot_token, request=build_http_request())
                except Exception:
                    target_bot = None
        if target_bot is None:
            target_bot = get_bot()

        last_err = None
        for attempt in range(3):
            try:
                if voice_path and os.path.exists(voice_path):
                    with open(voice_path, "rb") as vf:
                        await target_bot.send_voice(chat_id=user_id, voice=vf, caption=text, parse_mode="HTML", reply_markup=kb)
                else:
                    await target_bot.send_message(chat_id=user_id, text=text, parse_mode="HTML", reply_markup=kb)
                logger.info(f"PVT_OK | user={user_id} num={number} otp={otp} voice={bool(voice_path)}")
                return True
            except telegram_error.Forbidden as fe:
                logger.warning(f"PVT_BLOCKED | user={user_id} botblocked | {str(fe)[:100]}")
                set_user_blocked(user_id, True)
                return False
            except telegram_error.BadRequest as be:
                msg = str(be).lower()
                if "chat not found" in msg or "user not found" in msg:
                    logger.warning(f"PVT_NOCHAT | user={user_id}")
                    return False
                if "too many requests" in msg or "flood" in msg:
                    wait = 3
                    m = re.search(r"retry in (\d+)", msg)
                    if m:
                        wait = int(m.group(1)) + 1
                    await asyncio.sleep(wait)
                    last_err = be
                    continue
                last_err = be
                await asyncio.sleep(1)
                continue
            except Exception as e:
                last_err = e
                logger.warning(f"PVT_ERR | user={user_id} attempt={attempt+1} | {str(e)[:120]}")
                await asyncio.sleep(1.5)
        logger.error(f"PVT_FAIL | user={user_id} num={number} otp={otp} | {str(last_err)[:150]}")
        return False
    except Exception as e:
        logger.error(f"send_private_otp crash user={user_id}: {e}")
        return False


new_numbers_buffer: Dict[str, Set[str]] = {}
buffer_lock = asyncio.Lock()


async def add_number_to_buffer(region_code: str, phone: str):
    async with buffer_lock:
        new_numbers_buffer.setdefault(region_code, set()).add(phone)


async def send_otp_to_groups(msg: str, otp: Optional[str] = None, raw_data: Optional[dict] = None):
    try:
        otp_queue.put_nowait((msg, otp, raw_data))
    except asyncio.QueueFull:
        logger.error("OTP send queue FULL — message dropped!")


async def otp_sender_worker():
    while True:
        try:
            item = await otp_queue.get()
        except Exception as e:
            logger.error(f"OTP worker queue error: {e}")
            await asyncio.sleep(1)
            continue
        try:
            raw_data = None
            if isinstance(item, tuple) and len(item) == 3:
                msg, otp, raw_data = item
            elif isinstance(item, tuple):
                msg, otp = item
            else:
                msg = item
                otp = None

            if config.get("otp_paused", False):
                continue

            if raw_data:
                official_msg = format_otp_official_group(
                    raw_data.get("number"),
                    raw_data.get("service"),
                    raw_data.get("region"),
                    raw_data.get("flag"),
                )
                range_str = get_range_from_number(raw_data.get("number"))
                official_kb = official_group_keyboard(otp, range_str=range_str)
            else:
                official_msg = msg
                official_kb = otp_full_keyboard(otp)

            for gid in OTP_GROUP_IDS:
                asyncio.create_task(_send_to_main_group(get_bot(), gid, official_msg, official_kb))
            try:
                clone_otp_queue.put_nowait((msg, otp, raw_data))
            except Exception:
                pass
        except Exception as e:
            logger.error(f"OTP worker error: {e}")
        finally:
            try:
                otp_queue.task_done()
            except Exception:
                pass

async def _send_voice_to_group(bot, gid, voice_path, msg, kb):
    for attempt in range(8):
        try:
            with open(voice_path, "rb") as vf:
                await bot.send_voice(chat_id=gid, voice=vf, caption=msg, parse_mode="HTML", reply_markup=kb)
            return
        except Exception as e:
            err = str(e)
            if "Flood control" in err or "Too Many Requests" in err:
                m = re.search(r"Retry in (\d+) seconds", err)
                wait = int(m.group(1)) if m else 2
                wait = min(wait, 15)
                await asyncio.sleep(wait)
                continue
            logger.error(f"Voice group {gid} failed (attempt {attempt+1}): {e}")
            await asyncio.sleep(0.3)
            if attempt == 7:
                try:
                    await bot.send_message(chat_id=gid, text=msg, parse_mode="HTML", reply_markup=kb)
                    return
                except Exception:
                    pass

async def _send_to_main_group(bot, gid, msg, kb):
    for attempt in range(8):
        try:
            await bot.send_message(chat_id=gid, text=msg, parse_mode="HTML", reply_markup=kb)
            return
        except Exception as e:
            err = str(e)
            if "Flood control" in err or "Too Many Requests" in err:
                m = re.search(r"Retry in (\d+) seconds", err)
                wait = int(m.group(1)) if m else 2
                wait = min(wait, 15)
                logger.warning(f"Flood control gid={gid} — retry in {wait}s")
                await asyncio.sleep(wait)
                continue
            if "message is not modified" in err.lower():
                return
            logger.error(f"Main group {gid} send failed (attempt {attempt+1}): {e}")
            await asyncio.sleep(0.2)


async def clone_otp_sender_worker():
    while True:
        try:
            item = await clone_otp_queue.get()
        except Exception:
            await asyncio.sleep(1)
            continue
        try:
            raw_data = None
            if isinstance(item, tuple) and len(item) == 3:
                msg, otp, raw_data = item
            elif isinstance(item, tuple):
                msg, otp = item
            else:
                msg = item
                otp = None
            if config.get("otp_paused", False):
                continue

            number_key = None
            if raw_data:
                number_key = raw_data.get("number")
            if number_key and otp:
                if is_clone_otp_duplicate(str(number_key), str(otp)):
                    logger.info(f"Clone OTP dedup skipped: {number_key} / {otp}")
                    continue

            await send_otp_to_clone_groups(msg, otp, raw_data)
        except Exception as e:
            logger.error(f"Clone OTP worker error: {e}")
        finally:
            try:
                clone_otp_queue.task_done()
            except Exception:
                pass


async def send_otp_to_clone_groups(msg: str, otp: Optional[str] = None, raw_data: Optional[dict] = None):
    try:
        clones = await asyncio.to_thread(load_json, CLONES_FILE, {})
    except Exception:
        return
    if not clones:
        return
    tasks = []
    for clone_id, clone in clones.items():
        otp_group = clone.get("otp_group")
        bot_token = clone.get("bot_token")
        if not otp_group or not bot_token:
            continue
        features = get_clone_features(clone)
        if not features.get("services_active", True):
            continue
        chat_username = otp_group.lstrip("@")
        clone_bot = get_clone_bot(bot_token)
        if not clone_bot:
            continue
        channel = clone.get("channel")
        bot_username = clone.get("bot_username", "")
        channel_url = f"https://t.me/{channel.lstrip('@')}" if channel else None
        support = clone.get("support_group")
        support_url = f"https://t.me/{support.lstrip('@')}" if support else None
        clone_bot_url = f"https://t.me/{bot_username}" if bot_username else BOT_URL
        kb = clone_otp_keyboard(
            otp,
            bot_username=bot_username,
            channel_url=channel_url,
            support_url=support_url,
            bot_url=clone_bot_url,
        )
        tasks.append(_send_to_clone_group(clone_bot, chat_username, msg, kb, clone_id))
    if tasks:
        await asyncio.gather(*tasks, return_exceptions=True)


async def _send_to_clone_group(bot, chat_username, msg, kb, clone_id, voice_path=None):
    for attempt in range(8):
        try:
            if voice_path and os.path.exists(voice_path):
                with open(voice_path, "rb") as vf:
                    await bot.send_voice(chat_id=f"@{chat_username}", voice=vf, caption=msg, parse_mode="HTML", reply_markup=kb)
            else:
                await bot.send_message(chat_id=f"@{chat_username}", text=msg, parse_mode="HTML", reply_markup=kb)
            return
        except Exception as e:
            err = str(e)
            if "Flood control exceeded" in err or "Too Many Requests" in err:
                match = re.search(r"Retry in (\d+) seconds", err)
                retry_after = int(match.group(1)) if match else 2
                await asyncio.sleep(retry_after)
                continue
            if "message is not modified" in err.lower():
                return
            logger.error(f"Clone {clone_id} send failed (attempt {attempt+1}): {e}")
            await asyncio.sleep(0.2)
            if attempt == 7:
                try:
                    await bot.send_message(chat_id=f"@{chat_username}", text=msg, parse_mode="HTML", reply_markup=kb)
                    return
                except Exception:
                    pass


async def numbers_file_sender_worker():
    while True:
        try:
            await asyncio.sleep(FETCH_INTERVAL)
            async with buffer_lock:
                snapshot = {k: v.copy() for k, v in new_numbers_buffer.items()}
                new_numbers_buffer.clear()
            all_numbers = await asyncio.to_thread(db_get_all_phones)
            if not all_numbers:
                continue
            by_country: Dict[str, Set[str]] = {}
            for num in all_numbers:
                try:
                    rc = phonenumbers.region_code_for_number(phonenumbers.parse(num, None)) or "XX"
                except Exception:
                    rc = "XX"
                by_country.setdefault(rc, set()).add(num)
            bot = get_bot()
            for rc, phones in by_country.items():
                if not phones:
                    continue
                new_from_buffer = snapshot.get(rc, set())
                phones_list = sorted(phones)
                flag = get_flag_emoji(rc) if rc != "XX" else "🌍"
                cname = get_country_name(rc) if rc != "XX" else "Unknown"
                fname = f"numbers_{rc}_{int(time.time())}.txt"
                try:
                    with open(fname, "w", encoding="utf-8") as f:
                        f.write("\n".join(phones_list))
                    caption = (
                        f"{flag} <b>{esc(cname)}</b>\n"
                        f"📊 ᴛᴏᴛᴀʟ: <code>{len(phones_list)}</code>\n"
                        f"🆕 ɴᴇᴡ: <code>{len(new_from_buffer)}</code>\n"
                        f"🕒 <code>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</code>"
                    )
                    with open(fname, "rb") as f:
                        await bot.send_document(chat_id=NUMBERS_GROUP_ID, document=f, caption=caption, parse_mode="HTML")
                except Exception as e:
                    logger.error(f"Send numbers file error: {e}")
                finally:
                    if os.path.exists(fname):
                        os.remove(fname)
        except Exception as e:
            logger.error(f"Numbers file worker error: {e}")


async def activation_prompt_loop():
    try:
        msg = (
            "🔐 <b>ʙᴏᴛ ᴀᴄᴛɪᴠᴀᴛɪᴏɴ ʀᴇǫᴜɪʀᴇᴅ</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "🤖 ᴛʜᴇ ʙᴏᴛ ɪꜱ ʀᴇᴀᴅʏ ʙᴜᴛ ʏᴏᴜ ɴᴇᴇᴅ ᴛᴏ ᴘʀᴏᴠɪᴅᴇ ᴛʜᴇ\n"
            "<b>ᴛᴇʟᴇᴛʜᴏɴ ꜱᴛʀɪɴɢ ꜱᴇꜱꜱɪᴏɴ</b> ᴛᴏ ᴀᴄᴛɪᴠᴀᴛᴇ ᴛʜᴇ ʙᴏᴛ.\n\n"
            "👇 ꜱᴇɴᴅ ʏᴏᴜʀ ꜱᴇꜱꜱɪᴏɴ ꜱᴛʀɪɴɢ ɴᴏᴡ.\n\n"
            "ɪᴛ ᴜꜱᴜᴀʟʟʏ ꜱᴛᴀʀᴛꜱ ᴡɪᴛʜ <code>1BVts...</code>"
        )
        await get_bot().send_message(chat_id=ADMIN_USER_ID, text=msg, parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[btn_ok("🔐 ꜱᴇᴛ ꜱᴇꜱꜱɪᴏɴ ɴᴏᴡ", callback_data="admin_session_set")]]))
        activation_waiting.add(ADMIN_USER_ID)
    except Exception as e:
        logger.error(f"Activation prompt failed: {e}")


async def process_session_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user_id = update.effective_user.id
    if user_id != ADMIN_USER_ID:
        return False
    if user_id not in activation_waiting:
        return False
    text = (update.message.text or "").strip()
    if text.lower() == "/cancel":
        activation_waiting.discard(user_id)
        await update.message.reply_text("Activation cancelled.")
        return True
    if len(text) < 50 or not re.match(r"^[A-Za-z0-9_\-=+/]+$", text):
        await update.message.reply_text(
            "❌ <b>Invalid session format.</b>",
            parse_mode="HTML")
        return True
    activation_waiting.discard(user_id)
    set_session(text)
    api_status["userbot_status"] = "starting"
    api_status["userbot_error"] = ""
    await update.message.reply_text(
        "✅ <b>ꜱᴇꜱꜱɪᴏɴ ꜱᴀᴠᴇᴅ!</b>\n\nꜱᴛᴀʀᴛɪɴɢ ᴜꜱᴇʀʙᴏᴛ...",
        parse_mode="HTML")
    await restart_userbot(text)
    await asyncio.sleep(8)
    if api_status.get("userbot_status") == "running":
        await notify_admin(
            f"🎉 <b>ʙᴏᴛ ɪꜱ ɴᴏᴡ ʟɪᴠᴇ!</b>\n\n"
            f"👤 ᴜꜱᴇʀʙᴏᴛ: @{esc(api_status.get('userbot_username', 'N/A'))}")
    else:
        await notify_admin(
            f"⚠️ <b>ᴜꜱᴇʀʙᴏᴛ ꜱᴛᴀʀᴛ ꜰᴀɪʟᴇᴅ</b>\n\n"
            f"ꜱᴛᴀᴛᴜꜱ: <code>{esc(api_status.get('userbot_status', 'unknown'))}</code>\n"
            f"ᴇʀʀᴏʀ: <code>{esc(api_status.get('userbot_error', 'N/A'))}</code>")
    return True


async def restart_userbot(session: str):
    try:
        old_task = userbot_client_holder.get("task")
        old_client = userbot_client_holder.get("client")
        if old_client:
            try:
                await old_client.disconnect()
            except Exception:
                pass
        if old_task and not old_task.done():
            old_task.cancel()
            try:
                await old_task
            except Exception:
                pass
        await asyncio.sleep(2)
        api_status["userbot_status"] = "restarting"
        task = asyncio.create_task(userbot_worker(session))
        userbot_client_holder["task"] = task
    except Exception as e:
        logger.error(f"Restart userbot failed: {e}")


async def extra_group_forwarder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return
    chat_id = update.effective_chat.id
    is_src = await asyncio.to_thread(is_source_group, chat_id)
    if not is_src:
        return
    text = update.message.text or update.message.caption or ""
    if not text:
        return
    otp = await asyncio.to_thread(extract_otp, text)
    if not otp:
        return
    raw_number = await asyncio.to_thread(extract_number_from_text, text)
    masked_num = await asyncio.to_thread(extract_masked_number, text)
    region_code, flag_emoji = await asyncio.to_thread(parse_country_from_text, text)
    service = await asyncio.to_thread(detect_service, text)
    ts = int(time.time())
    uniq = f"extragrp-{chat_id}-{ts}-{otp}"
    with extra_group_seen_lock:
        if uniq in extra_group_seen:
            return
        extra_group_seen.add(uniq)
    if await asyncio.to_thread(db_is_seen, uniq):
        return
    await asyncio.to_thread(db_mark_seen, uniq)
    matched = await process_otp_event(
        raw_number or masked_num or "Unknown",
        service, otp, text, ts, "ExtraGroup",
        region_override=region_code if region_code != "XX" else None,
        flag_override=flag_emoji if region_code != "XX" else None,
    )
    if matched:
        api_status["extra_group_total_otps"] += 1


def find_user_clone(user_id: int) -> Tuple[Optional[str], Optional[Dict[str, Any]]]:
    clones = load_json(CLONES_FILE, {})
    for cid, c in clones.items():
        if c.get("owner_id") == user_id:
            return cid, c
    return None, None


async def restart_clone_bot(cid: str):
    try:
        old_task = clone_tasks.pop(cid, None)
        if old_task and not old_task.done():
            old_task.cancel()
            try:
                await asyncio.wait_for(old_task, timeout=10)
            except (asyncio.CancelledError, asyncio.TimeoutError, Exception):
                pass
        await asyncio.sleep(1)
        clones = load_json(CLONES_FILE, {})
        clone = clones.get(cid)
        if not clone:
            return
        clone_tasks[cid] = asyncio.create_task(run_cloned_bot(cid, clone))
        logger.info(f"Clone {cid} restarted")
    except Exception as e:
        logger.error(f"restart_clone_bot failed: {e}")


async def scheduled_restart(cid: str, delay: int = 3):
    await asyncio.sleep(delay)
    await restart_clone_bot(cid)


async def delete_clone_bot(cid: str):
    try:
        old_task = clone_tasks.pop(cid, None)
        if old_task and not old_task.done():
            old_task.cancel()
            try:
                await asyncio.wait_for(old_task, timeout=10)
            except Exception:
                pass
        clones = load_json(CLONES_FILE, {})
        clones.pop(cid, None)
        save_json(CLONES_FILE, clones)
        logger.info(f"Clone {cid} deleted")
    except Exception as e:
        logger.error(f"delete_clone_bot failed: {e}")


async def show_loading_welcome(update: Update, context: ContextTypes.DEFAULT_TYPE):
    target = update.message if update.message else (update.callback_query.message if update.callback_query else None)
    if not target:
        return
    msg = None
    try:
        msg = await target.reply_text(LOADING_FRAMES[0])
    except Exception:
        await show_main_panel(update, context)
        return

    for frame in LOADING_FRAMES[1:]:
        await asyncio.sleep(0.4)
        try:
            await msg.edit_text(frame)
        except Exception:
            pass

    await asyncio.sleep(0.3)

    lines = [
        f"⚡ <b>ᴡᴇʟᴄᴏᴍᴇ ᴛᴏ {BOT_NAME}</b> ⚡",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "",
        f"💎 <b>ʏᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴏᴛᴘ sᴏʟᴜᴛɪᴏɴ</b>",
        "",
        "🚀 ɢᴇᴛ ʀᴇᴀʟ ᴠɪʀᴛᴜᴀʟ ɴᴜᴍʙᴇʀs ғᴏʀ ᴀɴʏ sᴇʀᴠɪᴄᴇ",
        "⚡ ʀᴇᴄᴇɪᴠᴇ ᴏᴛᴘs ɪɴsᴛᴀɴᴛʟʏ ᴡɪᴛʜ 99% sᴜᴄᴄᴇss",
        "⭐ ᴘʀᴇᴍɪᴜᴍ ǫᴜᴀʟɪᴛʏ • ғᴀsᴛ ᴅᴇʟɪᴠᴇʀʏ • ʀᴇʟɪᴀʙʟᴇ",
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        f"👑 <b>ᴘʀᴇᴍɪᴜᴍ ᴏᴛᴘ ʙᴏᴛ</b>",
        f"👨‍💻 <b>ᴅᴇᴠᴇʟᴏᴘᴇᴅ ʙʏ:</b> <a href='{DEVELOPER_URL}'>{DEV_NAME}</a>"
    ]

    current_text = ""
    for line in lines:
        if line.strip():
            current_text += line + "\n"
        else:
            current_text += "\n"
            continue

        try:
            await msg.edit_text(current_text + " ▌", parse_mode="HTML", disable_web_page_preview=True)
            await asyncio.sleep(0.25)
        except Exception:
            pass

    try:
        await msg.edit_text(current_text.strip(), parse_mode="HTML", disable_web_page_preview=True)
    except Exception:
        pass

    await asyncio.sleep(0.5)
    await show_main_panel(update, context)


async def show_currency_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "💱 <b>ꜱᴇʟᴇᴄᴛ ʏᴏᴜʀ ᴄᴜʀʀᴇɴᴄʏ</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "🎯 ᴄʜᴏᴏꜱᴇ ᴛʜᴇ ᴄᴜʀʀᴇɴᴄʏ ꜰᴏʀ ʏᴏᴜʀ ᴇᴀʀɴɪɴɢꜱ:\n\n"
        "🇵🇰 <b>PKR</b> — ᴘᴀᴋɪꜱᴛᴀɴɪ ʀᴜᴘᴇᴇ\n"
        "   <i>ᴡɪᴛʜᴅʀᴀᴡ ᴠɪᴀ ᴇᴀꜱʏᴘᴀɪꜱᴀ</i>\n\n"
        "🇺🇸 <b>USD</b> — ᴜꜱ ᴅᴏʟʟᴀʀ\n"
        "   <i>ᴡɪᴛʜᴅʀᴀᴡ ᴠɪᴀ ʙɪɴᴀɴᴄᴇ</i>\n\n"
        "⚠️ <b>ɴᴏᴛᴇ:</b> ᴛʜɪꜱ ᴄʜᴏɪᴄᴇ ɪꜱ <b>ᴘᴇʀᴍᴀɴᴇɴᴛ</b> ᴀɴᴅ ᴄᴀɴ'ᴛ ʙᴇ ᴄʜᴀɴɢᴇᴅ ʟᴀᴛᴇʀ."
    )
    kb = InlineKeyboardMarkup([
        [btn_ok("🇵🇰 ᴘᴀᴋɪꜱᴛᴀɴɪ ʀᴜᴘᴇᴇ (PKR)", callback_data="sel_currency:PKR")],
        [btn_pri("🇺🇸 ᴜꜱ ᴅᴏʟʟᴀʀ (USD)", callback_data="sel_currency:USD")],
    ])
    if update.callback_query:
        await safe_edit(update.callback_query, text, reply_markup=kb)
    else:
        await update.message.reply_text(text, parse_mode="HTML", reply_markup=kb)


async def select_currency_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    try:
        currency = q.data.split(":", 1)[1]
    except Exception:
        return
    if currency not in ("PKR", "USD"):
        return
    u = get_user_record(uid)
    if u.get("currency"):
        await safe_edit(q, f"✅ ʏᴏᴜʀ ᴄᴜʀʀᴇɴᴄʏ ɪꜱ ᴀʟʀᴇᴀᴅʏ ꜱᴇᴛ ᴛᴏ <b>{u['currency']}</b>.")
        return
    update_user_record(uid, currency=currency)
    flag = "🇵🇰" if currency == "PKR" else "🇺🇸"
    await safe_edit(q, f"✅ <b>ᴄᴜʀʀᴇɴᴄʏ ꜱᴇᴛ!</b>\n\n{flag} <b>{currency}</b>\n\n🚀 ꜱᴛᴀʀᴛɪɴɢ ʙᴏᴛ...")
    await asyncio.sleep(0.5)
    await show_main_panel(update, context)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await send_typing(update, context)
    clone_sessions.pop(user.id, None)
    activation_waiting.discard(user.id)
    user_search_state.pop(user.id, None)
    bot_edit_state.pop(user.id, None)
    admin_clone_edit_state.pop(user.id, None)
    fake_otp_state.pop(user.id, None)
    user_manage_state.pop(user.id, None)
    user_history_waiting.pop(user.id, None)
    exchange_worker_add_state.pop(user.id, None)
    exchange_user_state.pop(user.id, None)
    wallet_set_state.pop(user.id, None)
    admin_rate_state.pop(user.id, None)
    is_new = await asyncio.to_thread(db_add_user, user.id, user.first_name, user.username)
    try:
        update_user_record(user.id, update_pending=False)
    except Exception:
        pass
    try:
        await asyncio.to_thread(db_log_activity, user.id, "start")
    except Exception:
        pass
    if context.args:
        arg = context.args[0]
        if arg.startswith("ref_") and is_new:
            ref_id = arg[4:]
            if ref_id.isdigit() and int(ref_id) != user.id:
                users = load_users()
                key = str(user.id)
                if key in users and not users[key].get("referred_by"):
                    users[key]["referred_by"] = int(ref_id)
                    save_users(users)
                    try:
                        await get_bot().send_message(
                            chat_id=int(ref_id),
                            text=(
                                f"🎉 <b>ɴᴇᴡ ʀᴇꜰᴇʀʀᴀʟ!</b>\n\n"
                                f"👤 <b>ɴᴀᴍᴇ:</b> {esc(user.first_name)}\n"
                                f"📛 <b>ᴜꜱᴇʀɴᴀᴍᴇ:</b> @{esc(user.username or 'N/A')}\n"
                                f"🆔 <b>ID:</b> <code>{user.id}</code>\n\n"
                                f"🎁 ʏᴏᴜ ɴᴏᴡ ʜᴀᴠᴇ <b>+1 ʀᴇꜰᴇʀʀᴀʟ</b>!"
                            ),
                            parse_mode="HTML"
                        )
                    except Exception:
                        pass
    if is_new:
        await notify_admin(
            f"🆕 <b>ɴᴇᴡ ᴜꜱᴇʀ ꜱᴛᴀʀᴛᴇᴅ!</b>\n\n"
            f"👤 <b>ɴᴀᴍᴇ:</b> {esc(user.first_name)}\n"
            f"🆔 <b>ᴜꜱᴇʀ ɪᴅ:</b> <code>{user.id}</code>\n"
            f"📛 <b>ᴜꜱᴇʀɴᴀᴍᴇ:</b> @{esc(user.username or 'N/A')}"
        )
    if user.id == ADMIN_USER_ID:
        if context.args and context.args[0].startswith("pre_"):
            await show_range_numbers(update, context, context.args[0][4:])
            return
        if context.args and context.args[0] == "number":
            await getnum_callback(update, context)
            return
        await show_admin_panel(update, context)
        return
    if is_user_blocked(user.id):
        await send_block_message(update, context)
        return
    if not is_bot_activated():
        await show_maintenance_notice(update, context, get_activation_notice_text())
        return
    if config.get("maintenance_mode", False):
        await show_maintenance_notice(update, context)
        return
    missing = await check_membership(user.id)
    if missing:
        await show_join_prompt(update, context, missing)
        return

    u = get_user_record(user.id)
    if not u.get("currency"):
        await show_currency_selection(update, context)
        return

    if context.args:
        arg = context.args[0]
        if arg.startswith("pre_"):
            await show_range_numbers(update, context, arg[4:])
            return
        if arg == "number":
            await getnum_callback(update, context)
            return

    await show_loading_welcome(update, context)


async def send_block_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        text = (
            "🚫 <b>ʏᴏᴜ ʜᴀᴠᴇ ʙᴇᴇɴ ʙʟᴏᴄᴋᴇᴅ</b>\n\n"
            "ʏᴏᴜʀ ᴀᴄᴄᴇꜱꜱ ᴛᴏ ᴛʜɪꜱ ʙᴏᴛ ʜᴀꜱ ʙᴇᴇɴ ʀᴇᴠᴏᴋᴇᴅ.\n\n"
            "👉 ᴘʟᴇᴀꜱᴇ ᴄᴏɴᴛᴀᴄᴛ ᴛʜᴇ ᴀᴅᴍɪɴ ᴛᴏ ʀᴇQᴜᴇꜱᴛ ᴜɴʙʟᴏᴄᴋ."
        )
        kb = InlineKeyboardMarkup([
            [btn_ok("📩 ᴀꜱᴋ ᴀᴅᴍɪɴ ꜰᴏʀ ᴜɴʙʟᴏᴄᴋ", url=f"tg://user?id={ADMIN_USER_ID}")]
        ])
        if update.callback_query:
            await update.callback_query.answer("You are blocked", show_alert=True)
        elif update.message:
            await update.message.reply_text(text, parse_mode="HTML", reply_markup=kb)
    except Exception:
        pass


async def show_range_numbers(update: Update, context: ContextTypes.DEFAULT_TYPE, prefix: str, mode: str = "with"):
    user_id = update.effective_user.id
    prefix = re.sub(r"\D", "", prefix or "")
    if not prefix or len(prefix) < 5:
        target = update.message if update.message else (update.callback_query.message if update.callback_query else None)
        if target:
            await target.reply_text("❌ Invalid range.")
        return

    missing = await check_membership(user_id)
    if missing and user_id != ADMIN_USER_ID:
        await show_join_prompt(update, context, missing)
        return

    numbers = await asyncio.to_thread(db_get_numbers_by_range, prefix, 3)
    target = update.message if update.message else (update.callback_query.message if update.callback_query else None)

    if not numbers:
        text = (
            f"🔍 <b>ᴘʀᴇꜰɪx:</b> <code>{esc(prefix)}</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"❌ <b>ɴᴏ ɴᴜᴍʙᴇʀꜱ ᴀᴠᴀɪʟᴀʙʟᴇ ᴏꜰ ᴛʜɪꜱ ʀᴀɴɢᴇ</b>"
        )
        kb = InlineKeyboardMarkup([
            [btn_pri("🔙 ʙᴀᴄᴋ", callback_data="joined")],
            [btn_ok("🔄 ᴄʜᴀɴɢᴇ ʀᴀɴɢᴇ", callback_data="getnum")],
        ])
        if update.callback_query:
            await safe_edit(update.callback_query, text, reply_markup=kb)
        elif target:
            try:
                await target.reply_text(text, parse_mode="HTML", reply_markup=kb)
            except Exception:
                pass
        return

    for num in numbers:
        await asyncio.to_thread(db_assign_number, user_id, num)

    cc = await asyncio.to_thread(_derive_region_from_prefix_or_numbers, prefix, numbers)
    service = "Mixed"
    try:
        src = await asyncio.to_thread(db_get_number_source, numbers[0])
        if src:
            service = _service_display_name(src)
    except Exception:
        pass

    price_display = None
    try:
        reward_pkr = await asyncio.to_thread(db_get_number_reward, numbers[0])
        currency = await asyncio.to_thread(get_user_currency, user_id)
        price_display = format_amount(reward_pkr, currency)
    except Exception:
        pass

    display_nums = [_disp_number(n, mode) for n in numbers]
    msg = _format_number_display(cc, service, display_nums, prefix, price_display)

    keyboard = []
    for n, dn in zip(numbers, display_nums):
        keyboard.append([btn_ok(f"📋 ᴄᴏᴘʏ  •  {dn}", copy_text=CopyTextButton(dn))])
    if mode == "without":
        cc_btn = btn_ok("➕ ᴀᴅᴅ ᴄᴄ", callback_data=f"range_cctoggle:{prefix}:with")
    else:
        cc_btn = btn_bad("➖ ʀᴇᴍᴏᴠᴇ ᴄᴄ", callback_data=f"range_cctoggle:{prefix}:without")
    keyboard.append([btn_pri("🔄 ʀᴇꜰʀᴇꜱʜ", callback_data=f"range_refresh:{prefix}:{mode}"), cc_btn])
    keyboard.append([btn_ok("📥 ᴏᴛᴘ ɢʀᴏᴜᴘ", url=OTP_GROUP_URL)])
    keyboard.append([btn_bad("🌐 ᴄʜᴀɴɢᴇ", callback_data="getnum")])
    keyboard.append([btn_pri("🔙 ᴍᴀɪɴ ᴍᴇɴᴜ", callback_data="joined")])
    kb = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await safe_edit(update.callback_query, msg, reply_markup=kb)
    elif target:
        try:
            await target.reply_text(msg, parse_mode="HTML", reply_markup=kb)
        except Exception:
            pass


async def range_refresh_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    parts = q.data.split(":")
    prefix = parts[1] if len(parts) > 1 else ""
    mode = parts[2] if len(parts) > 2 else "with"
    user_id = q.from_user.id
    phones = await asyncio.to_thread(db_clear_user_assignments, user_id)
    for p in phones:
        try:
            await asyncio.to_thread(db_remove_number, p, False)
        except Exception:
            pass
    await show_range_numbers(update, context, prefix, mode)


async def range_cctoggle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    parts = q.data.split(":")
    prefix = parts[1] if len(parts) > 1 else ""
    mode = parts[2] if len(parts) > 2 else "without"
    await show_range_numbers(update, context, prefix, mode)


async def pre_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await is_maintenance_block(update, context):
        return
    if not context.args:
        await update.message.reply_text("Usage: /pre <range e.g. 96477987>")
        return
    prefix = re.sub(r"\D", "", context.args[0])
    await show_range_numbers(update, context, prefix)


async def show_admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    clone_enabled = config.get("clone_enabled", True)
    source_mode = config.get("otp_source", "userbot")
    maint = config.get("maintenance_mode", False)
    alerts = config.get("api_alerts_enabled", True)
    paused = config.get("otp_paused", False)
    update_mode = config.get("update_mode", False)
    activated = is_bot_activated()
    source_label = "ᴜꜱᴇʀʙᴏᴛ" if source_mode == "userbot" else "ᴀᴜᴛᴏ"
    clone_status = "🟢 ON" if clone_enabled else "🔴 OFF"
    maint_status = "🔴 ON" if maint else "🟢 OFF"
    alert_status = "🟢 ON" if alerts else "🔴 OFF"
    pause_status = "⏸ PAUSED" if paused else "▶️ RUNNING"
    act_status = "🟢 ACTIVE" if activated else "🔴 INACTIVE"
    update_status = "🟢 ON" if update_mode else "🔴 OFF"
    ub_all = api_status.get("userbot_total_all", 0)
    ub_seen = api_status.get("userbot_total_seen", 0)
    ub_skip = api_status.get("userbot_total_skipped", 0)
    ub_otps = api_status.get("userbot_total_otps", 0)
    ub_queue = api_status.get("userbot_queue_size", 0)
    fwd_ready = bool(FORWARDER_BOT_TOKEN and FORWARDER_BOT_TOKEN.strip())
    fwd_status = "🟢 ON" if fwd_ready else "🔴 OFF"
    fwd_count = api_status.get("forwarder_total_otps", 0)
    dup_skip = api_status.get("duplicate_otps_skipped", 0)
    clone_dup = api_status.get("clone_otp_dedup_skipped", 0)
    clones_count = len(load_json(CLONES_FILE, {}))
    exch_count = len(db_get_exchange_workers())
    pending_wd = len(db_get_pending_withdrawals())
    msg = (
        f"👑 <b>ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ</b>\n━━━━━━━━━━━━━━━━━━━━\n"
        f"🔌 <b>ꜱᴛᴀᴛᴜꜱ:</b> {act_status}\n"
        f"📥 <b>OTP ǫᴜᴇᴜᴇ:</b> <code>{ub_queue}</code>\n"
        f"🔀 <b>ꜰᴏʀᴡᴀʀᴅᴇʀ:</b> {fwd_status} • <code>{fwd_count}</code>\n"
        f"⏭ <b>ᴅᴜᴘʟɪᴄᴀᴛᴇꜱ ꜱᴋɪᴘᴘᴇᴅ:</b> <code>{dup_skip}</code>\n"
        f"🤖 <b>ᴄʟᴏɴᴇ ʙᴏᴛꜱ:</b> <code>{clones_count}</code> (ᴅᴜᴘ ꜱᴋɪᴘ: <code>{clone_dup}</code>)\n"
        f"🎛 <b>ᴇxᴄʜᴀɴɢᴇ ᴡᴏʀᴋᴇʀꜱ:</b> <code>{exch_count}</code>\n"
        f"💳 <b>ᴘᴇɴᴅɪɴɢ ᴡɪᴛʜᴅʀᴀᴡᴀʟꜱ:</b> <code>{pending_wd}</code>\n\n"
        f"✨ ᴄʜᴏᴏꜱᴇ ᴀɴ ᴀᴄᴛɪᴏɴ:"
    )
    keyboard = [
        [btn_ok(f"🔐 ꜱᴇꜱꜱɪᴏɴ: {act_status}", callback_data="admin_session")],
        [btn_ok(f"💵 ᴜꜱᴅ ʀᴀᴛᴇ: ₨{get_usd_rate():.2f}", callback_data="admin_set_usd_rate")],
        [btn_ok("📥 ᴅᴏᴡɴʟᴏᴀᴅ ꜰɪʟᴇꜱ", callback_data="dl_files_menu")],
        [btn_pri(f"📡 ꜱᴏᴜʀᴄᴇ: {source_label}", callback_data="toggle_otp_source")],
        [btn_pri("📊 ꜱᴛᴀᴛꜱ", callback_data="admin_stats"),
         btn_pri("📢 ʙʀᴏᴀᴅᴄᴀꜱᴛ", callback_data="admin_broadcast")],
        [btn_ok(f"💳 ᴡɪᴛʜᴅʀᴀᴡᴀʟꜱ ({pending_wd})", callback_data="admin_withdrawals")],
        [btn_pri("🤖 ᴄʟᴏɴᴇ ʙᴏᴛꜱ ᴍᴀɴᴀɢᴇ", callback_data="admin_clones_list")],
        [btn_pri("🎛 ᴇxᴄʜᴀɴɢᴇ ᴡᴏʀᴋᴇʀꜱ", callback_data="admin_exch_workers")],
        [btn_pri("👤 ᴜꜱᴇʀ ʜɪꜱᴛᴏʀʏ", callback_data="admin_user_history"),
         btn_pri("🚫 ᴜꜱᴇʀ ᴍᴀɴᴀɢᴇ", callback_data="admin_user_manage")],
        [btn_pri("🎭 ꜰᴀᴋᴇ OTP", callback_data="admin_fake_otp"),
         btn_pri("🎫 ᴛɪᴄᴋᴇᴛꜱ", callback_data="admin_tickets_menu")],
        [btn_bad("🗑 ʀᴇᴍᴏᴠᴇ", callback_data="admin_remove"),
         btn_bad("🧹 ᴄʟᴇᴀʀ ɴᴜᴍʙᴇʀꜱ", callback_data="admin_clear_all")],
        [btn_bad("🗑 ᴄʟᴇᴀʀ ᴏᴛᴘꜱ", callback_data="admin_clear_otps"),
         btn_ok(f"🔔 ᴀʟᴇʀᴛꜱ: {alert_status}", callback_data="admin_log_toggle")],
        [btn_ok(f"ᴏᴛᴘ ᴍꜱɢ: {pause_status}", callback_data="admin_otp_toggle"),
         btn_pri("📢 ᴄʜᴀɴɴᴇʟꜱ", callback_data="admin_channels")],
        [btn_ok(f"🔄 ᴜᴘᴅᴀᴛᴇ ᴍᴏᴅᴇ: {update_status}", callback_data="admin_update_toggle")],
        [btn_ok(f"👤 ᴜʙ ᴅᴇʙᴜɢ ({ub_all}/{ub_seen}/{ub_skip}/{ub_otps})", callback_data="admin_ub_debug")],
        [btn_ok("📋 ᴜꜱᴇʀʙᴏᴛ ᴄʜᴀᴛꜱ", callback_data="admin_ub_chats")],
        [btn_ok(f"📥 ꜱᴏᴜʀᴄᴇ ɢʀᴏᴜᴘꜱ ({len(get_source_groups())})", callback_data="admin_source_groups")],
        [btn_pri("🔍 ꜰɪɴᴅ ᴏᴛᴘ", callback_data="admin_find_otp"),
         btn_pri("📈 ᴛʀᴀꜰꜰɪᴄ", callback_data="admin_traffic")],
        [btn_ok(f"🤖 ᴄʟᴏɴᴇ: {clone_status}", callback_data="admin_toggle_clone"),
         btn_bad(f"🛠️ ᴍᴀɪɴᴛ: {maint_status}", callback_data="admin_toggle_maint")],
        [btn_pri("👤 ᴜꜱᴇʀ ᴘᴀɴᴇʟ", callback_data="user_panel")],
    ]
    if update.callback_query:
        query = update.callback_query
        if query.message.photo:
            try:
                await query.message.delete()
            except Exception:
                pass
            await query.message.reply_text(text=msg, parse_mode="HTML",
                                           reply_markup=InlineKeyboardMarkup(keyboard))
        else:
            await safe_edit(query, msg, reply_markup=InlineKeyboardMarkup(keyboard))
    else:
        await update.message.reply_text(text=msg, parse_mode="HTML",
                                        reply_markup=InlineKeyboardMarkup(keyboard))


async def show_main_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id if update.effective_user else None
    msg = (
        f"🎛 <b>ᴍᴀɪɴ ᴘᴀɴᴇʟ</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 <b>ᴜꜱᴇʀ:</b> {esc(update.effective_user.first_name)}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"👇 <b>ᴄʜᴏᴏꜱᴇ ꜰʀᴏᴍ ᴛʜᴇ ᴋᴇʏʙᴏᴀʀᴅ ʙᴇʟᴏᴡ:</b>"
    )
    kb = await get_main_reply_keyboard_async(user_id)
    if update.callback_query:
        try:
            await update.callback_query.message.reply_text(text=msg, parse_mode="HTML", reply_markup=kb)
        except Exception:
            try:
                await update.callback_query.message.reply_text(text=msg, parse_mode="HTML")
            except Exception:
                pass
    else:
        await update.message.reply_text(text=msg, parse_mode="HTML", reply_markup=kb)


async def joined_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if await is_maintenance_block(update, context):
        return
    missing = await check_membership(query.from_user.id)
    if not missing:
        await show_main_panel(update, context)
    else:
        await show_join_prompt(update, context, missing)


async def user_panel_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    await show_main_panel(update, context)


async def user_search_svc_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if await is_maintenance_block(update, context):
        return
    if not await ensure_joined(update, context):
        return
    try:
        service = q.data.split(":", 1)[1]
        countries = await asyncio.to_thread(db_get_countries_from_history, service)
        if not countries:
            await safe_edit(q, "❌ No countries for this service.",
                            reply_markup=InlineKeyboardMarkup([[btn_pri("🔙 Back", callback_data="usearch_back")]]))
            return
        kb = []
        sorted_countries = sorted(countries.items(), key=lambda x: x[1], reverse=True)
        for cc, cnt in sorted_countries[:20]:
            flag = get_flag_emoji(cc)
            cname = get_country_name(cc)
            kb.append([btn(f"{flag} {cname} ({cnt})", callback_data=f"usearch_cc:{service}:{cc}")])
        kb.append([btn_pri("🔙 Back", callback_data="usearch_back")])
        srv_cap = service.capitalize() if service else "Unknown"
        emoji = SERVICE_EMOJI_MAP.get(srv_cap, "🌟")
        await safe_edit(q,
            f"🔍 <b>ꜱᴇᴀʀᴄʜ ᴏᴛᴘ — ꜱᴛᴇᴘ 2/3</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{emoji} Service: <b>{esc(srv_cap)}</b>\n\n"
            f"🌐 <b>ꜱᴇʟᴇᴄᴛ ᴄᴏᴜɴᴛʀʏ:</b>",
            reply_markup=InlineKeyboardMarkup(kb)
        )
    except Exception as e:
        logger.error(f"user_search_svc_callback error: {e}")


async def user_search_cc_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if await is_maintenance_block(update, context):
        return
    if not await ensure_joined(update, context):
        return
    try:
        parts = q.data.split(":")
        if len(parts) < 3:
            return
        service = parts[1]
        cc = parts[2]
        user_id = q.from_user.id
        user_search_state[user_id] = {"service": service, "cc": cc, "step": "input"}
        srv_cap = service.capitalize() if service else "Unknown"
        emoji = SERVICE_EMOJI_MAP.get(srv_cap, "🌟")
        text = (
            f"🔍 <b>ꜱᴇᴀʀᴄʜ ᴏᴛᴘ — ꜱᴛᴇᴘ 3/3</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{emoji} Service: <b>{esc(srv_cap)}</b>\n"
            f"{get_flag_emoji(cc)} Country: <b>{esc(get_country_name(cc))}</b>\n\n"
            f"📝 <b>ꜱᴇɴᴅ ᴛʜᴇ ɴᴜᴍʙᴇʀ</b>\n\n"
            f"❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ."
        )
        await safe_edit(q, text,
            reply_markup=InlineKeyboardMarkup([[btn_bad("❌ Cancel", callback_data="usearch_cancel")]])
        )
    except Exception as e:
        logger.error(f"user_search_cc_callback error: {e}")


async def user_search_cancel_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    user_search_state.pop(q.from_user.id, None)
    try:
        await safe_edit(q, "❌ Search cancelled.")
    except Exception:
        pass


async def user_search_back_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if await is_maintenance_block(update, context):
        return
    if not await ensure_joined(update, context):
        return
    try:
        services = await asyncio.to_thread(db_get_services_from_history)
        if not services:
            await safe_edit(q, "❌ No OTPs available.")
            return
        kb = []
        for srv in services:
            srv_cap = srv.capitalize() if srv else "Unknown"
            emoji = SERVICE_EMOJI_MAP.get(srv_cap, "🌟")
            kb.append([btn(f"{emoji} {srv_cap}", callback_data=f"usearch_svc:{srv}")])
        kb.append([btn_pri("🔙 Cancel", callback_data="usearch_cancel")])
        await safe_edit(q,
            "🔍 <b>ꜱᴇᴀʀᴄʜ ᴏᴛᴘ — ꜱᴛᴇᴘ 1/3</b>\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "📲 <b>ꜱᴇʟᴇᴄᴛ ꜱᴇʀᴠɪᴄᴇ:</b>",
            reply_markup=InlineKeyboardMarkup(kb)
        )
    except Exception as e:
        logger.error(f"user_search_back_callback error: {e}")


async def process_user_search_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user_id = update.effective_user.id
    if user_id not in user_search_state:
        return False
    text = (update.message.text or "").strip()
    if not text:
        return True
    if text in REPLY_KB_TEXTS:
        user_search_state.pop(user_id, None)
        return False
    if text.lower() == "/cancel":
        user_search_state.pop(user_id, None)
        await update.message.reply_text("❌ Search cancelled.", reply_markup=await get_main_reply_keyboard_async(user_id))
        return True
    state = user_search_state.pop(user_id, None)
    if not state or state.get("step") != "input":
        return True
    try:
        results = await asyncio.to_thread(db_search_otps_any, text)
    except Exception as e:
        logger.error(f"user search query failed: {e}")
        await update.message.reply_text("❌ Search failed.", reply_markup=await get_main_reply_keyboard_async(user_id))
        return True
    if not results:
        await update.message.reply_text(
            f"🔍 <b>Search Results</b>\n"
            f"───────────────────\n"
            f"🔎 Pattern: <code>{esc(text)}</code>\n\n"
            f"❌ <b>Kuch nahi mila.</b>",
            parse_mode="HTML",
            reply_markup=await get_main_reply_keyboard_async(user_id)
        )
        return True
    lines = [
        f"🔍 <b>Search Results</b>",
        f"───────────────────",
        f"🔎 Pattern: <code>{esc(text)}</code>",
        f"📊 Found: <code>{len(results)}</code>",
        f"───────────────────\n",
    ]
    for r in results[:20]:
        num, svc, otp, src, recv = r
        num_masked = mask_phone(num)
        svc_res_cap = svc.capitalize() if svc else "Unknown"
        svc_emoji = SERVICE_EMOJI_MAP.get(svc_res_cap, "🌍")
        try:
            recv_short = recv.split(".")[0] if recv else "N/A"
        except Exception:
            recv_short = "N/A"
        lines.append(
            f"{svc_emoji} <b>{esc(svc_res_cap)}</b> • <code>{esc(num_masked)}</code>\n"
            f"🔑 <code>{esc(otp or 'N/A')}</code>\n"
            f"🕒 <code>{esc(recv_short)}</code>"
        )
    if len(results) > 20:
        lines.append(f"\n<i>...and {len(results) - 20} more</i>")
    await update.message.reply_text(
        "\n".join(lines),
        parse_mode="HTML",
        reply_markup=await get_main_reply_keyboard_async(user_id)
    )
    return True


async def getnum_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query:
        await query.answer()
    if await is_maintenance_block(update, context):
        return
    if not await ensure_joined(update, context):
        return
    services = await asyncio.to_thread(db_get_services_with_counts)
    text = (
        f"🎯 <b>ꜱᴇʟᴇᴄᴛ ɴᴜᴍʙᴇʀ ᴛʏᴘᴇ</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💎 <b>ꜱᴇʀᴠɪᴄᴇ ɴᴜᴍʙᴇʀꜱ</b>\n\n"
        f"👇 <b>ᴄʜᴏᴏꜱᴇ ᴀ ꜱᴇʀᴠɪᴄᴇ:</b>"
    )
    keyboard = []
    if services:
        for srv, cnt in services.items():
            srv_cap = srv.capitalize() if srv else "Other"
            emoji = SERVICE_EMOJI_MAP.get(srv_cap, "🌟")
            keyboard.append([btn(f"{emoji} {srv_cap}", callback_data=f"numtype:{srv}")])
    else:
        text += "\n\n<i>ɴᴏ ꜱᴇʀᴠɪᴄᴇ ɴᴜᴍʙᴇʀꜱ ʏᴇᴛ.</i>"
    keyboard.append([btn_pri("🔙 ʙᴀᴄᴋ", callback_data="joined")])
    markup = InlineKeyboardMarkup(keyboard)
    if query:
        await safe_edit(query, text, reply_markup=markup)
    elif update.effective_message:
        await update.effective_message.reply_text(text, parse_mode="HTML", reply_markup=markup)

async def _show_otp_type_selection(query, service):
    srv_cap = service.capitalize()
    emoji = SERVICE_EMOJI_MAP.get(srv_cap, "🌟")
    text = (
        f"{emoji} <b>{esc(srv_cap)} ɴᴜᴍʙᴇʀꜱ</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"📡 <b>ꜱᴇʟᴇᴄᴛ ᴏᴛᴘ ʀᴇᴄᴇɪᴠɪɴɢ ᴛʏᴘᴇ:</b>\n\n"
        f"Choose how you want to receive the OTP."
    )
    kb = InlineKeyboardMarkup([
        [btn_ok("💬 ꜱᴍꜱ ᴏᴛᴘ", callback_data=f"otptype:sms:{service}")],
        [btn_pri("📞 ᴠᴏɪᴄᴇ ᴄᴀʟʟ ᴏᴛᴘ", callback_data=f"otptype:voice:{service}")],
        [btn_bad("🔙 ʙᴀᴄᴋ", callback_data="getnum")],
    ])
    await safe_edit(query, text, reply_markup=kb)


async def _show_countries_for_service(query, service, otp_type=None):
    srv_cap = service.capitalize()
    emoji = SERVICE_EMOJI_MAP.get(srv_cap, "🌟")
    if otp_type:
        countries = await asyncio.to_thread(db_get_countries_by_service_and_type, service, otp_type)
    else:
        countries = await asyncio.to_thread(db_get_countries_by_service, service)

    if not countries:
        await safe_edit(
            query,
            "❌ <b>ɴᴏ ɴᴜᴍʙᴇʀꜱ ᴀᴠᴀɪʟᴀʙʟᴇ.</b>",
            reply_markup=InlineKeyboardMarkup([[btn_pri("🔙 ʙᴀᴄᴋ", callback_data="getnum")]])
        )
        return

    type_label = f" • 📞 Voice" if otp_type == "voice" else ""
    title = f"{emoji} <b>{esc(srv_cap)} ɴᴜᴍʙᴇʀꜱ{type_label} — ᴄʜᴏᴏꜱᴇ ᴀ ᴄᴏᴜɴᴛʀʏ:</b>"
    keyboard = []
    for cc, count in countries.items():
        flag = get_flag_emoji(cc)
        cname = get_country_name(cc)
        if otp_type:
            keyboard.append([btn(f"{flag} {cname}", callback_data=f"country:{cc}:{service}:{otp_type}")])
        else:
            keyboard.append([btn(f"{flag} {cname}", callback_data=f"country:{cc}:{service}")])
    keyboard.append([btn_pri("🔙 ʙᴀᴄᴋ", callback_data="getnum")])
    await safe_edit(query, title, reply_markup=InlineKeyboardMarkup(keyboard))


async def otptype_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if await is_maintenance_block(update, context):
        return
    if not await ensure_joined(update, context):
        return
    parts = query.data.split(":")
    otp_type = parts[1]
    service = parts[2]
    context.user_data["otp_type"] = otp_type
    context.user_data["num_type"] = service
    await _show_countries_for_service(query, service, otp_type)

async def numtype_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if await is_maintenance_block(update, context):
        return
    if not await ensure_joined(update, context):
        return
    num_type = query.data.split(":", 1)[1]
    context.user_data["num_type"] = num_type

    if num_type.lower() == "whatsapp":
        types = await asyncio.to_thread(db_get_otp_types_for_service, num_type)
        has_voice = "voice" in [t.lower() for t in types]
        if has_voice:
            await _show_otp_type_selection(query, num_type)
            return

    await _show_countries_for_service(query, num_type, None)


async def _expire_previous_numbers(context, chat_id, query_msg_id):
    prev_msg_id = context.user_data.get("last_country_msg_id")
    if not prev_msg_id or prev_msg_id == query_msg_id:
        return
    try:
        await context.bot.edit_message_text(
            chat_id=chat_id,
            message_id=prev_msg_id,
            text="❌ <b>ɴᴜᴍʙᴇʀꜱ ᴇxᴘɪʀᴇᴅ</b>\n\nᴛʜᴇꜱᴇ ɴᴜᴍʙᴇʀꜱ ᴀʀᴇ ɴᴏ ʟᴏɴɢᴇʀ ᴠᴀʟɪᴅ.",
            parse_mode="HTML",
            reply_markup=None
        )
    except Exception:
        pass


def _disp_number(num: str, mode: str = "with") -> str:
    if mode == "without":
        try:
            parsed = phonenumbers.parse(num)
            return str(parsed.national_number)
        except Exception:
            return re.sub(r"\D", "", num or "")
    return num


async def _render_country_numbers(query, cc, num_type, numbers, mode="with", otp_type=None):
    display_nums = [_disp_number(n, mode) for n in numbers]
    prefix = None
    if numbers:
        prefix = get_range_from_number(numbers[0])
    service_disp = _service_display_name(num_type)
    price_display = None
    try:
        uid = query.from_user.id
        reward_pkr = await asyncio.to_thread(db_get_number_reward, numbers[0])
        currency = await asyncio.to_thread(get_user_currency, uid)
        price_display = format_amount(reward_pkr, currency)
    except Exception:
        pass
    msg = _format_number_display(cc, service_disp, display_nums, prefix, price_display)
    if otp_type == "voice":
        msg += "\n📞 <b>OTP Type:</b> Voice Call"
    keyboard = []
    for n, dn in zip(numbers, display_nums):
        keyboard.append([btn_ok(f"📋 ᴄᴏᴘʏ  •  {dn}", copy_text=CopyTextButton(dn))])
    otp_suffix = f":{otp_type}" if otp_type else ""
    if mode == "without":
        cc_btn = btn_ok("➕ ᴀᴅᴅ ᴄᴄ", callback_data=f"cctoggle:{cc}:{num_type}{otp_suffix}:with")
    else:
        cc_btn = btn_bad("➖ ʀᴇᴍᴏᴠᴇ ᴄᴄ", callback_data=f"cctoggle:{cc}:{num_type}{otp_suffix}:without")
    keyboard.append([btn_pri("🔄 ʀᴇꜰʀᴇꜱʜ", callback_data=f"refresh:{cc}:{num_type}{otp_suffix}"), cc_btn])
    keyboard.append([btn_ok("📥 ᴏᴛᴘ ɢʀᴏᴜᴘ", url=OTP_GROUP_URL)])
    keyboard.append([btn_bad("🌐 ᴄʜᴀɴɢᴇ", callback_data=f"numtype:{num_type}")])
    keyboard.append([btn_pri("🔙 ᴍᴀɪɴ ᴍᴇɴᴜ", callback_data="joined")])
    await safe_edit(query, msg, reply_markup=InlineKeyboardMarkup(keyboard))


async def country_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if await is_maintenance_block(update, context):
        return
    if not await ensure_joined(update, context):
        return
    parts = query.data.split(":")
    cc = parts[1]
    num_type = parts[2] if len(parts) > 2 else "whatsapp"
    otp_type = parts[3] if len(parts) > 3 else context.user_data.get("otp_type", "sms")
    user_id = query.from_user.id

    prev_country = context.user_data.get("selected_country")
    prev_type = context.user_data.get("num_type")
    prev_otp_type = context.user_data.get("otp_type")

    if (prev_country and prev_country != cc) or (prev_type and prev_type != num_type) or (prev_otp_type and prev_otp_type != otp_type):
        await _expire_previous_numbers(context, query.message.chat_id, query.message.message_id)
        phones = await asyncio.to_thread(db_clear_user_assignments, user_id)
        if phones:
            for p in phones:
                try:
                    _delayed_cleanup.put_nowait({"number": p, "delay": 240})
                except Exception:
                    pass

    context.user_data["selected_country"] = cc
    context.user_data["num_type"] = num_type
    context.user_data["otp_type"] = otp_type

    if otp_type and otp_type != "sms":
        numbers = await asyncio.to_thread(db_get_random_numbers_by_country_and_type, cc, 3, num_type, otp_type)
    else:
        numbers = await asyncio.to_thread(db_get_random_numbers_by_country, cc, 3, num_type)

    if not numbers:
        await safe_edit(
            query,
            "❌ <b>ɴᴏ ɴᴜᴍʙᴇʀꜱ ꜰᴏʀ ᴛʜɪꜱ ᴄᴏᴜɴᴛʀʏ ʀɪɢʜᴛ ɴᴏᴡ.</b>",
            reply_markup=InlineKeyboardMarkup([[btn_pri("🔙 ʙᴀᴄᴋ", callback_data=f"numtype:{num_type}")]])
        )
        return

    for num in numbers:
        await asyncio.to_thread(db_assign_number, user_id, num)

    await _render_country_numbers(query, cc, num_type, numbers, "with", otp_type)
    try:
        if query.message:
            context.user_data["last_country_msg_id"] = query.message.message_id
    except Exception:
        pass


async def refresh_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if await is_maintenance_block(update, context):
        return
    if not await ensure_joined(update, context):
        return
    parts = query.data.split(":")
    cc = parts[1] if len(parts) > 1 else context.user_data.get("selected_country")
    num_type = parts[2] if len(parts) > 2 else context.user_data.get("num_type", "whatsapp")
    otp_type = parts[3] if len(parts) > 3 else context.user_data.get("otp_type", "sms")
    if not cc:
        await safe_edit(query, "⚠️ ꜱᴇʟᴇᴄᴛ ᴀ ᴄᴏᴜɴᴛʀʏ ꜰɪʀꜱᴛ.")
        return
    user_id = query.from_user.id

    phones = await asyncio.to_thread(db_clear_user_assignments, user_id)
    if phones:
        for p in phones:
            try:
                _delayed_cleanup.put_nowait({"number": p, "delay": 240})
            except Exception:
                pass

    if otp_type and otp_type != "sms":
        numbers = await asyncio.to_thread(db_get_random_numbers_by_country_and_type, cc, 3, num_type, otp_type)
    else:
        numbers = await asyncio.to_thread(db_get_random_numbers_by_country, cc, 3, num_type)

    if not numbers:
        await safe_edit(query, "❌ <b>ɴᴏ ɴᴜᴍʙᴇʀꜱ.</b>")
        return

    for num in numbers:
        await asyncio.to_thread(db_assign_number, user_id, num)

    await _render_country_numbers(query, cc, num_type, numbers, "with", otp_type)


async def cc_toggle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if await is_maintenance_block(update, context):
        return
    if not await ensure_joined(update, context):
        return
    parts = query.data.split(":")
    cc = parts[1]
    num_type = parts[2]
    otp_type = parts[3] if len(parts) > 3 else context.user_data.get("otp_type", "sms")
    mode = parts[4] if len(parts) > 4 else "without"
    user_id = query.from_user.id

    if otp_type and otp_type != "sms":
        numbers = await asyncio.to_thread(db_get_user_assignments_filtered, user_id, cc, num_type, otp_type)
        if not numbers:
            numbers = await asyncio.to_thread(db_get_random_numbers_by_country_and_type, cc, 3, num_type, otp_type)
    else:
        numbers = await asyncio.to_thread(db_get_user_assignments_filtered, user_id, cc, num_type)
        if not numbers:
            numbers = await asyncio.to_thread(db_get_random_numbers_by_country, cc, 3, num_type)

    if not numbers:
        await safe_edit(query, "❌ <b>ɴᴏ ɴᴜᴍʙᴇʀꜱ.</b>")
        return

    for n in numbers:
        await asyncio.to_thread(db_assign_number, user_id, n)

    await _render_country_numbers(query, cc, num_type, numbers, mode, otp_type)


async def countries_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await getnum_callback(update, context)


async def help_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if await is_maintenance_block(update, context):
        return
    if not await ensure_joined(update, context):
        return
    msg = (
        f"📚 <b>ʜᴇʟᴘ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💎 <b>ɢᴇᴛ ɴᴜᴍʙᴇʀ</b> → ᴘɪᴄᴋ ꜱᴇʀᴠɪᴄᴇ\n"
        f"📋 <b>ᴄᴏᴘʏ</b> → ᴛᴀᴘ ᴛʜᴇ ɴᴜᴍʙᴇʀ ʙᴜᴛᴛᴏɴ\n"
        f"🔍 <b>ꜱᴇᴀʀᴄʜ ᴏᴛᴘ</b> → ꜰɪɴᴅ ᴏᴛᴘꜱ ʙʏ ꜱᴜꜰꜰɪx\n"
        f"🔄 <b>ʀᴇꜰʀᴇꜱʜ</b> → 3 ɴᴇᴡ ɴᴜᴍʙᴇʀꜱ\n"
        f"📈 <b>ᴛʀᴀꜰꜰɪᴄ</b> → ᴛᴏᴘ ᴄᴏᴜɴᴛʀɪᴇꜱ\n"
        f"🔄 <b>ᴇxᴄʜᴀɴɢᴇ</b> → ᴇxᴄʜᴀɴɢᴇ ɴᴜᴍʙᴇʀꜱ\n"
        f"👤 <b>ᴘʀᴏꜰɪʟᴇ</b> → ʙᴀʟᴀɴᴄᴇ & ᴡɪᴛʜᴅʀᴀᴡ\n"
        f"🎁 <b>ʀᴇꜰᴇʀʀᴀʟ</b> → ʏᴏᴜʀ ʀᴇꜰᴇʀʀᴀʟ ʟɪɴᴋ\n\n"
        f"<b>ᴄᴏᴍᴍᴀɴᴅꜱ:</b>\n/start • /help • /number • /mybot • /support • /cancel • /pre"
    )
    await safe_edit(query, msg, reply_markup=InlineKeyboardMarkup([[btn_pri("🔙 ᴍᴀɪɴ ᴍᴇɴᴜ", callback_data="joined")]]))


async def support_menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if await is_maintenance_block(update, context):
        return
    if not await ensure_joined(update, context):
        return
    keyboard = [[btn_ok("📝 ᴄʀᴇᴀᴛᴇ ᴛɪᴄᴋᴇᴛ", callback_data="create_ticket")],
                [btn_pri("🔙 ᴍᴀɪɴ ᴍᴇɴᴜ", callback_data="joined")]]
    await safe_edit(query,
        "🎧 <b>ꜱᴜᴘᴘᴏʀᴛ ᴄᴇɴᴛᴇʀ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
        "ᴄʀᴇᴀᴛᴇ ᴀ ᴛɪᴄᴋᴇᴛ ᴛᴏ ɢᴇᴛ ʜᴇʟᴘ ꜰʀᴏᴍ ᴏᴜʀ ᴛᴇᴀᴍ.",
        reply_markup=InlineKeyboardMarkup(keyboard))


async def create_ticket_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if not await ensure_joined(update, context):
        return
    uid = query.from_user.id
    ticket_flow[uid] = {"step": "message", "message": "", "username": "", "photo": None}
    await safe_edit(query,
        "📝 <b>ᴄʀᴇᴀᴛᴇ ᴛɪᴄᴋᴇᴛ — ꜱᴛᴇᴘ 1/3</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
        "📩 ꜱᴇɴᴅ ᴜꜱ ʏᴏᴜʀ <b>ᴍᴇꜱꜱᴀɢᴇ</b>.\n\n"
        "❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.")


async def process_ticket_step(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    uid = update.effective_user.id
    if uid not in ticket_flow:
        return False
    flow = ticket_flow[uid]
    step = flow.get("step")
    text = (update.message.text or "").strip() if update.message.text else ""
    if text.lower() == "/cancel":
        ticket_flow.pop(uid, None)
        await update.message.reply_text("❌ ᴛɪᴄᴋᴇᴛ ᴄᴀɴᴄᴇʟʟᴇᴅ.", reply_markup=await get_main_reply_keyboard_async(uid))
        return True
    if step == "message":
        if not text:
            await update.message.reply_text("⚠️ ᴘʟᴇᴀꜱᴇ ꜱᴇɴᴅ ᴀ ᴛᴇxᴛ ᴍᴇꜱꜱᴀɢᴇ.")
            return True
        flow["message"] = text
        flow["step"] = "username"
        await update.message.reply_text(
            "🔤 <b>ᴄʀᴇᴀᴛᴇ ᴛɪᴄᴋᴇᴛ — ꜱᴛᴇᴘ 2/3</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
            "ᴇɴᴛᴇʀ ʏᴏᴜʀ <b>ᴜꜱᴇʀɴᴀᴍᴇ</b>\n\n"
            "❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.", parse_mode="HTML")
        return True
    if step == "username":
        flow["username"] = text or "N/A"
        flow["step"] = "photo"
        await update.message.reply_text(
            "📷 <b>ᴄʀᴇᴀᴛᴇ ᴛɪᴄᴋᴇᴛ — ꜱᴛᴇᴘ 3/3</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
            "ꜱᴇɴᴅ ᴀ <b>ᴘʜᴏᴛᴏ</b> (ᴏᴘᴛɪᴏɴᴀʟ) ᴏʀ ᴛʏᴘᴇ /skip.\n\n"
            "❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.", parse_mode="HTML")
        return True
    return False


async def finalize_ticket(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if uid not in ticket_flow:
        return
    flow = ticket_flow.pop(uid, None)
    if not flow:
        return
    user = update.effective_user
    token = await asyncio.to_thread(
        db_create_ticket, uid, flow.get("username", "N/A"),
        flow.get("message", ""), flow.get("photo")
    )
    await update.message.reply_text(
        f"✅ <b>ᴛɪᴄᴋᴇᴛ ᴄʀᴇᴀᴛᴇᴅ!</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🎫 <b>ᴛᴏᴋᴇɴ:</b> <code>{esc(token)}</code>\n"
        f"📩 ꜱᴜᴘᴘᴏʀᴛ ᴛᴇᴀᴍ ᴡɪʟʟ ʀᴇᴘʟʏ ꜱᴏᴏɴ.",
        parse_mode="HTML", reply_markup=await get_main_reply_keyboard_async(uid))
    note = (
        f"🎫 <b>ɴᴇᴡ ꜱᴜᴘᴘᴏʀᴛ ᴛɪᴄᴋᴇᴛ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🎫 <b>ᴛᴏᴋᴇɴ:</b> <code>{esc(token)}</code>\n"
        f"👤 <b>ᴜꜱᴇʀ:</b> {esc(user.first_name)} (ID: {user.id})\n"
        f"📛 <b>ᴜꜱᴇʀɴᴀᴍᴇ:</b> {esc(flow.get('username', 'N/A'))}\n"
        f"📝 <b>ᴍꜱɢ:</b> {esc(flow.get('message', ''))}\n"
        f"📷 <b>ᴘʜᴏᴛᴏ:</b> {'Yes' if flow.get('photo') else 'No'}")
    await notify_admin(note)


async def process_ticket_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    uid = update.effective_user.id
    if uid not in ticket_flow:
        return False
    flow = ticket_flow[uid]
    if flow.get("step") != "photo":
        return False
    if update.message.photo:
        flow["photo"] = update.message.photo[-1].file_id
    await finalize_ticket(update, context)
    return True


async def skip_photo_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id in clone_sessions:
        await clone_flow_handler(update, context)
        return
    uid = update.effective_user.id
    if uid in ticket_flow and ticket_flow[uid].get("step") == "photo":
        await finalize_ticket(update, context)
        return
    await update.message.reply_text("ℹ️ Nothing to skip.")


async def cancel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if uid in ticket_flow:
        ticket_flow.pop(uid, None)
        await update.message.reply_text("❌ ᴛɪᴄᴋᴇᴛ ᴄᴀɴᴄᴇʟʟᴇᴅ.", reply_markup=await get_main_reply_keyboard_async(uid))
        return
    if uid in clone_sessions:
        clone_sessions.pop(uid, None)
        await update.message.reply_text("❌ ᴄʟᴏɴᴇ ᴄᴀɴᴄᴇʟʟᴇᴅ.")
        return
    if uid in activation_waiting:
        activation_waiting.discard(uid)
        await update.message.reply_text("❌ ᴀᴄᴛɪᴠᴀᴛɪᴏɴ ᴄᴀɴᴄᴇʟʟᴇᴅ.")
        return
    if uid in pending_service_upload:
        pending_service_upload.pop(uid, None)
        upload_reward_waiting.pop(uid, None)
        await update.message.reply_text("❌ ᴜᴘʟᴏᴀᴅ ᴄᴀɴᴄᴇʟʟᴇᴅ.", reply_markup=await get_main_reply_keyboard_async(uid))
        return
    if uid in find_otp_waiting:
        find_otp_waiting.pop(uid, None)
        await update.message.reply_text("❌ ꜰɪɴᴅ ᴏᴛᴘ ᴄᴀɴᴄᴇʟʟᴇᴅ.", reply_markup=await get_main_reply_keyboard_async(uid))
        return
    if uid in user_search_state:
        user_search_state.pop(uid, None)
        await update.message.reply_text("❌ ꜱᴇᴀʀᴄʜ ᴄᴀɴᴄᴇʟʟᴇᴅ.", reply_markup=await get_main_reply_keyboard_async(uid))
        return
    if uid in bot_edit_state:
        bot_edit_state.pop(uid, None)
        await update.message.reply_text("❌ Edit cancelled.", reply_markup=await get_main_reply_keyboard_async(uid))
        return
    if uid in admin_clone_edit_state:
        admin_clone_edit_state.pop(uid, None)
        await update.message.reply_text("❌ Admin edit cancelled.", reply_markup=await get_main_reply_keyboard_async(uid))
        return
    if uid in fake_otp_state:
        fake_otp_state.pop(uid, None)
        await update.message.reply_text("❌ Fake OTP cancelled.", reply_markup=await get_main_reply_keyboard_async(uid))
        return
    if uid in user_manage_state:
        user_manage_state.pop(uid, None)
        await update.message.reply_text("❌ Cancelled.", reply_markup=await get_main_reply_keyboard_async(uid))
        return
    if uid in user_history_waiting:
        user_history_waiting.pop(uid, None)
        await update.message.reply_text("❌ Cancelled.", reply_markup=await get_main_reply_keyboard_async(uid))
        return
    if uid in exchange_worker_add_state:
        exchange_worker_add_state.pop(uid, None)
        await update.message.reply_text("❌ Cancelled.", reply_markup=await get_main_reply_keyboard_async(uid))
        return
    if uid in exchange_user_state:
        exchange_user_state.pop(uid, None)
        await update.message.reply_text("❌ Cancelled.", reply_markup=await get_main_reply_keyboard_async(uid))
        return
    if uid in wallet_set_state:
        wallet_set_state.pop(uid, None)
        await update.message.reply_text("❌ Cancelled.", reply_markup=await get_main_reply_keyboard_async(uid))
        return
    if uid in admin_rate_state:
        admin_rate_state.pop(uid, None)
        await update.message.reply_text("❌ Rate update cancelled.", reply_markup=await get_main_reply_keyboard_async(uid))
        return
    if upload_reward_waiting.get(uid):
        upload_reward_waiting.pop(uid, None)
        pending_service_upload.pop(uid, None)
        await update.message.reply_text("❌ Cancelled.", reply_markup=await get_main_reply_keyboard_async(uid))
        return
    await update.message.reply_text("ℹ️ Nothing to cancel.")


async def developer_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = (
        f"👨‍💻 <b>ᴅᴇᴠᴇʟᴏᴘᴇʀ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
        f"👤 <b>ɴᴀᴍᴇ:</b> {esc(DEV_NAME)}\n"
        f"🔗 <b>ᴛᴇʟᴇɢʀᴀᴍ:</b> <a href='{DEVELOPER_URL}'>{esc(DEVELOPER_URL)}</a>\n"
        f"🤖 <b>ʙᴏᴛ:</b> <a href='{BOT_URL}'>{esc(BOT_NAME)}</a>"
    )
    keyboard = [[btn_pri("🚀 ᴏᴘᴇɴ ᴅᴇᴠᴇʟᴏᴘᴇʀ", url=DEVELOPER_URL)],
                [btn_pri("🤖 ᴏᴘᴇɴ ʙᴏᴛ", url=BOT_URL)]]
    await update.message.reply_text(msg, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))


async def number_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await is_maintenance_block(update, context):
        return
    if not await ensure_joined(update, context):
        return
    await getnum_callback(update, context)


async def support_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await is_maintenance_block(update, context):
        return
    if not await ensure_joined(update, context):
        return
    keyboard = [[btn_ok("📝 ᴄʀᴇᴀᴛᴇ ᴛɪᴄᴋᴇᴛ", callback_data="create_ticket")]]
    await update.message.reply_text(
        "🎧 <b>ꜱᴜᴘᴘᴏʀᴛ ᴄᴇɴᴛᴇʀ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
        "ᴄʀᴇᴀᴛᴇ ᴀ ᴛɪᴄᴋᴇᴛ ᴛᴏ ɢᴇᴛ ʜᴇʟᴘ.",
        parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await is_maintenance_block(update, context):
        return
    if not await ensure_joined(update, context):
        return
    uid = update.effective_user.id
    msg = (
        f"📚 <b>ʜᴇʟᴘ — ᴄᴏᴍᴍᴀɴᴅꜱ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
        f"<b>ᴜꜱᴇʀ ᴄᴏᴍᴍᴀɴᴅꜱ:</b>\n"
        f"/start — ᴍᴀɪɴ ᴍᴇɴᴜ\n/number — ɢᴇᴛ ᴀ ɴᴜᴍʙᴇʀ\n"
        f"/mybot — ᴍᴀɴᴀɢᴇ ʏᴏᴜʀ ᴄʟᴏɴᴇ ʙᴏᴛ\n"
        f"/support — ᴄʀᴇᴀᴛᴇ ᴀ ᴛɪᴄᴋᴇᴛ\n/developer — ᴅᴇᴠᴇʟᴏᴘᴇʀ ɪɴꜰᴏ\n"
        f"/traffic — ᴛᴏᴘ ᴄᴏᴜɴᴛʀɪᴇꜱ\n/pre <range> — ɢᴇᴛ ʀᴀɴɢᴇ ɴᴜᴍʙᴇʀꜱ\n"
        f"/help — ᴛʜɪꜱ ᴍᴇꜱꜱᴀɢᴇ\n/cancel — ᴄᴀɴᴄᴇʟ\n\n"
        f"<b>ᴀᴅᴍɪɴ ᴄᴏᴍᴍᴀɴᴅꜱ:</b>\n"
        f"/admin — ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ\n/stats — ʙᴏᴛ ꜱᴛᴀᴛꜱ\n"
        f"/broadcast — ʙʀᴏᴀᴅᴄᴀꜱᴛ\n"
        f"/clones — ᴀʟʟ ᴄʟᴏɴᴇ ʙᴏᴛꜱ\n"
        f"/ticket — ᴛɪᴄᴋᴇᴛꜱ\n/chatids — ᴜꜱᴇʀʙᴏᴛ ᴄʜᴀᴛꜱ\n"
        f"/ubdebug — ᴜꜱᴇʀʙᴏᴛ ᴅᴇʙᴜɢ\n"
        f"/remove — ʀᴇᴍᴏᴠᴇ ɴᴜᴍʙᴇʀꜱ\n/remove_local — ᴄʟᴇᴀʀ ᴀʟʟ ɴᴜᴍʙᴇʀꜱ\n"
        f"/cleanup — ʀᴇᴍᴏᴠᴇ ᴏᴛᴘ'ᴅ ɴᴜᴍʙᴇʀꜱ\n/log — ᴀʟᴇʀᴛꜱ\n"
        f"/fwdstatus — ꜰᴏʀᴡᴀʀᴅᴇʀ ꜱᴛᴀᴛᴜꜱ\n"
        f"/clearlog — ᴄʟᴇᴀʀ ᴅᴇʙᴜɢ ʟᴏɢ"
    )
    await update.message.reply_text(msg, parse_mode="HTML", reply_markup=await get_main_reply_keyboard_async(uid))


async def traffic_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await is_maintenance_block(update, context):
        return
    if not await ensure_joined(update, context):
        return
    await send_traffic_view(update, context, admin_mode=False)


async def mybot_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    cid, clone = find_user_clone(uid)
    if not cid or not clone:
        await update.message.reply_text(
            "❌ <b>You don't have a clone bot yet.</b>\n\n"
            "Use ⚡ ᴄʟᴏɴᴇ ʙᴏᴛ to create your own OTP bot.",
            parse_mode="HTML",
            reply_markup=await get_main_reply_keyboard_async(uid)
        )
        return
    await show_bot_edit_menu(update, context, cid, clone)


async def show_bot_edit_menu(update, context, cid, clone):
    bot_username = clone.get("bot_username", "N/A")
    otp_group = clone.get("otp_group", "N/A")
    channel = clone.get("channel") or "None"
    support = clone.get("support_group") or "None"
    admin_id = clone.get("admin_id", "N/A")
    text = (
        f"🤖 <b>Your Clone Bot</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🤖 Bot: @{esc(bot_username)}\n"
        f"📥 OTP Group: {esc(otp_group)}\n"
        f"📢 Channel: {esc(channel)}\n"
        f"🎧 Support: {esc(support)}\n"
        f"👤 Admin ID: <code>{admin_id}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"👇 <b>Choose what to edit:</b>"
    )
    kb = [
        [btn_pri("🔑 Edit Token", callback_data=f"bedit:token:{cid}")],
        [btn_pri("📥 Edit OTP Group", callback_data=f"bedit:otp_group:{cid}")],
        [btn_pri("📢 Edit Channel", callback_data=f"bedit:channel:{cid}")],
        [btn_pri("🎧 Edit Support", callback_data=f"bedit:support:{cid}")],
        [btn_pri("👤 Edit Admin ID", callback_data=f"bedit:admin_id:{cid}")],
        [btn_ok("🔄 Restart Bot", callback_data=f"bedit:restart:{cid}")],
        [btn_bad("🗑 Delete Bot", callback_data=f"bedit:delete:{cid}")],
    ]
    if update.callback_query:
        await safe_edit(update.callback_query, text, reply_markup=InlineKeyboardMarkup(kb))
    elif update.message:
        await update.message.reply_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(kb))


async def bot_edit_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    parts = q.data.split(":")
    if len(parts) < 3:
        return
    field = parts[1]
    cid = parts[2]
    clones = load_json(CLONES_FILE, {})
    clone = clones.get(cid)
    if not clone or clone.get("owner_id") != uid:
        await safe_edit(q, "❌ Not found.")
        return

    if field == "token":
        bot_edit_state[uid] = {"step": "edit_token", "clone_id": cid}
        await safe_edit(q, "🔑 <b>Send new bot token.</b>\n\n❌ /cancel to abort.", reply_markup=InlineKeyboardMarkup([[btn_bad("❌ Cancel", callback_data=f"bedit:token_cancel:{cid}")]]))
    elif field == "otp_group":
        bot_edit_state[uid] = {"step": "edit_otp_group", "clone_id": cid}
        await safe_edit(q, "📥 <b>Send new OTP group username or link.</b>\n\n❌ /cancel to abort.")
    elif field == "channel":
        bot_edit_state[uid] = {"step": "edit_channel", "clone_id": cid}
        await safe_edit(q, "📢 <b>Send channel username/link or /skip to remove.</b>\n\n❌ /cancel to abort.")
    elif field == "support":
        bot_edit_state[uid] = {"step": "edit_support", "clone_id": cid}
        await safe_edit(q, "🎧 <b>Send support group username/link or /skip to remove.</b>\n\n❌ /cancel to abort.")
    elif field == "admin_id":
        bot_edit_state[uid] = {"step": "edit_admin_id", "clone_id": cid}
        await safe_edit(q, "👤 <b>Send new admin user ID.</b>\n\n❌ /cancel to abort.")
    elif field == "restart":
        await safe_edit(q, "🔄 <b>Restarting bot in 3s...</b>")
        asyncio.create_task(scheduled_restart(cid, 3))
    elif field == "delete":
        kb = [
            [btn_bad("✅ Yes, delete", callback_data=f"bedit:delete_confirm:{cid}")],
            [btn_pri("🔙 Cancel", callback_data=f"bedit:cancel:{cid}")],
        ]
        await safe_edit(q, "⚠️ <b>Delete your clone bot?</b>\n\nThis action cannot be undone.", reply_markup=InlineKeyboardMarkup(kb))
    elif field == "delete_confirm":
        await delete_clone_bot(cid)
        bot_edit_state.pop(uid, None)
        await safe_edit(q, "✅ <b>Bot deleted.</b>")
    elif field == "cancel":
        bot_edit_state.pop(uid, None)
        await show_bot_edit_menu(update, context, cid, clone)
    elif field == "token_cancel":
        bot_edit_state.pop(uid, None)
        await show_bot_edit_menu(update, context, cid, clone)


async def process_bot_edit_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    uid = update.effective_user.id
    if uid not in bot_edit_state:
        return False
    state = bot_edit_state[uid]
    step = state.get("step")
    cid = state.get("clone_id")
    text = (update.message.text or "").strip()
    if text.lower() == "/cancel":
        bot_edit_state.pop(uid, None)
        await update.message.reply_text("❌ Edit cancelled.", reply_markup=await get_main_reply_keyboard_async(uid))
        return True

    clones = load_json(CLONES_FILE, {})
    clone = clones.get(cid)
    if not clone:
        bot_edit_state.pop(uid, None)
        await update.message.reply_text("❌ Bot not found.")
        return True

    if step == "edit_token":
        if not re.match(r"^\d{6,}:[A-Za-z0-9_\-]{30,}$", text):
            await update.message.reply_text("❌ Invalid token format.")
            return True
        if text == BOT_TOKEN.strip():
            await update.message.reply_text("❌ Cannot use main bot token.")
            return True
        for cid2, c2 in clones.items():
            if cid2 != cid and c2.get("bot_token", "").strip() == text:
                await update.message.reply_text("❌ Token already used by another bot.")
                return True
        await update.message.reply_text("🔍 Validating...")
        info = await validate_bot_token(text)
        if not info:
            await update.message.reply_text("❌ Invalid token (rejected by Telegram).")
            return True
        clone["bot_token"] = text
        clone["bot_username"] = info.get("username", "")
        clones[cid] = clone
        save_json(CLONES_FILE, clones)
        bot_edit_state.pop(uid, None)
        await update.message.reply_text(f"✅ Token updated → @{info.get('username','')}\n🔄 Restarting bot in 3s...")
        asyncio.create_task(scheduled_restart(cid, 3))
        return True

    if step == "edit_otp_group":
        val = text
        if val.startswith("http") or "t.me/" in val:
            u = extract_username(val)
            if not u:
                await update.message.reply_text("❌ Invalid.")
                return True
            val = "@" + u
        elif not val.startswith("@"):
            val = "@" + val
        clone["otp_group"] = val
        clones[cid] = clone
        save_json(CLONES_FILE, clones)
        bot_edit_state.pop(uid, None)
        await update.message.reply_text(f"✅ OTP Group: {val}\n🔄 Restarting bot in 3s...")
        asyncio.create_task(scheduled_restart(cid, 3))
        return True

    if step == "edit_channel":
        if text.lower() == "/skip":
            val = None
        else:
            val = text
            if val.startswith("http") or "t.me/" in val:
                u = extract_username(val)
                val = "@" + u if u else None
            elif not val.startswith("@"):
                val = "@" + val
        clone["channel"] = val
        clones[cid] = clone
        save_json(CLONES_FILE, clones)
        bot_edit_state.pop(uid, None)
        await update.message.reply_text(f"✅ Channel: {val or 'removed'}\n🔄 Restarting bot in 3s...")
        asyncio.create_task(scheduled_restart(cid, 3))
        return True

    if step == "edit_support":
        if text.lower() == "/skip":
            val = None
        else:
            val = text
            if val.startswith("http") or "t.me/" in val:
                u = extract_username(val)
                val = "@" + u if u else None
            elif not val.startswith("@"):
                val = "@" + val
        clone["support_group"] = val
        clones[cid] = clone
        save_json(CLONES_FILE, clones)
        bot_edit_state.pop(uid, None)
        await update.message.reply_text(f"✅ Support: {val or 'removed'}\n🔄 Restarting bot in 3s...")
        asyncio.create_task(scheduled_restart(cid, 3))
        return True

    if step == "edit_admin_id":
        if not text.isdigit():
            await update.message.reply_text("❌ Must be number.")
            return True
        clone["admin_id"] = int(text)
        clones[cid] = clone
        save_json(CLONES_FILE, clones)
        bot_edit_state.pop(uid, None)
        await update.message.reply_text(f"✅ Admin ID: {text}\n🔄 Restarting bot in 3s...")
        asyncio.create_task(scheduled_restart(cid, 3))
        return True

    return False


async def validate_bot_token(token: str):
    try:
        r = await asyncio.to_thread(requests.get, f"https://api.telegram.org/bot{token}/getMe", timeout=15)
        if r.status_code != 200:
            return None
        d = r.json()
        return d.get("result") if d.get("ok") else None
    except Exception:
        return None


async def admin_clones_list_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    clones = load_json(CLONES_FILE, {})
    if not clones:
        await safe_edit(q, "❌ No clone bots yet.",
                        reply_markup=InlineKeyboardMarkup([[btn_pri("🔙 ADMIN", callback_data="admin_back")]]))
        return
    kb = []
    for cid, c in clones.items():
        uname = c.get("bot_username", "?")
        owner = c.get("owner_id", "?")
        feats = get_clone_features(c)
        active = "🟢" if feats.get("services_active", True) else "🔴"
        kb.append([btn_pri(f"{active} @{uname} (owner {owner})", callback_data=f"admin_clone_view:{cid}")])
    kb.append([btn_pri("🔙 ADMIN", callback_data="admin_back")])
    await safe_edit(q, f"🤖 <b>ᴀʟʟ ᴄʟᴏɴᴇ ʙᴏᴛꜱ</b>\n\nᴄᴏᴜɴᴛ: <code>{len(clones)}</code>",
                    reply_markup=InlineKeyboardMarkup(kb))


async def admin_clone_view_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    cid = q.data.split(":", 1)[1]
    clones = load_json(CLONES_FILE, {})
    clone = clones.get(cid)
    if not clone:
        await safe_edit(q, "❌ Not found.")
        return
    feats = get_clone_features(clone)
    text = (
        f"🤖 <b>{esc(clone.get('bot_username', '?'))}</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 Owner: <code>{clone.get('owner_id', '?')}</code>\n"
        f"👤 Admin ID: <code>{clone.get('admin_id', '?')}</code>\n"
        f"📥 OTP Group: {esc(clone.get('otp_group', 'N/A'))}\n"
        f"📢 Channel: {esc(clone.get('channel') or 'None')}\n"
        f"🎧 Support: {esc(clone.get('support_group') or 'None')}\n\n"
        f"<b>Features:</b>\n"
        f"  • Services: {'🟢' if feats['services_active'] else '🔴'}\n"
        f"  • Clone Btn: {'🟢' if feats['show_clone_btn'] else '🔴'}\n"
        f"  • Traffic: {'🟢' if feats['traffic_visible'] else '🔴'}\n"
        f"  • Support: {'🟢' if feats['support_visible'] else '🔴'}\n"
        f"  • Search OTP: {'🟢' if feats['search_otp'] else '🔴'}\n"
    )
    kb = [
        [btn_pri("📥 OTP Group", callback_data=f"admin_clone_edit:otp_group:{cid}"),
         btn_pri("📢 Channel", callback_data=f"admin_clone_edit:channel:{cid}")],
        [btn_pri("🎧 Support", callback_data=f"admin_clone_edit:support:{cid}"),
         btn_pri("👤 Admin ID", callback_data=f"admin_clone_edit:admin_id:{cid}")],
        [btn_ok(f"Services: {'ON' if feats['services_active'] else 'OFF'}", callback_data=f"admin_clone_toggle:services_active:{cid}")],
        [btn_ok(f"CloneBtn: {'ON' if feats['show_clone_btn'] else 'OFF'}", callback_data=f"admin_clone_toggle:show_clone_btn:{cid}")],
        [btn_ok(f"Traffic: {'ON' if feats['traffic_visible'] else 'OFF'}", callback_data=f"admin_clone_toggle:traffic_visible:{cid}")],
        [btn_ok(f"Support: {'ON' if feats['support_visible'] else 'OFF'}", callback_data=f"admin_clone_toggle:support_visible:{cid}")],
        [btn_ok(f"SearchOTP: {'ON' if feats['search_otp'] else 'OFF'}", callback_data=f"admin_clone_toggle:search_otp:{cid}")],
        [btn_bad("🗑 Delete Bot", callback_data=f"admin_clone_delete:{cid}")],
        [btn_pri("🔙 Back", callback_data="admin_clones_list")],
    ]
    await safe_edit(q, text, reply_markup=InlineKeyboardMarkup(kb))


async def admin_clone_edit_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    parts = q.data.split(":")
    field = parts[1]
    cid = parts[2]
    clones = load_json(CLONES_FILE, {})
    if cid not in clones:
        await safe_edit(q, "❌ Not found.")
        return
    admin_clone_edit_state[ADMIN_USER_ID] = {"step": field, "clone_id": cid}
    prompts = {
        "otp_group": "📥 Send new OTP group username/link.",
        "channel": "📢 Send channel username/link or /skip to remove.",
        "support": "🎧 Send support group username/link or /skip to remove.",
        "admin_id": "👤 Send new admin user ID.",
    }
    await safe_edit(q, prompts.get(field, "Send value.") + "\n\n❌ /cancel to abort.",
                    reply_markup=InlineKeyboardMarkup([[btn_pri("🔙 Back", callback_data=f"admin_clone_view:{cid}")]]))


async def admin_clone_toggle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    parts = q.data.split(":")
    feat = parts[1]
    cid = parts[2]
    clones = load_json(CLONES_FILE, {})
    clone = clones.get(cid)
    if not clone:
        await safe_edit(q, "❌ Not found.")
        return
    feats = get_clone_features(clone)
    feats[feat] = not feats.get(feat, True)
    clone["features"] = feats
    clones[cid] = clone
    save_json(CLONES_FILE, clones)
    asyncio.create_task(scheduled_restart(cid, 3))
    await admin_clone_view_callback(update, context)


async def admin_clone_delete_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    cid = q.data.split(":", 1)[1]
    await delete_clone_bot(cid)
    await safe_edit(q, "✅ Bot deleted.",
                    reply_markup=InlineKeyboardMarkup([[btn_pri("🔙 Back", callback_data="admin_clones_list")]]))


async def process_admin_clone_edit_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    uid = update.effective_user.id
    if uid != ADMIN_USER_ID:
        return False
    if uid not in admin_clone_edit_state:
        return False
    state = admin_clone_edit_state[uid]
    step = state["step"]
    cid = state["clone_id"]
    text = (update.message.text or "").strip()
    if text.lower() == "/cancel":
        admin_clone_edit_state.pop(uid, None)
        await update.message.reply_text("❌ Cancelled.")
        return True
    clones = load_json(CLONES_FILE, {})
    clone = clones.get(cid)
    if not clone:
        admin_clone_edit_state.pop(uid, None)
        await update.message.reply_text("❌ Not found.")
        return True
    if step == "otp_group":
        val = text
        if val.startswith("http") or "t.me/" in val:
            u = extract_username(val)
            if not u:
                await update.message.reply_text("❌ Invalid.")
                return True
            val = "@" + u
        elif not val.startswith("@"):
            val = "@" + val
        clone["otp_group"] = val
    elif step in ("channel", "support"):
        if text.lower() == "/skip":
            val = None
        else:
            val = text
            if val.startswith("http") or "t.me/" in val:
                u = extract_username(val)
                val = "@" + u if u else None
            elif not val.startswith("@"):
                val = "@" + val
        if step == "channel":
            clone["channel"] = val
        else:
            clone["support_group"] = val
    elif step == "admin_id":
        if not text.isdigit():
            await update.message.reply_text("❌ Must be number.")
            return True
        clone["admin_id"] = int(text)
    clones[cid] = clone
    save_json(CLONES_FILE, clones)
    admin_clone_edit_state.pop(uid, None)
    await update.message.reply_text("✅ Saved. Restarting bot in 3s...")
    asyncio.create_task(scheduled_restart(cid, 3))
    return True


async def admin_ticket_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_USER_ID:
        return
    keyboard = [
        [btn_pri("📋 ᴀʟʟ", callback_data="admin_tickets_all"),
         btn_pri("📬 ᴏᴘᴇɴ", callback_data="admin_tickets_open")],
        [btn_ok("✅ ʀᴇᴘʟɪᴇᴅ", callback_data="admin_tickets_replied"),
         btn_bad("🔒 ᴄʟᴏꜱᴇᴅ", callback_data="admin_tickets_closed")],
    ]
    await update.message.reply_text("🎫 <b>ᴛɪᴄᴋᴇᴛ ᴍᴀɴᴀɢᴇᴍᴇɴᴛ</b>", parse_mode="HTML",
                                    reply_markup=InlineKeyboardMarkup(keyboard))


async def admin_tickets_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    action = query.data
    status = None
    if action == "admin_tickets_open":
        status = "open"
    elif action == "admin_tickets_replied":
        status = "replied"
    elif action == "admin_tickets_closed":
        status = "closed"
    tickets = await asyncio.to_thread(db_get_tickets, status)
    if not tickets:
        await safe_edit(query, "❌ ɴᴏ ᴛɪᴄᴋᴇᴛꜱ.")
        return
    keyboard = []
    for ticket in tickets:
        keyboard.append([btn_pri(f"🎫 {ticket[1]} - {ticket[3]}", callback_data=f"view_ticket:{ticket[1]}")])
    keyboard.append([btn_pri("🔙 ʙᴀᴄᴋ", callback_data="admin_tickets_menu")])
    await safe_edit(query, "🎫 <b>ꜱᴇʟᴇᴄᴛ ᴀ ᴛɪᴄᴋᴇᴛ:</b>", reply_markup=InlineKeyboardMarkup(keyboard))


async def view_ticket_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    token = query.data.split(":")[1]
    ticket = await asyncio.to_thread(db_get_ticket_by_token, token)
    if not ticket:
        await safe_edit(query, "❌ ɴᴏᴛ ꜰᴏᴜɴᴅ.")
        return
    keyboard = [
        [btn_ok("✅ ʀᴇᴘʟɪᴇᴅ", callback_data=f"ticket_status:replied:{token}"),
         btn_bad("🔒 ᴄʟᴏꜱᴇ", callback_data=f"ticket_status:closed:{token}")],
        [btn_pri("💬 ʀᴇᴘʟʏ", callback_data=f"reply_ticket:{token}")],
        [btn_pri("🔙 ʙᴀᴄᴋ", callback_data="admin_tickets_menu")],
    ]
    msg = (
        f"🎫 <b>ᴛɪᴄᴋᴇᴛ ᴅᴇᴛᴀɪʟꜱ</b>\n\n"
        f"🎫 <b>ᴛᴏᴋᴇɴ:</b> <code>{esc(token)}</code>\n"
        f"👤 <b>ᴜꜱᴇʀ:</b> <code>{ticket[2]}</code>\n"
        f"📛 <b>ᴜꜱᴇʀɴᴀᴍᴇ:</b> {esc(ticket[3])}\n"
        f"📝 <b>ᴍꜱɢ:</b> {esc(ticket[4])}\n"
        f"📅 <b>ꜱᴛᴀᴛᴜꜱ:</b> {esc(ticket[6])}"
    )
    if ticket[5]:
        try:
            await get_bot().send_photo(chat_id=query.from_user.id, photo=ticket[5],
                                       caption=msg, parse_mode="HTML",
                                       reply_markup=InlineKeyboardMarkup(keyboard))
            try:
                await query.message.delete()
            except Exception:
                pass
            return
        except Exception:
            pass
    await safe_edit(query, msg, reply_markup=InlineKeyboardMarkup(keyboard))


async def ticket_status_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    parts = query.data.split(":")
    await asyncio.to_thread(db_update_ticket_status, parts[2], parts[1])
    await safe_edit(query, f"✅ ᴛɪᴄᴋᴇᴛ ᴍᴀʀᴋᴇᴅ ᴀꜱ {parts[1]}.")


async def reply_ticket_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    token = query.data.split(":")[1]
    ticket = await asyncio.to_thread(db_get_ticket_by_token, token)
    if not ticket:
        return
    admin_reply_waiting[query.from_user.id] = {"ticket_token": token, "user_id": ticket[2]}
    await safe_edit(query, f"📝 <b>ʀᴇᴘʟʏ ᴛᴏ {esc(token)}</b>\n\nꜱᴇɴᴅ ʏᴏᴜʀ ᴍᴇꜱꜱᴀɢᴇ.")


async def process_admin_ticket_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    rd = admin_reply_waiting.pop(update.effective_user.id)
    try:
        await get_bot().send_message(chat_id=rd["user_id"],
                                     text=f"📬 <b>ꜱᴜᴘᴘᴏʀᴛ ʀᴇᴘʟʏ</b>\n\n{esc(update.message.text)}",
                                     parse_mode="HTML")
        await asyncio.to_thread(db_update_ticket_status, rd["ticket_token"], "replied")
        await update.message.reply_text("✅ ꜱᴇɴᴛ.")
    except Exception as e:
        await update.message.reply_text(f"❌ ꜰᴀɪʟᴇᴅ: {e}")


def _build_traffic_text():
    traffic = db_get_traffic_by_country()
    traffic = {k: v for k, v in traffic.items() if k and k != "XX" and v > 0}
    if not traffic:
        return None
    sorted_items = sorted(traffic.items(), key=lambda x: x[1], reverse=True)
    if len(sorted_items) > 1 and sorted_items[0][1] >= sorted_items[1][1] * 3:
        sorted_items = sorted_items[:1]
    text = "📈 <b>ᴛʀᴀꜰꜰɪᴄ ʜᴏᴛꜱᴘᴏᴛꜱ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
    for idx, (cc, count) in enumerate(sorted_items[:10]):
        flag = get_flag_emoji(cc)
        cname = get_country_name(cc)
        if idx == 0:
            ball = "🟢"
        elif idx == 1:
            ball = "🟡"
        else:
            ball = "🔴"
        text += f"{ball} {flag} <b>{esc(cname)}</b> — <code>{count}</code>\n"
    text += f"\n━━━━━━━━━━━━━━━━━━━━\n💠 ᴛᴏᴛᴀʟ ᴄᴏᴜɴᴛʀɪᴇꜱ: <code>{len(traffic)}</code>"
    return text


async def send_traffic_view(update, context, admin_mode=False):
    try:
        text = await asyncio.to_thread(_build_traffic_text)
        if not text:
            text = "📈 <b>ᴛʀᴀꜰꜰɪᴄ ʜᴏᴛꜱᴘᴏᴛꜱ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n<i>ɴᴏ ᴛʀᴀꜰꜰɪᴄ ʏᴇᴛ.</i>"
        if admin_mode:
            kb = InlineKeyboardMarkup([
                [btn_pri("🔄 ʀᴇꜰʀᴇꜱʜ", callback_data="admin_traffic")],
                [btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")]
            ])
        else:
            kb = InlineKeyboardMarkup([[btn_pri("🔙 ᴍᴀɪɴ ᴍᴇɴᴜ", callback_data="joined")]])
        if update.callback_query:
            await safe_edit(update.callback_query, text, reply_markup=kb)
        elif update.message:
            await update.message.reply_text(text, parse_mode="HTML", reply_markup=kb)
    except Exception as e:
        logger.error(f"send_traffic_view error: {e}")


async def admin_traffic_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    await send_traffic_view(update, context, admin_mode=True)


async def admin_stats_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    countries = await asyncio.to_thread(db_get_countries_with_counts)
    users_count = await asyncio.to_thread(db_get_user_count)
    otps_count = await asyncio.to_thread(db_get_otp_count)
    tickets = await asyncio.to_thread(db_get_tickets, "open")
    fwd_count = api_status.get("forwarder_total_otps", 0)
    dup_skip = api_status.get("duplicate_otps_skipped", 0)
    clone_dup = api_status.get("clone_otp_dedup_skipped", 0)
    clones_count = len(load_json(CLONES_FILE, {}))
    exch_count = len(await asyncio.to_thread(db_get_exchange_workers))
    pending_wd = len(db_get_pending_withdrawals())
    msg = (
        f"📊 <b>ꜱᴛᴀᴛɪꜱᴛɪᴄꜱ</b>\n\n"
        f"👥 ᴜꜱᴇʀꜱ: <code>{users_count}</code>\n"
        f"📞 ɴᴜᴍʙᴇʀꜱ: <code>{sum(countries.values())}</code>\n"
        f"🔑 ᴏᴛᴘꜱ: <code>{otps_count}</code>\n"
        f"🎫 ᴛɪᴄᴋᴇᴛꜱ: <code>{len(tickets)}</code>\n"
        f"🤖 ᴄʟᴏɴᴇ ʙᴏᴛꜱ: <code>{clones_count}</code>\n"
        f"🎛 ᴇxᴄʜᴀɴɢᴇ ᴡᴏʀᴋᴇʀꜱ: <code>{exch_count}</code>\n"
        f"💳 ᴘᴇɴᴅɪɴɢ ᴡɪᴛʜᴅʀᴀᴡᴀʟꜱ: <code>{pending_wd}</code>\n"
        f"🔀 ꜰᴏʀᴡᴀʀᴅᴇʀ ᴏᴛᴘꜱ: <code>{fwd_count}</code>\n"
        f"⏭ ᴅᴜᴘʟɪᴄᴀᴛᴇꜱ ꜱᴋɪᴘᴘᴇᴅ: <code>{dup_skip}</code>\n"
        f"⏭ ᴄʟᴏɴᴇ ᴅᴜᴘ ꜱᴋɪᴘ: <code>{clone_dup}</code>\n\n"
        f"👤 ᴜꜱᴇʀʙᴏᴛ ᴀʟʟ: <code>{api_status.get('userbot_total_all', 0)}</code>\n"
        f"👤 ᴜꜱᴇʀʙᴏᴛ ᴡᴀᴛᴄʜ: <code>{api_status.get('userbot_total_seen', 0)}</code>\n"
        f"⏭ ꜱᴋɪᴘᴘᴇᴅ: <code>{api_status.get('userbot_total_skipped', 0)}</code>\n"
        f"✅ ᴜꜱᴇʀʙᴏᴛ ᴏᴛᴘꜱ: <code>{api_status.get('userbot_total_otps', 0)}</code>\n"
        f"📥 ǫᴜᴇᴜᴇ: <code>{api_status.get('userbot_queue_size', 0)}</code>\n"
        f"🔀 ꜰᴡᴅ ǫᴜᴇᴜᴇ: <code>{forwarder_queue.qsize()}</code>\n"
        f"🔌 ꜱᴛᴀᴛᴜꜱ: <code>{esc(api_status.get('userbot_status', 'unknown'))}</code>"
    )
    await safe_edit(query, msg, reply_markup=InlineKeyboardMarkup([[btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")]]))


async def admin_broadcast_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    broadcast_waiting[query.from_user.id] = True
    await safe_edit(query, "📢 ꜱᴇɴᴅ ᴛʜᴇ ᴍᴇꜱꜱᴀɢᴇ ᴛᴏ ʙʀᴏᴀᴅᴄᴀꜱᴛ.")


async def admin_session_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    activated = is_bot_activated()
    session = get_saved_session()
    masked = f"{session[:12]}...{session[-8:]}" if session and len(session) > 25 else "(not set)"
    status_text = "🟢 <b>ACTIVE</b>" if activated else "🔴 <b>INACTIVE</b>"
    text = (
        f"🔐 <b>ꜱᴇꜱꜱɪᴏɴ ᴍᴀɴᴀɢᴇʀ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🔌 <b>ꜱᴛᴀᴛᴜꜱ:</b> {status_text}\n"
        f"🔑 <b>ᴛᴏᴋᴇɴ:</b> <code>{esc(masked)}</code>\n"
        f"👤 <b>ᴜꜱᴇʀʙᴏᴛ:</b> <code>{esc(api_status.get('userbot_username', 'N/A'))}</code>\n"
        f"📡 <b>ᴜʙ ꜱᴛᴀᴛᴜꜱ:</b> <code>{esc(api_status.get('userbot_status', 'unknown'))}</code>"
    )
    keyboard = [[btn_ok("🔐 ꜱᴇᴛ ɴᴇᴡ ꜱᴇꜱꜱɪᴏɴ", callback_data="admin_session_set")]]
    if activated:
        keyboard.append([btn_bad("🔄 ʀᴇꜱᴛᴀʀᴛ ᴜꜱᴇʀʙᴏᴛ", callback_data="admin_session_restart")])
        keyboard.append([btn_bad("🗑 ᴄʟᴇᴀʀ ꜱᴇꜱꜱɪᴏɴ", callback_data="admin_session_clear")])
    keyboard.append([btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")])
    await safe_edit(query, text, reply_markup=InlineKeyboardMarkup(keyboard))


async def admin_session_set_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    activation_waiting.add(query.from_user.id)
    await safe_edit(query,
        "🔐 <b>ꜱᴇᴛ ɴᴇᴡ ꜱᴇꜱꜱɪᴏɴ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
        "📝 ꜱᴇɴᴅ ʏᴏᴜʀ <b>ᴛᴇʟᴇᴛʜᴏɴ ꜱᴛʀɪɴɢ ꜱᴇꜱꜱɪᴏɴ</b>.\n\n"
        "❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.",
        reply_markup=InlineKeyboardMarkup([[btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="admin_session_cancel_set")]]))


async def admin_session_cancel_set_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    activation_waiting.discard(query.from_user.id)
    await admin_session_callback(update, context)


async def admin_session_clear_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    clear_session()
    api_status["userbot_status"] = "not_activated"
    api_status["userbot_username"] = ""
    api_status["userbot_error"] = ""
    try:
        client = userbot_client_holder.get("client")
        if client:
            try:
                await client.disconnect()
            except Exception:
                pass
        task = userbot_client_holder.get("task")
        if task and not task.done():
            task.cancel()
    except Exception:
        pass
    await query.answer("Session cleared", show_alert=True)
    await admin_session_callback(update, context)


async def admin_session_restart_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer("Restarting userbot...", show_alert=False)
    if query.from_user.id != ADMIN_USER_ID:
        return
    session = get_saved_session()
    if not session:
        await query.answer("No session set", show_alert=True)
        return
    asyncio.create_task(restart_userbot(session))
    await admin_session_callback(update, context)


async def admin_tickets_menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    keyboard = [
        [btn_pri("📋 ᴀʟʟ", callback_data="admin_tickets_all"), btn_pri("📬 ᴏᴘᴇɴ", callback_data="admin_tickets_open")],
        [btn_ok("✅ ʀᴇᴘʟɪᴇᴅ", callback_data="admin_tickets_replied"), btn_bad("🔒 ᴄʟᴏꜱᴇᴅ", callback_data="admin_tickets_closed")],
        [btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")],
    ]
    await safe_edit(query, "🎫 <b>ᴛɪᴄᴋᴇᴛꜱ</b>", reply_markup=InlineKeyboardMarkup(keyboard))


async def admin_user_history_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    user_history_waiting[ADMIN_USER_ID] = True
    await safe_edit(q,
        "👤 <b>ᴜꜱᴇʀ ʜɪꜱᴛᴏʀʏ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
        "📝 ꜱᴇɴᴅ ᴛʜᴇ <b>ᴜꜱᴇʀ ɪᴅ</b> ᴛᴏ ᴄʜᴇᴄᴋ ʜɪꜱᴛᴏʀʏ.\n\n"
        "❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.",
        reply_markup=InlineKeyboardMarkup([[btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="admin_back")]]))


async def process_user_history_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    uid = update.effective_user.id
    if uid != ADMIN_USER_ID:
        return False
    if not user_history_waiting.get(uid):
        return False
    text = (update.message.text or "").strip()
    if text.lower() == "/cancel":
        user_history_waiting.pop(uid, None)
        await update.message.reply_text("❌ Cancelled.", reply_markup=get_main_reply_keyboard())
        return True
    if not text.isdigit():
        await update.message.reply_text("❌ ᴜꜱᴇʀ ɪᴅ ᴍᴜꜱᴛ ʙᴇ ɴᴜᴍʙᴇʀ.")
        return True
    target_id = int(text)
    user_history_waiting.pop(uid, None)
    data = await asyncio.to_thread(db_get_user_history, target_id)
    users = load_users()
    user = users.get(str(target_id), {})
    if not user:
        await update.message.reply_text(
            f"❌ ᴜꜱᴇʀ <code>{target_id}</code> ɴᴏᴛ ꜰᴏᴜɴᴅ.",
            parse_mode="HTML",
            reply_markup=get_main_reply_keyboard()
        )
        return True
    bal_pkr = float(user.get("balance_pkr", 0.0))
    cur = user.get("currency") or DEFAULT_CURRENCY
    bal_display = format_amount(bal_pkr, cur)
    text_out = (
        f"👤 <b>ᴜꜱᴇʀ ʜɪꜱᴛᴏʀʏ</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🆔 <b>ɪᴅ:</b> <code>{target_id}</code>\n"
        f"📛 <b>ɴᴀᴍᴇ:</b> {esc(user.get('first_name', 'N/A'))}\n"
        f"🔗 <b>ᴜꜱᴇʀɴᴀᴍᴇ:</b> @{esc(user.get('username', 'N/A'))}\n"
        f"🚫 <b>ʙʟᴏᴄᴋᴇᴅ:</b> {'Yes' if user.get('blocked') else 'No'}\n"
        f"💱 <b>ᴄᴜʀʀᴇɴᴄʏ:</b> {esc(cur)}\n"
        f"💰 <b>ʙᴀʟᴀɴᴄᴇ:</b> <code>{esc(bal_display)}</code>\n"
        f"🔑 <b>ᴛᴏᴛᴀʟ ᴏᴛᴘꜱ ʀᴇᴄᴇɪᴠᴇᴅ:</b> <code>{data['otp_count']}</code>\n"
        f"📞 <b>ɴᴜᴍʙᴇʀꜱ ᴀꜱꜱɪɢɴᴇᴅ:</b> <code>{data['numbers_assigned']}</code>\n\n"
    )
    if data["activities"]:
        text_out += "<b>ʀᴇᴄᴇɴᴛ ᴀᴄᴛɪᴠɪᴛɪᴇꜱ:</b>\n"
        for act, ts in data["activities"][:15]:
            try:
                ts_short = str(ts).split(".")[0]
            except Exception:
                ts_short = str(ts)
            text_out += f"• <code>{esc(ts_short)}</code> — {esc(act)}\n"
    else:
        text_out += "<i>ɴᴏ ᴀᴄᴛɪᴠɪᴛɪᴇꜱ ʏᴇᴛ.</i>"
    await update.message.reply_text(
        text_out, parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([
            [btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")]
        ]))
    return True


async def admin_user_manage_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    user_manage_state[ADMIN_USER_ID] = {"step": "user_id"}
    await safe_edit(q,
        "🚫 <b>ᴜꜱᴇʀ ᴍᴀɴᴀɢᴇ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
        "📝 ꜱᴇɴᴅ ᴛʜᴇ <b>ᴜꜱᴇʀ ɪᴅ</b> ᴛᴏ ʙʟᴏᴄᴋ/ᴜɴʙʟᴏᴄᴋ.\n\n"
        "❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.",
        reply_markup=InlineKeyboardMarkup([[btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="admin_back")]]))


async def process_user_manage_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    uid = update.effective_user.id
    if uid != ADMIN_USER_ID:
        return False
    if uid not in user_manage_state:
        return False
    state = user_manage_state[uid]
    step = state.get("step")
    text = (update.message.text or "").strip()
    if text.lower() == "/cancel":
        user_manage_state.pop(uid, None)
        await update.message.reply_text("❌ Cancelled.", reply_markup=get_main_reply_keyboard())
        return True
    if step == "user_id":
        if not text.isdigit():
            await update.message.reply_text("❌ User ID must be number.")
            return True
        target_id = int(text)
        users = load_users()
        user = users.get(str(target_id), {})
        if not user:
            await update.message.reply_text(f"❌ User {target_id} not found.")
            return True
        state["target"] = target_id
        user_manage_state.pop(uid, None)
        blocked = bool(user.get("blocked", False))
        text_out = (
            f"🚫 <b>ᴜꜱᴇʀ ᴍᴀɴᴀɢᴇ</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"🆔 <b>ɪᴅ:</b> <code>{target_id}</code>\n"
            f"📛 <b>ɴᴀᴍᴇ:</b> {esc(user.get('first_name', 'N/A'))}\n"
            f"🔗 <b>ᴜꜱᴇʀɴᴀᴍᴇ:</b> @{esc(user.get('username', 'N/A'))}\n"
            f"🚫 <b>ᴄᴜʀʀᴇɴᴛ ꜱᴛᴀᴛᴜꜱ:</b> {'BLOCKED' if blocked else 'ACTIVE'}\n\n"
            f"ᴄʜᴏᴏꜱᴇ ᴀᴄᴛɪᴏɴ:"
        )
        if blocked:
            kb = [[btn_ok("✅ ᴜɴʙʟᴏᴄᴋ ᴜꜱᴇʀ", callback_data=f"user_unblock:{target_id}")]]
        else:
            kb = [[btn_bad("🚫 ʙʟᴏᴄᴋ ᴜꜱᴇʀ", callback_data=f"user_block:{target_id}")]]
        kb.append([btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")])
        await update.message.reply_text(text_out, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(kb))
        return True
    return False

async def dl_files_menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    kb = []
    for fname in sorted(DOWNLOADABLE_FILES):
        if os.path.exists(fname):
            kb.append([btn_pri(f"📄 {fname}", callback_data=f"dl_file:{fname}")])
    kb.append([btn_bad("❌ Back", callback_data="admin_back")])
    await safe_edit(
        q,
        "📥 <b>ᴅᴏᴡɴʟᴏᴀᴅ ꜰɪʟᴇꜱ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n👇 Choose:",
        reply_markup=InlineKeyboardMarkup(kb)
    )

async def user_block_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    target_id = int(q.data.split(":")[1])
    if set_user_blocked(target_id, True):
        await safe_edit(q,
            f"✅ ᴜꜱᴇʀ <code>{target_id}</code> ʙʟᴏᴄᴋᴇᴅ.",
            reply_markup=InlineKeyboardMarkup([[btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")]]))
        try:
            await get_bot().send_message(
                chat_id=target_id,
                text="🚫 <b>You have been blocked from using this bot.</b>\n\nContact admin for unblock.",
                parse_mode="HTML",
                reply_markup=InlineKeyboardMarkup([
                    [btn_ok("📩 ᴀꜱᴋ ᴀᴅᴍɪɴ", url=f"tg://user?id={ADMIN_USER_ID}")]
                ])
            )
        except Exception:
            pass
    else:
        await safe_edit(q, "❌ User not found.")


async def user_unblock_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    target_id = int(q.data.split(":")[1])
    if set_user_blocked(target_id, False):
        await safe_edit(q,
            f"✅ ᴜꜱᴇʀ <code>{target_id}</code> ᴜɴʙʟᴏᴄᴋᴇᴅ.",
            reply_markup=InlineKeyboardMarkup([[btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")]]))
        try:
            await get_bot().send_message(
                chat_id=target_id,
                text="✅ <b>You have been unblocked!</b>\n\nYou can use the bot again.",
                parse_mode="HTML"
            )
        except Exception:
            pass
    else:
        await safe_edit(q, "❌ User not found.")


async def generate_fake_otp(service: str) -> str:
    prompt = (
        f"What is the typical OTP verification code length for the service '{service}'? "
        f"Reply with ONLY a single digit number between 4 and 8 (4, 5, 6, 7, or 8). "
        f"Just the number, nothing else."
    )
    try:
        r = await asyncio.to_thread(
            requests.post,
            COHERE_URL,
            headers={
                "Authorization": f"Bearer {COHERE_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": COHERE_MODEL,
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=10,
        )
        if r.status_code == 200:
            data = r.json()
            msg = data.get("message", {})
            content = msg.get("content", [])
            text = ""
            if isinstance(content, list) and content:
                text = content[0].get("text", "") if isinstance(content[0], dict) else str(content[0])
            elif isinstance(content, str):
                text = content
            m = re.search(r"\b([4-8])\b", text)
            if m:
                length = int(m.group(1))
                return "".join(random.choices("0123456789", k=length))
    except Exception as e:
        logger.error(f"Cohere fake OTP length error: {e}")
    return "".join(random.choices("0123456789", k=6))


async def admin_fake_otp_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    fake_otp_state[ADMIN_USER_ID] = {"step": "user_id"}
    await safe_edit(q,
        "🎭 <b>ꜰᴀᴋᴇ OTP ꜱᴇɴᴅᴇʀ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
        "📝 ꜱᴇɴᴅ ᴛᴀʀɢᴇᴛ <b>ᴜꜱᴇʀ ɪᴅ</b>.\n\n"
        "❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.",
        reply_markup=InlineKeyboardMarkup([[btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="admin_back")]]))


async def fake_mode_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    state = fake_otp_state.get(ADMIN_USER_ID)
    if not state:
        await safe_edit(q, "❌ Session expired.")
        return
    mode = q.data.split(":")[1]
    state["mode"] = mode
    if mode == "one":
        state["step"] = "number"
        await safe_edit(q, "📞 ꜱᴇɴᴅ ᴛʜᴇ <b>ɴᴜᴍʙᴇʀ</b> (ᴡɪᴛʜ ᴄᴏᴜɴᴛʀʏ ᴄᴏᴅᴇ).")
    else:
        state["step"] = "numbers_bulk"
        await safe_edit(q,
            "📞 ꜱᴇɴᴅ <b>ɴᴜᴍʙᴇʀꜱ</b> (ᴏɴᴇ ᴘᴇʀ ʟɪɴᴇ).\n\n"
            "ᴇxᴀᴍᴘʟᴇ:\n<code>+964779879035\n+964779879036</code>")


async def process_fake_otp_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    uid = update.effective_user.id
    if uid != ADMIN_USER_ID:
        return False
    if uid not in fake_otp_state:
        return False
    state = fake_otp_state[uid]
    step = state.get("step")
    text = (update.message.text or "").strip()
    if text.lower() == "/cancel":
        fake_otp_state.pop(uid, None)
        await update.message.reply_text("❌ Cancelled.", reply_markup=get_main_reply_keyboard())
        return True
    if step == "user_id":
        if not text.isdigit():
            await update.message.reply_text("❌ User ID must be number.")
            return True
        target = int(text)
        users = load_users()
        if str(target) not in users:
            await update.message.reply_text(f"❌ User {target} not found.")
            return True
        state["target_user"] = target
        state["step"] = "mode"
        await update.message.reply_text(
            f"🎭 Target: <code>{target}</code>\n\nᴄʜᴏᴏꜱᴇ ᴍᴏᴅᴇ:",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([
                [btn_ok("1️⃣ ᴏɴᴇ", callback_data="fake_mode:one")],
                [btn_ok("📚 ʙᴜʟᴋ", callback_data="fake_mode:bulk")],
            ])
        )
        return True
    if step == "number":
        num = normalize_phone(text)
        if not num:
            await update.message.reply_text("❌ Invalid number.")
            return True
        state["numbers"] = [num]
        state["step"] = "service"
        await update.message.reply_text("📲 ꜱᴇɴᴅ ᴛʜᴇ <b>ꜱᴇʀᴠɪᴄᴇ</b> ɴᴀᴍᴇ.", parse_mode="HTML")
        return True
    if step == "numbers_bulk":
        nums = []
        for line in text.splitlines():
            n = normalize_phone(line.strip())
            if n:
                nums.append(n)
        if not nums:
            await update.message.reply_text("❌ No valid numbers.")
            return True
        state["numbers"] = nums
        state["step"] = "service"
        await update.message.reply_text(f"✅ {len(nums)} numbers saved.\n📲 Send <b>service</b> name.", parse_mode="HTML")
        return True
    if step == "service":
        service = normalize_service_name(text, "WhatsApp")
        state["service"] = service
        target = state["target_user"]
        nums = state["numbers"]
        fake_otp_state.pop(uid, None)
        await update.message.reply_text(
            f"🎭 <b>Sending fake OTPs</b>\n\n"
            f"👤 User: <code>{target}</code>\n"
            f"📲 Service: {esc(service)}\n"
            f"📞 Numbers: {len(nums)}\n\n"
            f"⏳ Processing...",
            parse_mode="HTML"
        )
        asyncio.create_task(_send_fake_otps(target, service, nums))
        return True
    return False


async def _send_fake_otps(target_user: int, service: str, numbers: List[str]):
    sent = 0
    failed = 0
    reward_pkr = DEFAULT_OTP_REWARD_PKR
    for i, num in enumerate(numbers):
        try:
            otp = await generate_fake_otp(service)
            try:
                parsed = phonenumbers.parse(num, None)
                rc = phonenumbers.region_code_for_number(parsed) or "XX"
            except Exception:
                rc = "XX"
            flag = get_flag_emoji(rc) if rc != "XX" else "🌍"
            currency = await asyncio.to_thread(get_user_currency, target_user)
            reward_display = format_amount(reward_pkr, currency)
            try:
                await asyncio.to_thread(add_user_balance_pkr, target_user, reward_pkr)
            except Exception as e:
                logger.error(f"Fake OTP reward add failed: {e}")
            await send_private_otp(target_user, num, service, otp, "", None, rc, flag,
                                   reward_display, reward_pkr)
            try:
                await asyncio.to_thread(db_log_otp_delivery, target_user, num, service, otp)
            except Exception:
                pass
            try:
                msg = format_otp_official_group(num, service, rc, flag)
                range_str = get_range_from_number(num)
                kb = official_group_keyboard(otp, range_str=range_str)
                for gid in OTP_GROUP_IDS:
                    try:
                        await get_bot().send_message(chat_id=gid, text=msg, parse_mode="HTML", reply_markup=kb)
                    except Exception:
                        pass
            except Exception:
                pass
            sent += 1
            if i < len(numbers) - 1:
                await asyncio.sleep(3)
        except Exception as e:
            logger.error(f"Fake OTP send error: {e}")
            failed += 1
    try:
        await notify_admin(
            f"🎭 <b>ꜰᴀᴋᴇ OTP ꜱᴇɴᴛ</b>\n\n"
            f"👤 ᴜꜱᴇʀ: <code>{target_user}</code>\n"
            f"📲 ꜱᴇʀᴠɪᴄᴇ: {esc(service)}\n"
            f"💰 ʀᴇᴡᴀʀᴅ/ᴏᴛᴘ: <code>{reward_pkr} PKR</code>\n"
            f"✅ ꜱᴇɴᴛ: <code>{sent}</code>\n"
            f"❌ ꜰᴀɪʟᴇᴅ: <code>{failed}</code>"
        )
    except Exception:
        pass

async def admin_remove_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    countries = await asyncio.to_thread(db_get_countries_with_counts)
    if not countries:
        await safe_edit(query, "❌ ɴᴏ ɴᴜᴍʙᴇʀꜱ.")
        return
    keyboard = []
    for cc, count in countries.items():
        keyboard.append([btn_bad(f"{get_flag_emoji(cc)} {get_country_name(cc)} ({count})",
                                 callback_data=f"delcountry:{cc}")])
    keyboard.append([btn_pri("🔙 ᴄᴀɴᴄᴇʟ", callback_data="admin_back")])
    await safe_edit(query, "🗑 ꜱᴇʟᴇᴄᴛ ᴄᴏᴜɴᴛʀʏ:", reply_markup=InlineKeyboardMarkup(keyboard))


async def remove_country_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    cc = query.data.split(":")[1]
    deleted = await asyncio.to_thread(db_remove_numbers_by_country, cc, False)
    await safe_edit(
        query,
        f"✅ ᴅᴇʟᴇᴛᴇᴅ <code>{deleted}</code> {get_country_name(cc)} ɴᴜᴍʙᴇʀꜱ."
    )


async def cancel_remove_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await safe_edit(query, "❌ ᴄᴀɴᴄᴇʟʟᴇᴅ.")


async def remove_service_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    service = query.data.split(":", 1)[1]
    countries = await asyncio.to_thread(db_get_countries_by_service, service)
    if not countries:
        await safe_edit(query, "❌ ɴᴏ ɴᴜᴍʙᴇʀꜱ ꜰᴏʀ ᴛʜɪꜱ ꜱᴇʀᴠɪᴄᴇ.")
        return
    srv_cap = service.capitalize()
    emoji = SERVICE_EMOJI_MAP.get(srv_cap, "🌟")
    keyboard = []
    for cc, count in countries.items():
        keyboard.append([btn_bad(f"{get_flag_emoji(cc)} {get_country_name(cc)} ({count})",
                                 callback_data=f"delsvccountry:{service}:{cc}")])
    keyboard.append([btn_pri("🔙 ʙᴀᴄᴋ", callback_data="cancel_remove")])
    await safe_edit(query,
                    f"{emoji} <b>ꜱᴇʟᴇᴄᴛ ᴄᴏᴜɴᴛʀʏ ꜰᴏʀ {esc(srv_cap)}:</b>",
                    reply_markup=InlineKeyboardMarkup(keyboard))


async def remove_service_country_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    parts = query.data.split(":")
    service = parts[1]
    cc = parts[2]
    deleted, phones = await asyncio.to_thread(
        db_remove_numbers_by_service_and_country, service, cc, False
    )
    srv_cap = service.capitalize()
    emoji = SERVICE_EMOJI_MAP.get(srv_cap, "🌟")
    if phones:
        _fire_service_push("api/numbers", {"action": "delete_bulk", "numbers": phones})
    msg = (
        f"✅ ᴅᴇʟᴇᴛᴇᴅ <code>{deleted}</code> ɴᴜᴍʙᴇʀꜱ\n"
        f"{emoji} <b>{esc(srv_cap)}</b> — {get_flag_emoji(cc)} {esc(get_country_name(cc))}"
    )
    await safe_edit(
        query, msg,
        reply_markup=InlineKeyboardMarkup([
            [btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")]
        ])
    )


async def admin_clear_all_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    await asyncio.to_thread(db_clear_all_numbers, False)
    await asyncio.to_thread(save_json, OTP_STORE_FILE, {})
    _fire_service_push("api/numbers", {"action": "clear_all"})
    await safe_edit(
        query,
        "✅ ᴀʟʟ ɴᴜᴍʙᴇʀꜱ ᴅᴇʟᴇᴛᴇᴅ.",
        reply_markup=InlineKeyboardMarkup([[btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")]])
    )


async def admin_clear_otps_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    keyboard = [
        [btn_bad("✅ ʏᴇꜱ, ᴅᴇʟᴇᴛᴇ ᴀʟʟ ᴏᴛᴘꜱ", callback_data="admin_clear_otps_confirm")],
        [btn_pri("🔙 ᴄᴀɴᴄᴇʟ", callback_data="admin_back")],
    ]
    await safe_edit(
        query,
        "⚠️ <b>ᴄʟᴇᴀʀ ᴀʟʟ ᴏᴛᴘ ʜɪꜱᴛᴏʀʏ?</b>",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def admin_clear_otps_confirm_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    deleted = await asyncio.to_thread(db_clear_otp_history, False)
    _fire_service_push("api/otps", None, method="DELETE")
    await safe_edit(
        query,
        f"✅ <b>{deleted}</b> ᴏᴛᴘ ʀᴇᴄᴏʀᴅ(ꜱ) ᴅᴇʟᴇᴛᴇᴅ.",
        reply_markup=InlineKeyboardMarkup([[btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")]]),
    )


async def admin_log_toggle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    config["api_alerts_enabled"] = not config.get("api_alerts_enabled", True)
    save_config()
    await show_admin_panel(update, context)


async def admin_otp_toggle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    config["otp_paused"] = not config.get("otp_paused", False)
    save_config()
    await show_admin_panel(update, context)


async def admin_update_toggle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    config["update_mode"] = not config.get("update_mode", False)
    save_config()
    users = load_users()
    for k in users:
        users[k]["update_pending"] = config["update_mode"]
    save_users(users)
    await show_admin_panel(update, context)


async def admin_channels_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    channels = await asyncio.to_thread(get_channels)
    keyboard = []
    for u, url in channels:
        keyboard.append([btn_bad(f"🗑 @{u}", callback_data=f"delchannel:{u}")])
    keyboard.append([btn_ok("➕ ᴀᴅᴅ ᴄʜᴀɴɴᴇʟ", callback_data="admin_add_channel")])
    keyboard.append([btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")])
    text = "📢 <b>ᴄʜᴀɴɴᴇʟ ᴍᴀɴᴀɢᴇᴍᴇɴᴛ</b>\n\n"
    text += f"<b>ᴄᴜʀʀᴇɴᴛ:</b> <code>{len(channels)}</code>\n\n"
    for u, url in channels:
        text += f"• @{esc(u)}\n"
    await safe_edit(query, text, reply_markup=InlineKeyboardMarkup(keyboard))


async def admin_add_channel_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    pending_channel_add[query.from_user.id] = True
    await safe_edit(query, "📢 ꜱᴇɴᴅ ᴄʜᴀɴɴᴇʟ ᴜꜱᴇʀɴᴀᴍᴇ (ᴇx: @mychannel) ᴏʀ ʟɪɴᴋ.")


async def delchannel_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    username = query.data.split(":")[1]
    await asyncio.to_thread(remove_channel, username)
    await admin_channels_callback(update, context)


async def admin_source_groups_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    groups = await asyncio.to_thread(get_source_groups)
    keyboard = []
    for gid, title in groups:
        keyboard.append([btn_bad(f"🗑 {title or gid}", callback_data=f"delgroup:{gid}")])
    keyboard.append([btn_ok("➕ ᴀᴅᴅ ɢʀᴏᴜᴘ", callback_data="admin_add_group")])
    keyboard.append([btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")])
    text = (
        f"📥 <b>ᴜꜱᴇʀʙᴏᴛ ᴡᴀᴛᴄʜ ɢʀᴏᴜᴘꜱ</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"<b>ᴄᴜʀʀᴇɴᴛ:</b> <code>{len(groups)}</code>\n\n"
    )
    for gid, title in groups:
        text += f"• <code>{esc(gid)}</code> — {esc(title or 'No title')}\n"
    await safe_edit(query, text, reply_markup=InlineKeyboardMarkup(keyboard))


async def admin_add_group_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    pending_group_add[query.from_user.id] = True
    await safe_edit(query,
        "📥 <b>ᴀᴅᴅ ᴡᴀᴛᴄʜ ɢʀᴏᴜᴘ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
        "ꜱᴇɴᴅ ᴛʜᴇ <b>ᴄʜᴀᴛ ɪᴅ</b> ᴏʀ ꜰᴏʀᴡᴀʀᴅ ᴀ ᴍᴇꜱꜱᴀɢᴇ ꜰʀᴏᴍ ᴛʜᴇ ɢʀᴏᴜᴘ.")


async def delgroup_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    gid = query.data.split(":")[1]
    await asyncio.to_thread(remove_source_group, gid)
    await admin_source_groups_callback(update, context)


async def admin_ub_debug_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    lines = await asyncio.to_thread(read_userbot_debug, 5)
    skips = get_recent_skips(10)
    text = "📝 <b>ᴜꜱᴇʀʙᴏᴛ ᴅᴇʙᴜɢ</b>\n\n"
    text += f"🔌 ꜱᴛᴀᴛᴜꜱ: <code>{esc(api_status.get('userbot_status', 'unknown'))}</code>\n"
    text += f"📨 ᴀʟʟ ᴍꜱɢꜱ: <code>{api_status.get('userbot_total_all', 0)}</code>\n"
    text += f"👁 ᴡᴀᴛᴄʜ: <code>{api_status.get('userbot_total_seen', 0)}</code>\n"
    text += f"⏭ ꜱᴋɪᴘᴘᴇᴅ: <code>{api_status.get('userbot_total_skipped', 0)}</code>\n"
    text += f"✅ ᴏᴛᴘꜱ: <code>{api_status.get('userbot_total_otps', 0)}</code>\n"
    text += f"🔀 ꜰᴏʀᴡᴀʀᴅᴇʀ: <code>{api_status.get('forwarder_total_otps', 0)}</code>\n"
    text += f"⏭ ᴅᴜᴘʟɪᴄᴀᴛᴇꜱ: <code>{api_status.get('duplicate_otps_skipped', 0)}</code>\n"
    text += f"⏭ ᴄʟᴏɴᴇ ᴅᴜᴘ: <code>{api_status.get('clone_otp_dedup_skipped', 0)}</code>\n"
    text += f"📥 ǫᴜᴇᴜᴇ: <code>{api_status.get('userbot_queue_size', 0)}</code>\n\n"
    err = api_status.get("userbot_error", "")
    if err:
        text += f"⚠️ <b>ᴇʀʀᴏʀ:</b> <code>{esc(err[:300])}</code>\n\n"
    if skips:
        text += f"<b>🔻 ʀᴇᴄᴇɴᴛ ꜱᴋɪᴘꜱ:</b>\n"
        for s in skips:
            text += f"<pre>{esc(s[:250])}</pre>\n"
        text += "\n"
    if not lines:
        text += "<i>ɴᴏ ᴍᴇꜱꜱᴀɢᴇꜱ ʏᴇᴛ.</i>"
    else:
        text += "<b>ʟᴀꜱᴛ ᴍᴇꜱꜱᴀɢᴇꜱ:</b>\n"
        for line in lines:
            text += f"<pre>{esc(line[:400])}</pre>\n"
    keyboard = [
        [btn_ok("🔄 ʀᴇꜰʀᴇꜱʜ", callback_data="admin_ub_debug")],
        [btn_bad("🗑 ᴄʟᴇᴀʀ ʟᴏɢ", callback_data="admin_ub_clear")],
        [btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")],
    ]
    await safe_edit(query, text, reply_markup=InlineKeyboardMarkup(keyboard))


async def admin_ub_clear_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    try:
        def _do_clear():
            ensure_debug_file()
            with open(USERBOT_DEBUG_FILE, "w", encoding="utf-8") as f:
                f.write("")
        await asyncio.to_thread(_do_clear)
        with recent_skips_lock:
            recent_skips.clear()
        await query.answer("Log cleared", show_alert=True)
    except Exception as e:
        await query.answer(f"Error: {e}", show_alert=True)
    await admin_ub_debug_callback(update, context)


async def admin_ub_chats_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    chats = get_recent_chats(30)
    text = "📋 <b>ʀᴇᴄᴇɴᴛ ᴜꜱᴇʀʙᴏᴛ ᴄʜᴀᴛꜱ</b>\n\n"
    text += f"🔌 ꜱᴛᴀᴛᴜꜱ: <code>{esc(api_status.get('userbot_status', 'unknown'))}</code>\n\n"
    if not chats:
        text += "<i>ɴᴏ ᴄʜᴀᴛꜱ ꜱᴇᴇɴ ʏᴇᴛ.</i>"
    else:
        for c in chats[:20]:
            cid = c.get("chat_id")
            title = c.get("title") or "Unknown"
            uname = c.get("username") or ""
            cnt = c.get("count", 0)
            line = f"• <code>{cid}</code> — {esc(str(title)[:30])} <i>({cnt})</i>"
            if uname:
                line += f" @{esc(uname)}"
            text += line + "\n"
    keyboard = [[btn_ok("🔄 ʀᴇꜰʀᴇꜱʜ", callback_data="admin_ub_chats")],
                [btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")]]
    await safe_edit(query, text, reply_markup=InlineKeyboardMarkup(keyboard))


async def admin_find_otp_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    find_otp_waiting[ADMIN_USER_ID] = True
    await safe_edit(query,
        "🔍 <b>ꜰɪɴᴅ ᴏᴛᴘ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
        "📝 ꜱᴇɴᴅ ᴛʜᴇ <b>ɴᴜᴍʙᴇʀ</b> ᴛᴏ ꜱᴇᴀʀᴄʜ.\n\n"
        "❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.",
        reply_markup=InlineKeyboardMarkup([[btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="admin_find_otp_cancel")]]))


async def admin_find_otp_cancel_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    find_otp_waiting.pop(ADMIN_USER_ID, None)
    await show_admin_panel(update, context)


async def process_find_otp_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user_id = update.effective_user.id
    if user_id != ADMIN_USER_ID:
        return False
    if not find_otp_waiting.get(user_id):
        return False
    text = (update.message.text or "").strip()
    if text.lower() == "/cancel":
        find_otp_waiting.pop(user_id, None)
        await update.message.reply_text("❌ ꜰɪɴᴅ ᴏᴛᴘ ᴄᴀɴᴄᴇʟʟᴇᴅ.", reply_markup=get_main_reply_keyboard())
        return True
    clean = re.sub(r"[^\d*]", "", text)
    digits_only = re.sub(r"\D", "", clean)
    if "*" in clean:
        parts = [p for p in clean.split("*") if p]
        if len(parts) < 2:
            await update.message.reply_text("❌ ɪɴᴠᴀʟɪᴅ ꜰᴏʀᴍᴀᴛ.", parse_mode="HTML")
            return True
        prefix = parts[0]
        suffix = parts[-1]
    elif len(digits_only) >= 6:
        prefix = digits_only[:3]
        suffix = digits_only[-3:]
    else:
        await update.message.reply_text("❌ ꜱᴇɴᴅ ᴀᴛ ʟᴇᴀꜱᴛ 6 ᴅɪɢɪᴛꜱ.", parse_mode="HTML")
        return True
    find_otp_waiting.pop(user_id, None)
    results = await asyncio.to_thread(db_find_otps_by_pattern, prefix, suffix)
    if not results:
        await update.message.reply_text(
            f"🔍 <b>ꜰɪɴᴅ ᴏᴛᴘ ʀᴇꜱᴜʟᴛ</b>\n\n"
            f"📞 <b>ᴘᴀᴛᴛᴇʀɴ:</b> <code>{esc(prefix)}***{esc(suffix)}</code>\n\n"
            f"❌ <b>ɴᴏ ᴏᴛᴘ ʀᴇᴄᴏʀᴅ ꜰᴏᴜɴᴅ.</b>",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([
                [btn_pri("🔍 ꜱᴇᴀʀᴄʜ ᴀɢᴀɪɴ", callback_data="admin_find_otp")],
                [btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")]
            ]))
        return True
    text_out = (
        f"🔍 <b>ꜰɪɴᴅ ᴏᴛᴘ ʀᴇꜱᴜʟᴛꜱ</b>\n"
        f"📞 <b>ᴘᴀᴛᴛᴇʀɴ:</b> <code>{esc(prefix)}***{esc(suffix)}</code>\n"
        f"📊 <b>ꜰᴏᴜɴᴅ:</b> <code>{len(results)}</code>\n\n"
    )
    for r in results[:15]:
        num, svc, otp, src, recv = r
        num_masked = mask_phone(num)
        svc_cap = svc.capitalize() if svc else "Unknown"
        emoji = SERVICE_EMOJI_MAP.get(svc_cap, "🌟")
        try:
            recv_short = recv.split(".")[0] if recv else "N/A"
        except Exception:
            recv_short = "N/A"
        text_out += (
            f"{emoji} <b>{esc(svc_cap)}</b> • <code>{esc(num_masked)}</code>\n"
            f"🔑 <code>{esc(otp or 'N/A')}</code>\n"
            f"🕒 <code>{esc(recv_short)}</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
        )
    if len(results) > 15:
        text_out += f"\n<i>...ᴀɴᴅ {len(results) - 15} ᴍᴏʀᴇ</i>"
    await update.message.reply_text(
        text_out, parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([
            [btn_pri("🔍 ꜱᴇᴀʀᴄʜ ᴀɢᴀɪɴ", callback_data="admin_find_otp")],
            [btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")]
        ]))
    return True


async def admin_toggle_clone_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    config["clone_enabled"] = not config.get("clone_enabled", True)
    save_config()
    await show_admin_panel(update, context)

async def admin_set_usd_rate_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    admin_rate_state[q.from_user.id] = True
    await safe_edit(
        q,
        f"💵 <b>ꜱᴇᴛ ᴜꜱᴅ ᴛᴏ ᴘᴋʀ ʀᴀᴛᴇ</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"<b>Current:</b> <code>₨{get_usd_rate():.4f}</code> per 1 USD\n\n"
        f"📝 Send new rate (e.g. <code>276.50</code>) or /cancel",
        reply_markup=InlineKeyboardMarkup([[btn_bad("❌ Cancel", callback_data="admin_back")]])
    )


async def process_admin_rate_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    uid = update.effective_user.id
    if uid not in admin_rate_state:
        return False
    text = (update.message.text or "").strip()
    if text.lower() == "/cancel":
        admin_rate_state.pop(uid, None)
        await update.message.reply_text("❌ Cancelled.", reply_markup=await get_main_reply_keyboard_async(uid))
        return True
    try:
        new_rate = float(text)
        if new_rate <= 0 or new_rate > 100000:
            raise ValueError
    except Exception:
        await update.message.reply_text("❌ Invalid rate. Send a number like 276.50")
        return True
    config["usd_to_pkr"] = new_rate
    save_config()
    admin_rate_state.pop(uid, None)
    await update.message.reply_text(
        f"✅ <b>USD rate updated!</b>\n\n💵 <code>1 USD = ₨{new_rate:.4f}</code>",
        parse_mode="HTML",
        reply_markup=await get_main_reply_keyboard_async(uid)
    )
    return True

async def toggle_otp_source_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    logger.info(f"TOGGLE_FIRED | user={q.from_user.id} data={q.data}")
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        logger.warning("TOGGLE_DENIED | not admin")
        return
    current = config.get("otp_source", "userbot")
    logger.info(f"TOGGLE_CURRENT | {current}")
    new_source = "auto" if current == "userbot" else "userbot"
    config["otp_source"] = new_source
    save_config()
    logger.info(f"TOGGLE_SAVED | {new_source}")
    label = "ᴀᴜᴛᴏ" if new_source == "auto" else "ᴜꜱᴇʀʙᴏᴛ"
    await q.answer(f"Source: {label}", show_alert=True)
    await show_admin_panel(update, context)

async def admin_toggle_maint_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    config["maintenance_mode"] = not config.get("maintenance_mode", False)
    save_config()
    await show_admin_panel(update, context)


async def admin_back_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    await show_admin_panel(update, context)


async def admin_withdrawals_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    pending = db_get_pending_withdrawals()
    if not pending:
        await safe_edit(q, "💳 <b>ɴᴏ ᴘᴇɴᴅɪɴɢ ᴡɪᴛʜᴅʀᴀᴡᴀʟꜱ.</b>",
                        reply_markup=InlineKeyboardMarkup([[btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")]]))
        return
    kb = []
    for r in pending[:20]:
        kb.append([btn_pri(f"#{r['id']} — {r['amount_display']} — user {r['user_id']}",
                           callback_data=f"wd_view:{r['id']}")])
    kb.append([btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")])
    await safe_edit(q, f"💳 <b>ᴘᴇɴᴅɪɴɢ ᴡɪᴛʜᴅʀᴀᴡᴀʟꜱ ({len(pending)})</b>",
                    reply_markup=InlineKeyboardMarkup(kb))


async def wd_view_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    wid = int(q.data.split(":")[1])
    r = db_get_withdrawal(wid)
    if not r:
        await safe_edit(q, "❌ Not found.")
        return
    text = f"💳 <b>ᴡɪᴛʜᴅʀᴀᴡᴀʟ #{wid}</b>\n\n"
    text += f"👤 User: <code>{r['user_id']}</code>\n"
    text += f"💰 Amount: {esc(r['amount_display'])}\n"
    text += f"💱 Currency: {r['currency']}\n"
    wd = r.get("wallet_data") or {}
    if r["wallet_type"] == "easypaisa":
        text += f"📱 Easypaisa: <code>{esc(wd.get('account',''))}</code>\n"
        text += f"👤 Name: {esc(wd.get('name',''))}\n"
    elif r["wallet_type"] == "binance":
        text += f"🪙 Network: {esc(wd.get('network',''))}\n"
        text += f"📍 Address: <code>{esc(wd.get('address',''))}</code>\n"
    text += f"\n📅 {esc(r.get('created_at',''))}\n"
    text += f"🔖 Status: {esc(r.get('status',''))}"
    kb = []
    if r["status"] == "pending":
        kb.append([btn_ok("✅ ᴀᴘᴘʀᴏᴠᴇ", callback_data=f"wd_approve:{wid}"),
                   btn_bad("❌ ʀᴇᴊᴇᴄᴛ", callback_data=f"wd_reject:{wid}")])
    kb.append([btn_pri("🔙 ʙᴀᴄᴋ", callback_data="admin_withdrawals")])
    await safe_edit(q, text, reply_markup=InlineKeyboardMarkup(kb))


async def wd_approve_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    wid = int(q.data.split(":")[1])
    r = db_get_withdrawal(wid)
    if not r or r["status"] != "pending":
        await safe_edit(q, "❌ Invalid or already processed.")
        return
    admin_wd_screenshot[ADMIN_USER_ID] = wid
    await safe_edit(q,
        f"📸 <b>ꜱᴇɴᴅ ᴘᴀʏᴍᴇɴᴛ ꜱᴄʀᴇᴇɴꜱʜᴏᴛ</b>\n\n"
        f"🆔 Withdrawal #{wid}\n"
        f"💰 {esc(r['amount_display'])}\n\n"
        f"ᴘʟᴇᴀꜱᴇ ꜱᴇɴᴅ ᴛʜᴇ ᴘᴀʏᴍᴇɴᴛ ꜱᴄʀᴇᴇɴꜱʜᴏᴛ ᴀꜱ ᴀ ᴘʜᴏᴛᴏ.")


async def wd_reject_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    wid = int(q.data.split(":")[1])
    r = db_get_withdrawal(wid)
    if not r or r["status"] != "pending":
        await safe_edit(q, "❌ Invalid or already processed.")
        return
    db_update_withdrawal(wid, status="rejected")
    try:
        add_user_balance_pkr(r["user_id"], r["amount_pkr"])
    except Exception:
        pass
    try:
        await get_bot().send_message(
            chat_id=r["user_id"],
            text=(
                f"❌ <b>ᴡɪᴛʜᴅʀᴀᴡᴀʟ ʀᴇᴊᴇᴄᴛᴇᴅ</b>\n\n"
                f"🆔 #{wid}\n"
                f"💰 {esc(r['amount_display'])}\n\n"
                f"ʏᴏᴜʀ ʙᴀʟᴀɴᴄᴇ ʜᴀꜱ ʙᴇᴇɴ ʀᴇꜰᴜɴᴅᴇᴅ."
            ),
            parse_mode="HTML",
        )
    except Exception:
        pass
    await safe_edit(q, f"❌ Withdrawal #{wid} rejected.",
                    reply_markup=InlineKeyboardMarkup([[btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")]]))


async def process_admin_wd_screenshot(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    if update.effective_user.id != ADMIN_USER_ID:
        return False
    if ADMIN_USER_ID not in admin_wd_screenshot:
        return False
    if not update.message.photo:
        return False
    wid = admin_wd_screenshot.pop(ADMIN_USER_ID)
    r = db_get_withdrawal(wid)
    if not r:
        await update.message.reply_text("❌ Not found.")
        return True
    file_id = update.message.photo[-1].file_id
    db_update_withdrawal(wid, status="approved", screenshot=file_id)
    try:
        text = (
            f"✅ <b>ᴡɪᴛʜᴅʀᴀᴡᴀʟ ᴀᴘᴘʀᴏᴠᴇᴅ!</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"🆔 <b>#{wid}</b>\n"
            f"💰 <b>Amount:</b> {esc(r['amount_display'])}\n\n"
            f"ᴛʜᴀɴᴋꜱ ꜰᴏʀ ᴜꜱɪɴɢ ᴏᴜʀ ʙᴏᴛ!\n\n"
            f"🤖 <b>{esc(BOT_NAME)}</b>"
        )
        await get_bot().send_photo(chat_id=r["user_id"], photo=file_id, caption=text, parse_mode="HTML")
    except Exception as e:
        logger.error(f"Withdrawal notify: {e}")
    await update.message.reply_text(
        f"✅ Withdrawal #{wid} approved & user notified.\n\nBalance: {r['amount_display']}",
        reply_markup=InlineKeyboardMarkup([[btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")]]))
    return True


async def clone_start_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if await is_maintenance_block(update, context):
        return
    if not config.get("clone_enabled", True):
        try:
            await query.answer("Clone disabled.", show_alert=True)
        except Exception:
            pass
        return
    existing_cid, existing_clone = find_user_clone(query.from_user.id)
    if existing_cid:
        await show_bot_edit_menu(update, context, existing_cid, existing_clone)
        return
    clone_sessions[query.from_user.id] = {"step": "token", "data": {}}
    await safe_edit(query, CLONE_GUIDE_TEXT,
                    reply_markup=InlineKeyboardMarkup([[btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="clone_cancel")]]))


async def clone_start_from_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not config.get("clone_enabled", True):
        await update.message.reply_text("Clone disabled.")
        return
    existing_cid, existing_clone = find_user_clone(update.effective_user.id)
    if existing_cid:
        await show_bot_edit_menu(update, context, existing_cid, existing_clone)
        return
    clone_sessions[update.effective_user.id] = {"step": "token", "data": {}}
    await update.message.reply_text(CLONE_GUIDE_TEXT, parse_mode="HTML",
                                    reply_markup=InlineKeyboardMarkup([[btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="clone_cancel")]]))


CLONE_GUIDE_TEXT = (
    "🤖 <b>ᴄʟᴏɴᴇ ʏᴏᴜʀ ᴏᴡɴ ᴏᴛᴘ ʙᴏᴛ</b>\n\n"
    "<b>ꜱᴛᴇᴘ 1 — ᴏᴛᴘ ɢʀᴏᴜᴘ</b>\n• ᴄʀᴇᴀᴛᴇ ᴘᴜʙʟɪᴄ ɢʀᴏᴜᴘ.\n\n"
    "<b>ꜱᴛᴇᴘ 2 — ᴄʜᴀɴɴᴇʟ</b> (ᴏᴘᴛɪᴏɴᴀʟ)\n\n"
    "<b>ꜱᴛᴇᴘ 3 — ꜱᴜᴘᴘᴏʀᴛ ɢʀᴏᴜᴘ</b> (ᴏᴘᴛɪᴏɴᴀʟ)\n\n"
    "<b>ꜱᴛᴇᴘ 4 — @BotFather → /newbot</b>\n\n"
    "━━━━━━━━━━━━━━━━━━━━\n"
    "📝 ꜱᴇɴᴅ ʏᴏᴜʀ ʙᴏᴛ ᴛᴏᴋᴇɴ.\nᴄᴀɴᴄᴇʟ: /cancel"
)


async def clone_cancel_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await safe_answer(query)
    clone_sessions.pop(query.from_user.id, None)
    await safe_edit(query, "❌ ᴄʟᴏɴᴇ ᴄᴀɴᴄᴇʟʟᴇᴅ.")


async def clone_flow_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    uid = update.effective_user.id
    if uid not in clone_sessions:
        return False
    session = clone_sessions[uid]
    step = session["step"]
    text = (update.message.text or "").strip()
    if text.lower() == "/cancel":
        clone_sessions.pop(uid, None)
        await update.message.reply_text("❌ ᴄᴀɴᴄᴇʟʟᴇᴅ.")
        return True
    if step == "token":
        if not re.match(r"^\d{6,}:[A-Za-z0-9_\-]{30,}$", text):
            await update.message.reply_text("❌ ɪɴᴠᴀʟɪᴅ ᴛᴏᴋᴇɴ ꜰᴏʀᴍᴀᴛ.")
            return True
        if text == BOT_TOKEN.strip():
            await update.message.reply_text("❌ ᴄᴀɴɴᴏᴛ ᴜꜱᴇ ᴍᴀɪɴ ʙᴏᴛ ᴛᴏᴋᴇɴ.")
            return True
        for cid, c in load_json(CLONES_FILE, {}).items():
            if c.get("bot_token", "").strip() == text:
                await update.message.reply_text("❌ ᴛᴏᴋᴇɴ ᴀʟʀᴇᴀᴅʏ ʀᴇɢɪꜱᴛᴇʀᴇᴅ.")
                return True
        await update.message.reply_text("🔍 ᴠᴀʟɪᴅᴀᴛɪɴɢ...")
        info = await validate_bot_token(text)
        if not info:
            await update.message.reply_text("❌ ɪɴᴠᴀʟɪᴅ ᴛᴏᴋᴇɴ.")
            return True
        session["data"]["bot_token"] = text
        session["data"]["bot_username"] = info.get("username", "")
        session["step"] = "otp_group"
        await update.message.reply_text(f"✅ ᴠᴇʀɪꜰɪᴇᴅ @{info.get('username','')}\n📥 ꜱᴇɴᴅ ᴏᴛᴘ ɢʀᴏᴜᴘ ᴜꜱᴇʀɴᴀᴍᴇ.", parse_mode="HTML")
        return True
    if step == "otp_group":
        val = text
        if val.startswith("http") or "t.me/" in val:
            u = extract_username(val)
            if not u:
                await update.message.reply_text("❌ ɪɴᴠᴀʟɪᴅ.")
                return True
            session["data"]["otp_group"] = "@" + u
        else:
            session["data"]["otp_group"] = val if val.startswith("@") else "@" + val
        session["step"] = "channel"
        await update.message.reply_text("✅ ꜱᴀᴠᴇᴅ.\n📥 ᴄʜᴀɴɴᴇʟ ᴏʀ /skip.")
        return True
    if step == "channel":
        if text.lower() == "/skip":
            session["data"]["channel"] = None
        else:
            val = text
            if val.startswith("http") or "t.me/" in val:
                u = extract_username(val)
                session["data"]["channel"] = "@" + u if u else None
            else:
                session["data"]["channel"] = val if val.startswith("@") else "@" + val
        session["step"] = "support_group"
        await update.message.reply_text("📥 ꜱᴜᴘᴘᴏʀᴛ ɢʀᴏᴜᴘ ᴏʀ /skip.")
        return True
    if step == "support_group":
        if text.lower() == "/skip":
            session["data"]["support_group"] = None
        else:
            val = text
            if val.startswith("http") or "t.me/" in val:
                u = extract_username(val)
                session["data"]["support_group"] = "@" + u if u else None
            else:
                session["data"]["support_group"] = val if val.startswith("@") else "@" + val
        session["step"] = "admin_id"
        await update.message.reply_text("📥 ꜱᴇɴᴅ ᴀᴅᴍɪɴ ɪᴅ (ꜰʀᴏᴍ @userinfobot).")
        return True
    if step == "admin_id":
        if not text.isdigit():
            await update.message.reply_text("❌ ᴍᴜꜱᴛ ʙᴇ ɴᴜᴍʙᴇʀ.")
            return True
        existing_cid, _ = find_user_clone(uid)
        if existing_cid:
            clone_sessions.pop(uid, None)
            await update.message.reply_text("❌ You already have a bot. Use /mybot to edit it.")
            return True
        session["data"]["admin_id"] = int(text)
        data = session["data"]
        clones = load_json(CLONES_FILE, {})
        cid = f"clone_{int(time.time())}_{uid}"
        clones[cid] = {
            "owner_id": uid, "bot_token": data["bot_token"],
            "bot_username": data.get("bot_username", ""),
            "otp_group": data.get("otp_group"), "channel": data.get("channel"),
            "support_group": data.get("support_group"),
            "admin_id": data["admin_id"], "users": [], "maintenance": False,
            "features": dict(DEFAULT_CLONE_FEATURES),
            "created_at": datetime.now().isoformat()
        }
        save_json(CLONES_FILE, clones)
        clone_sessions.pop(uid, None)
        await update.message.reply_text("🚀 ʟᴀᴜɴᴄʜɪɴɢ...")
        asyncio.create_task(launch_cloned_bot(cid))
        await asyncio.sleep(2)
        await update.message.reply_text(
            f"🎉 <b>ʙᴏᴛ ʟɪᴠᴇ!</b>\n🤖 @{esc(data.get('bot_username',''))}\n\n"
            f"📝 Use /mybot to edit settings",
            parse_mode="HTML"
        )
        return True
    return False


async def launch_cloned_bot(clone_id: str):
    clones = load_json(CLONES_FILE, {})
    clone = clones.get(clone_id)
    if not clone:
        return
    token = clone.get("bot_token", "").strip()
    if not token or token == BOT_TOKEN.strip():
        clones.pop(clone_id, None)
        save_json(CLONES_FILE, clones)
        return
    for oid, ot in list(clone_tasks.items()):
        if oid == clone_id or ot.done():
            continue
        oc = clones.get(oid, {})
        if oc.get("bot_token", "").strip() == token:
            clones.pop(clone_id, None)
            save_json(CLONES_FILE, clones)
            return
    if clone_id in clone_tasks and not clone_tasks[clone_id].done():
        return
    clone_tasks[clone_id] = asyncio.create_task(run_cloned_bot(clone_id, clone))


async def show_clone_join_prompt(update: Update, context: ContextTypes.DEFAULT_TYPE, bot, clone: dict):
    channel = clone.get("channel")
    support_group = clone.get("support_group")
    otp_group = clone.get("otp_group")
    required = {}
    for src in [channel, support_group, otp_group]:
        if src:
            u = src.lstrip("@")
            if u:
                required[u] = f"https://t.me/{u}"
    if not required:
        return
    keyboard = []
    for uname, url in required.items():
        keyboard.append([btn_pri(f"✨ ᴊᴏɪɴ @{uname}", url=url)])
    keyboard.append([btn_ok("✅ ɪ ʜᴀᴠᴇ ᴊᴏɪɴᴇᴅ", callback_data="c_joined")])
    caption = (
        f"💎 <b>ᴡᴇʟᴄᴏᴍᴇ!</b>\n\n"
        f"👇 <b>ᴊᴏɪɴ ᴛʜᴇꜱᴇ ᴄʜᴀɴɴᴇʟꜱ & ɢʀᴏᴜᴘꜱ ꜰɪʀꜱᴛ:</b>"
    )
    try:
        await update.message.reply_text(caption, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))
    except Exception:
        pass


async def run_cloned_bot(clone_id: str, clone: dict):
    token = clone["bot_token"]
    admin_id = clone.get("admin_id")
    otp_group = clone.get("otp_group")
    channel = clone.get("channel")
    support_group = clone.get("support_group")
    owner_id = clone.get("owner_id")
    features = get_clone_features(clone)
    required_chats = {}
    for src in [channel, support_group, otp_group]:
        if src:
            u = src.lstrip("@")
            required_chats[u] = f"https://t.me/{u}"
    app = None
    clone_edit_state: Dict[int, Dict[str, Any]] = {}
    clone_user_search: Dict[int, Dict[str, Any]] = {}
    try:
        app = Application.builder().token(token).request(build_http_request()).get_updates_request(build_http_request()).build()
        bot = app.bot

        async def check_member(uid):
            if uid == admin_id or uid == owner_id:
                return {}
            missing = {}
            for uname, url in required_chats.items():
                try:
                    m = await bot.get_chat_member(chat_id=f"@{uname}", user_id=uid)
                    if m.status in ["left", "kicked"]:
                        missing[uname] = url
                except Exception:
                    missing[uname] = url
            return missing

        async def c_group_redirect(update, context):
            if not update.message:
                return
            chat_type = update.effective_chat.type if update.effective_chat else ""
            if chat_type not in ("group", "supergroup"):
                return
            text = update.message.text or ""
            is_cmd = text.startswith("/")
            is_kb = text in REPLY_KB_TEXTS
            if not (is_cmd or is_kb):
                return
            try:
                bot_username = clone.get("bot_username", "")
                dm_url = f"https://t.me/{bot_username}?start=start" if bot_username else BOT_URL
                msg = (
                    "🔒 <b>Please use me in private DM</b>\n\n"
                    "This bot works only in private chat.\n"
                    "👇 Click the button below to open in DM."
                )
                await update.message.reply_text(
                    msg, parse_mode="HTML",
                    reply_markup=InlineKeyboardMarkup([
                        [btn_ok("🤖 Open in DM", url=dm_url)]
                    ])
                )
            except Exception:
                pass
            raise ApplicationHandlerStop

        async def c_show_user_panel(update, context):
            countries = await asyncio.to_thread(db_get_countries_with_counts)
            total = sum(countries.values())
            text = (
                f"🎛 <b>ᴍᴀɪɴ ᴘᴀɴᴇʟ</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"👤 <b>ᴜꜱᴇʀ:</b> {esc(update.effective_user.first_name)}\n"
                f"📊 <b>ᴛᴏᴛᴀʟ ɴᴜᴍʙᴇʀꜱ:</b> <code>{total}</code>\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"👇 <b>ᴄʜᴏᴏꜱᴇ ꜰʀᴏᴍ ᴛʜᴇ ᴋᴇʏʙᴏᴀʀᴅ ʙᴇʟᴏᴡ:</b>"
            )
            if update.callback_query:
                try:
                    await update.callback_query.message.reply_text(text, parse_mode="HTML", reply_markup=get_clone_reply_keyboard(features))
                except Exception:
                    pass
            else:
                await update.message.reply_text(text, parse_mode="HTML", reply_markup=get_clone_reply_keyboard(features))

        async def c_show_services(update, context):
            services = await asyncio.to_thread(db_get_services_with_counts)
            if not services:
                txt = "❌ ɴᴏ ɴᴜᴍʙᴇʀꜱ ᴀᴠᴀɪʟᴀʙʟᴇ."
                if update.callback_query:
                    await safe_edit(update.callback_query, txt)
                else:
                    await update.effective_message.reply_text(txt, reply_markup=get_clone_reply_keyboard(features))
                return
            kb = []
            for srv, cnt in services.items():
                srv_cap = srv.capitalize() if srv else "Other"
                emoji = SERVICE_EMOJI_MAP.get(srv_cap, "🌟")
                kb.append([btn_pri(f"{emoji} {srv_cap}", callback_data=f"c_numtype:{srv}")])
            kb.append([btn_pri("🔙 ᴍᴀɪɴ ᴍᴇɴᴜ", callback_data="c_main_menu")])
            text = "🎯 <b>ꜱᴇʟᴇᴄᴛ ꜱᴇʀᴠɪᴄᴇ:</b>"
            if update.callback_query:
                await safe_edit(update.callback_query, text, reply_markup=InlineKeyboardMarkup(kb))
            else:
                await update.effective_message.reply_text(text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(kb))

        async def c_numtype(update, context):
            q = update.callback_query
            await q.answer()
            service = q.data.split(":", 1)[1]
            countries = await asyncio.to_thread(db_get_countries_by_service, service)
            if not countries:
                await safe_edit(q, "❌ ɴᴏ ɴᴜᴍʙᴇʀꜱ ꜰᴏʀ ᴛʜɪꜱ ꜱᴇʀᴠɪᴄᴇ.")
                return
            srv_cap = service.capitalize()
            emoji = SERVICE_EMOJI_MAP.get(srv_cap, "🌟")
            kb = []
            for cc, cnt in countries.items():
                kb.append([btn_pri(
                    f"{get_flag_emoji(cc)} {get_country_name(cc)} ({cnt})",
                    callback_data=f"c_country:{cc}:{service}"
                )])
            kb.append([btn_pri("🔙 ʙᴀᴄᴋ", callback_data="c_show_services")])
            await safe_edit(q,
                f"{emoji} <b>{esc(srv_cap)} — ᴄʜᴏᴏꜱᴇ ᴄᴏᴜɴᴛʀʏ:</b>",
                reply_markup=InlineKeyboardMarkup(kb))

        async def c_traffic(update, context):
            try:
                traffic = await asyncio.to_thread(db_get_traffic_by_country)
                traffic = {k: v for k, v in traffic.items() if k and k != "XX" and v > 0}
                if not traffic:
                    text = "📈 <b>ᴛʀᴀꜰꜰɪᴄ ʜᴏᴛꜱᴘᴏᴛꜱ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n<i>ɴᴏ ᴛʀᴀꜰꜰɪᴄ ʏᴇᴛ.</i>"
                else:
                    sorted_items = sorted(traffic.items(), key=lambda x: x[1], reverse=True)[:10]
                    text = "📈 <b>ᴛʀᴀꜰꜰɪᴄ ʜᴏᴛꜱᴘᴏᴛꜱ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
                    for idx, (cc, count) in enumerate(sorted_items):
                        flag = get_flag_emoji(cc)
                        cname = get_country_name(cc)
                        ball = "🟢" if idx == 0 else ("🟡" if idx == 1 else "🔴")
                        text += f"{ball} {flag} <b>{esc(cname)}</b> — <code>{count}</code>\n"
                    text += f"\n━━━━━━━━━━━━━━━━━━━━\n💠 ᴛᴏᴛᴀʟ ᴄᴏᴜɴᴛʀɪᴇꜱ: <code>{len(traffic)}</code>"
                if update.callback_query:
                    await safe_edit(update.callback_query, text, reply_markup=get_clone_reply_keyboard(features))
                elif update.message:
                    await update.message.reply_text(text, parse_mode="HTML", reply_markup=get_clone_reply_keyboard(features))
            except Exception as e:
                logger.error(f"Clone traffic error: {e}")

        async def c_profile(update, context):
            user = update.effective_user
            users = load_users()
            u = users.get(str(user.id), {})
            photo_id = None
            try:
                photos = await context.bot.get_user_profile_photos(user.id, limit=1)
                if photos.photos:
                    photo_id = photos.photos[0][0].file_id
            except Exception:
                pass
            referrals = sum(1 for v in users.values() if v.get("referred_by") == user.id)
            data = await asyncio.to_thread(db_get_user_history, user.id)
            text = (
                f"👤 <b>ᴍʏ ᴘʀᴏꜰɪʟᴇ</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━\n\n"
                f"📛 <b>ɴᴀᴍᴇ:</b> {esc(user.first_name)}\n"
                f"🆔 <b>ᴜꜱᴇʀ ɪᴅ:</b> <code>{user.id}</code>\n"
                f"🔗 <b>ᴜꜱᴇʀɴᴀᴍᴇ:</b> @{esc(user.username or 'N/A')}\n\n"
                f"🎁 <b>ʀᴇꜰᴇʀʀᴀʟꜱ:</b> <code>{referrals}</code>\n"
                f"🔑 <b>ᴏᴛᴘꜱ ʀᴇᴄᴇɪᴠᴇᴅ:</b> <code>{data['otp_count']}</code>"
            )
            if photo_id:
                try:
                    await update.message.reply_photo(photo=photo_id, caption=text, parse_mode="HTML", reply_markup=get_clone_reply_keyboard(features))
                    return
                except Exception:
                    pass
            await update.message.reply_text(text, parse_mode="HTML", reply_markup=get_clone_reply_keyboard(features))

        async def c_referral(update, context):
            user = update.effective_user
            referrals = get_user_referrals(user.id)
            link = f"https://t.me/{clone.get('bot_username','')}?start=ref_{user.id}"
            text = (
                f"🎁 <b>ʀᴇꜰᴇʀʀᴀʟ</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━\n\n"
                f"👥 <b>ᴛᴏᴛᴀʟ ʀᴇꜰᴇʀʀᴀʟꜱ:</b> <code>{referrals}</code>\n\n"
                f"🔗 <b>ʏᴏᴜʀ ʟɪɴᴋ:</b>\n<code>{link}</code>"
            )
            await update.message.reply_text(text, parse_mode="HTML", reply_markup=get_clone_reply_keyboard(features))

        async def c_start(update, context):
            uid = update.effective_user.id
            clones_local = load_json(CLONES_FILE, {})
            c = clones_local.get(clone_id, {})
            users = c.get("users", [])
            if uid not in users:
                users.append(uid)
                c["users"] = users
                clones_local[clone_id] = c
                save_json(CLONES_FILE, clones_local)
            missing = await check_member(uid)
            if missing:
                await show_clone_join_prompt(update, context, bot, clone)
                return
            if uid == admin_id:
                kb = [
                    [btn_pri("📢 ʙʀᴏᴀᴅᴄᴀꜱᴛ", callback_data="ca_broadcast"),
                     btn_pri("📊 ꜱᴛᴀᴛꜱ", callback_data="ca_stats")],
                    [btn_pri("⚙️ Edit Bot", callback_data="ca_edit_bot")],
                    [btn_ok("👤 ᴜꜱᴇʀ ᴘᴀɴᴇʟ", callback_data="c_user_panel")],
                ]
                await update.message.reply_text(
                    "👑 ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ", parse_mode="HTML",
                    reply_markup=InlineKeyboardMarkup(kb)
                )
                return
            await c_show_user_panel(update, context)

        async def c_user_panel(update, context):
            q = update.callback_query
            await q.answer()
            await c_show_user_panel(update, context)

        async def c_joined(update, context):
            q = update.callback_query
            await q.answer()
            missing = await check_member(q.from_user.id)
            if not missing:
                await c_show_user_panel(update, context)

        async def c_country(update, context):
            q = update.callback_query
            await q.answer()
            parts = q.data.split(":")
            cc = parts[1]
            service = parts[2] if len(parts) > 2 else None
            uid = q.from_user.id
            numbers = await asyncio.to_thread(db_get_random_numbers_by_country, cc, 30, service)
            if not numbers:
                await safe_edit(q, "❌ ɴᴏ ɴᴜᴍʙᴇʀꜱ ꜰᴏʀ ᴛʜɪꜱ ᴄᴏᴜɴᴛʀʏ ʀɪɢʜᴛ ɴᴏᴡ.")
                return
            for num in numbers:
                await asyncio.to_thread(db_assign_number, uid, num, token)
            prefix = get_range_from_number(numbers[0]) if numbers else None
            service_disp = _service_display_name(service) if service else "Mixed"
            price_display = None
            try:
                reward_pkr = await asyncio.to_thread(db_get_number_reward, numbers[0])
                price_display = f"{reward_pkr} PKR"
            except Exception:
                pass
            msg = _format_number_display(cc, service_disp, numbers, prefix, price_display)
            kb = []
            for num in numbers:
                kb.append([btn_ok(f"📋 ᴄᴏᴘʏ  •  {num}", copy_text=CopyTextButton(num))])
            kb.append([btn_pri("🔄 ʀᴇꜰʀᴇꜱʜ", callback_data=f"c_refresh:{cc}:{service or ''}")])
            otp_group_link = clone.get("otp_group")
            if otp_group_link:
                otp_url = f"https://t.me/{otp_group_link.lstrip('@')}"
                kb.append([btn_ok("📥 ᴏᴛᴘ ɢʀᴏᴜᴘ", url=otp_url)])
            kb.append([btn_bad("🌐 ᴄʜᴀɴɢᴇ", callback_data="c_show_services")])
            kb.append([btn_pri("🔙 ᴍᴀɪɴ ᴍᴇɴᴜ", callback_data="c_main_menu")])
            await safe_edit(q, msg, reply_markup=InlineKeyboardMarkup(kb))

        async def c_refresh(update, context):
            await c_country(update, context)

        async def c_show_services_cb(update, context):
            q = update.callback_query
            await q.answer()
            await c_show_services(update, context)

        async def c_main_menu(update, context):
            q = update.callback_query
            await q.answer()
            await c_show_user_panel(update, context)

        async def ca_stats(update, context):
            q = update.callback_query
            await q.answer()
            clones_local = load_json(CLONES_FILE, {})
            c = clones_local.get(clone_id, {})
            users = c.get("users", [])
            await safe_edit(q, f"📊 ᴜꜱᴇʀꜱ: <code>{len(users)}</code>",
                            reply_markup=InlineKeyboardMarkup([[btn_pri("🔙", callback_data="ca_back")]]))

        async def ca_back(update, context):
            q = update.callback_query
            await q.answer()
            kb = [
                [btn_pri("📢 ʙʀᴏᴀᴅᴄᴀꜱᴛ", callback_data="ca_broadcast"),
                 btn_pri("📊 ꜱᴛᴀᴛꜱ", callback_data="ca_stats")],
                [btn_pri("⚙️ Edit Bot", callback_data="ca_edit_bot")],
                [btn_ok("👤 ᴜꜱᴇʀ ᴘᴀɴᴇʟ", callback_data="c_user_panel")],
            ]
            await safe_edit(q, "👑 ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ", reply_markup=InlineKeyboardMarkup(kb))

        async def ca_broadcast(update, context):
            q = update.callback_query
            await q.answer()
            broadcast_waiting[f"{clone_id}:{admin_id}"] = True
            await safe_edit(q, "📢 ꜱᴇɴᴅ ᴍᴇꜱꜱᴀɢᴇ.")

        async def ca_edit_bot(update, context):
            q = update.callback_query
            await q.answer()
            if q.from_user.id not in (admin_id, owner_id):
                await q.answer("Admin only", show_alert=True)
                return
            clones_local = load_json(CLONES_FILE, {})
            clone_local = clones_local.get(clone_id, {})
            if not clone_local:
                await safe_edit(q, "❌ Bot not found.")
                return
            bot_username = clone_local.get("bot_username", "N/A")
            otp_group_local = clone_local.get("otp_group", "N/A")
            channel_local = clone_local.get("channel") or "None"
            support_local = clone_local.get("support_group") or "None"
            admin_id_local = clone_local.get("admin_id", "N/A")
            text = (
                f"⚙️ <b>Edit Bot Settings</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━\n"
                f"🤖 Bot: @{esc(bot_username)}\n"
                f"📥 OTP Group: {esc(otp_group_local)}\n"
                f"📢 Channel: {esc(channel_local)}\n"
                f"🎧 Support: {esc(support_local)}\n"
                f"👤 Admin ID: <code>{admin_id_local}</code>"
            )
            kb = [
                [btn_pri("🔑 Edit Token", callback_data="cedit:token")],
                [btn_pri("📥 Edit OTP Group", callback_data="cedit:otp_group")],
                [btn_pri("📢 Edit Channel", callback_data="cedit:channel")],
                [btn_pri("🎧 Edit Support", callback_data="cedit:support")],
                [btn_pri("👤 Edit Admin ID", callback_data="cedit:admin_id")],
                [btn_ok("🔄 Restart Bot", callback_data="cedit:restart")],
                [btn_pri("🔙 Back", callback_data="ca_back")],
            ]
            await safe_edit(q, text, reply_markup=InlineKeyboardMarkup(kb))

        async def cedit_dispatch(update, context):
            q = update.callback_query
            await q.answer()
            if q.from_user.id not in (admin_id, owner_id):
                await q.answer("Admin only", show_alert=True)
                return
            field = q.data.split(":")[1]
            if field == "restart":
                await safe_edit(q, "🔄 Restarting bot in 3s...")
                asyncio.create_task(scheduled_restart(clone_id, 3))
                return
            clone_edit_state[q.from_user.id] = {"step": field}
            prompts = {
                "token": "🔑 Send new bot token.\n\n/cancel to abort.",
                "otp_group": "📥 Send new OTP group username/link.\n\n/cancel to abort.",
                "channel": "📢 Send channel username/link or /skip to remove.\n\n/cancel to abort.",
                "support": "🎧 Send support group username/link or /skip to remove.\n\n/cancel to abort.",
                "admin_id": "👤 Send new admin user ID.\n\n/cancel to abort.",
            }
            await safe_edit(q, prompts.get(field, "Send value.\n\n/cancel to abort."))

        async def handle_clone_edit_text(update, context):
            uid = update.effective_user.id
            if uid not in clone_edit_state:
                return False
            if uid not in (admin_id, owner_id):
                clone_edit_state.pop(uid, None)
                return False
            state = clone_edit_state[uid]
            field = state["step"]
            text = (update.message.text or "").strip()
            if text.lower() == "/cancel":
                clone_edit_state.pop(uid, None)
                await update.message.reply_text("❌ Edit cancelled.")
                return True
            clones_local = load_json(CLONES_FILE, {})
            clone_local = clones_local.get(clone_id)
            if not clone_local:
                clone_edit_state.pop(uid, None)
                return True
            if field == "token":
                if not re.match(r"^\d{6,}:[A-Za-z0-9_\-]{30,}$", text):
                    await update.message.reply_text("❌ Invalid token.")
                    return True
                if text == BOT_TOKEN.strip():
                    await update.message.reply_text("❌ Cannot use main bot token.")
                    return True
                info = await validate_bot_token(text)
                if not info:
                    await update.message.reply_text("❌ Token rejected by Telegram.")
                    return True
                clone_local["bot_token"] = text
                clone_local["bot_username"] = info.get("username", "")
            elif field == "otp_group":
                val = text
                if val.startswith("http") or "t.me/" in val:
                    u = extract_username(val)
                    if not u:
                        await update.message.reply_text("❌ Invalid.")
                        return True
                    val = "@" + u
                elif not val.startswith("@"):
                    val = "@" + val
                clone_local["otp_group"] = val
            elif field == "channel":
                if text.lower() == "/skip":
                    clone_local["channel"] = None
                else:
                    val = text
                    if val.startswith("http") or "t.me/" in val:
                        u = extract_username(val)
                        val = "@" + u if u else None
                    elif not val.startswith("@"):
                        val = "@" + val
                    clone_local["channel"] = val
            elif field == "support":
                if text.lower() == "/skip":
                    clone_local["support_group"] = None
                else:
                    val = text
                    if val.startswith("http") or "t.me/" in val:
                        u = extract_username(val)
                        val = "@" + u if u else None
                    elif not val.startswith("@"):
                        val = "@" + val
                    clone_local["support_group"] = val
            elif field == "admin_id":
                if not text.isdigit():
                    await update.message.reply_text("❌ Must be number.")
                    return True
                clone_local["admin_id"] = int(text)
            clones_local[clone_id] = clone_local
            save_json(CLONES_FILE, clones_local)
            clone_edit_state.pop(uid, None)
            await update.message.reply_text("✅ Saved. Restarting in 3s...")
            asyncio.create_task(scheduled_restart(clone_id, 3))
            return True

        async def c_text(update, context):
            uid = update.effective_user.id
            if await handle_clone_edit_text(update, context):
                return
            key = f"{clone_id}:{admin_id}"
            if broadcast_waiting.get(key) and uid == admin_id:
                broadcast_waiting[key] = False
                clones_local = load_json(CLONES_FILE, {})
                c = clones_local.get(clone_id, {})
                users = c.get("users", [])
                sent = 0
                for u in users:
                    try:
                        await update.message.copy(chat_id=u)
                        sent += 1
                    except Exception:
                        pass
                    await asyncio.sleep(0.05)
                await update.message.reply_text(f"✅ ꜱᴇɴᴛ ᴛᴏ {sent}.")
                return
            if uid in clone_user_search:
                state = clone_user_search.pop(uid)
                if state.get("step") == "input":
                    text = (update.message.text or "").strip()
                    if text and text not in REPLY_KB_TEXTS:
                        try:
                            results = await asyncio.to_thread(db_search_otps_any, text)
                        except Exception:
                            return
                        if not results:
                            await update.message.reply_text("❌ No results.", reply_markup=get_clone_reply_keyboard(features))
                            return
                        lines = [f"🔍 <b>Results</b>", f"🔎 Pattern: <code>{esc(text)}</code>", f"📊 Found: <code>{len(results)}</code>", ""]
                        for r in results[:10]:
                            num, svc, otp, _src, recv = r
                            svc_cap = (svc or "Unknown").capitalize()
                            emoji = SERVICE_EMOJI_MAP.get(svc_cap, "🌍")
                            lines.append(f"{emoji} <b>{esc(svc_cap)}</b> • <code>{esc(mask_phone(num))}</code>\n🔑 <code>{esc(otp or 'N/A')}</code>")
                        await update.message.reply_text("\n".join(lines), parse_mode="HTML",
                                                        reply_markup=get_clone_reply_keyboard(features))
                        return
            text = update.message.text or ""
            if text in REPLY_KB_TEXTS:
                if text == REPLY_GET_NUMBER:
                    await c_show_services(update, context)
                elif text == REPLY_TRAFFIC:
                    if features.get("traffic_visible", True):
                        await c_traffic(update, context)
                elif text == REPLY_HELP:
                    help_text = (
                        f"📚 <b>ʜᴇʟᴘ — ᴄᴏᴍᴍᴀɴᴅꜱ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
                        f"<b>ᴜꜱᴇʀ ᴄᴏᴍᴍᴀɴᴅꜱ:</b>\n"
                        f"/start — ᴍᴀɪɴ ᴍᴇɴᴜ\n/number — ɢᴇᴛ ᴀ ɴᴜᴍʙᴇʀ\n"
                        f"/mybot — ᴍᴀɴᴀɢᴇ ʏᴏᴜʀ ᴄʟᴏɴᴇ ʙᴏᴛ\n"
                        f"/support — ᴄʀᴇᴀᴛᴇ ᴀ ᴛɪᴄᴋᴇᴛ\n"
                        f"/traffic — ᴛᴏᴘ ᴄᴏᴜɴᴛʀɪᴇꜱ\n/help — ᴛʜɪꜱ ᴍᴇꜱꜱᴀɢᴇ\n"
                        f"/cancel — ᴄᴀɴᴄᴇʟ\n\n"
                        f"━━━━━━━━━━━━━━━━━━━━"
                    )
                    await update.message.reply_text(help_text, parse_mode="HTML", reply_markup=get_clone_reply_keyboard(features))
                elif text == REPLY_SEARCH:
                    if features.get("search_otp", True):
                        clone_user_search[uid] = {"step": "input"}
                        await update.message.reply_text(
                            "🔍 <b>Search OTPs</b>\n───────────────────\n\n"
                            "Send any digits — I'll search everywhere.",
                            parse_mode="HTML",
                            reply_markup=get_clone_reply_keyboard(features)
                        )
                elif text == REPLY_CLONE:
                    if features.get("show_clone_btn", True):
                        kb = [[btn_ok("🚀 ᴏᴘᴇɴ ᴏꜰꜰɪᴄɪᴀʟ ʙᴏᴛ", url=BOT_URL)]]
                        await update.message.reply_text(
                            f"⚡ <b>ᴄʟᴏɴᴇ ʙᴏᴛ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
                            f"👉 <a href='{BOT_URL}'>{esc(BOT_NAME)}</a>",
                            parse_mode="HTML",
                            reply_markup=InlineKeyboardMarkup(kb)
                        )
                elif text == REPLY_SUPPORT:
                    if features.get("support_visible", True):
                        if support_group:
                            kb = [[btn_ok("💬 ᴄᴏɴᴛᴀᴄᴛ ꜱᴜᴘᴘᴏʀᴛ", url=f"https://t.me/{support_group.lstrip('@')}")]]
                            await update.message.reply_text(
                                "🎧 <b>ꜱᴜᴘᴘᴏʀᴛ ᴄᴇɴᴛᴇʀ</b>",
                                parse_mode="HTML", reply_markup=InlineKeyboardMarkup(kb))
                        else:
                            await update.message.reply_text(
                                f"🎧 <b>ꜱᴜᴘᴘᴏʀᴛ</b>\n\n<a href='{BOT_URL}'>{esc(BOT_NAME)}</a>",
                                parse_mode="HTML")
                elif text == REPLY_PROFILE:
                    await c_profile(update, context)
                elif text == REPLY_REFERRAL:
                    await c_referral(update, context)
                elif text == REPLY_EXCHANGE:
                    await update.message.reply_text("⚠️ ᴇxᴄʜᴀɴɢᴇ ɴᴏᴛ ᴀᴠᴀɪʟᴀʙʟᴇ ɪɴ ᴄʟᴏɴᴇ ʙᴏᴛ.", reply_markup=get_clone_reply_keyboard(features))

        async def c_traffic_cmd(update, context):
            if features.get("traffic_visible", True):
                await c_traffic(update, context)

        async def c_number_cmd(update, context):
            await c_show_services(update, context)

        async def c_support_cmd(update, context):
            if support_group:
                kb = [[btn_ok("💬 ᴄᴏɴᴛᴀᴄᴛ ꜱᴜᴘᴘᴏʀᴛ", url=f"https://t.me/{support_group.lstrip('@')}")]]
                await update.message.reply_text("🎧 <b>ꜱᴜᴘᴘᴏʀᴛ ᴄᴇɴᴛᴇʀ</b>",
                                                parse_mode="HTML", reply_markup=InlineKeyboardMarkup(kb))
            else:
                await update.message.reply_text(f"🎧 <b>ꜱᴜᴘᴘᴏʀᴛ</b>\n\n<a href='{BOT_URL}'>{esc(BOT_NAME)}</a>",
                                                parse_mode="HTML")

        async def c_help_cmd(update, context):
            help_text = (
                f"📚 <b>ʜᴇʟᴘ — ᴄᴏᴍᴍᴀɴᴅꜱ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
                f"/start • /help • /number • /mybot • /support • /traffic • /cancel\n\n"
                f"━━━━━━━━━━━━━━━━━━━━"
            )
            await update.message.reply_text(help_text, parse_mode="HTML", reply_markup=get_clone_reply_keyboard(features))

        async def c_mybot_cmd(update, context):
            await ca_edit_bot(update, context)

        async def c_cancel_cmd(update, context):
            uid = update.effective_user.id
            if uid in clone_edit_state:
                clone_edit_state.pop(uid, None)
            if uid in clone_user_search:
                clone_user_search.pop(uid, None)
            key = f"{clone_id}:{admin_id}"
            if broadcast_waiting.get(key):
                broadcast_waiting[key] = False
            await update.message.reply_text("❌ Cancelled.")

        async def c_profile_cmd(update, context):
            await c_profile(update, context)

        async def c_ref_cmd(update, context):
            await c_referral(update, context)

        app.add_handler(
            MessageHandler(filters.TEXT & ~filters.ChatType.PRIVATE, c_group_redirect),
            group=-1
        )
        app.add_handler(CommandHandler("start", c_start))
        app.add_handler(CommandHandler("help", c_help_cmd))
        app.add_handler(CommandHandler("number", c_number_cmd))
        app.add_handler(CommandHandler("traffic", c_traffic_cmd))
        app.add_handler(CommandHandler("support", c_support_cmd))
        app.add_handler(CommandHandler("mybot", c_mybot_cmd))
        app.add_handler(CommandHandler("cancel", c_cancel_cmd))
        app.add_handler(CommandHandler("profile", c_profile_cmd))
        app.add_handler(CommandHandler("referral", c_ref_cmd))
        app.add_handler(CallbackQueryHandler(c_user_panel, pattern="^c_user_panel$"))
        app.add_handler(CallbackQueryHandler(c_joined, pattern="^c_joined$"))
        app.add_handler(CallbackQueryHandler(c_numtype, pattern="^c_numtype:"))
        app.add_handler(CallbackQueryHandler(c_show_services_cb, pattern="^c_show_services$"))
        app.add_handler(CallbackQueryHandler(c_country, pattern="^c_country:"))
        app.add_handler(CallbackQueryHandler(c_refresh, pattern="^c_refresh:"))
        app.add_handler(CallbackQueryHandler(c_main_menu, pattern="^c_main_menu$"))
        app.add_handler(CallbackQueryHandler(ca_broadcast, pattern="^ca_broadcast$"))
        app.add_handler(CallbackQueryHandler(ca_stats, pattern="^ca_stats$"))
        app.add_handler(CallbackQueryHandler(ca_back, pattern="^ca_back$"))
        app.add_handler(CallbackQueryHandler(ca_edit_bot, pattern="^ca_edit_bot$"))
        app.add_handler(CallbackQueryHandler(cedit_dispatch, pattern="^cedit:"))
        app.add_handler(MessageHandler(filters.TEXT | filters.PHOTO, c_text))

        init = False
        for _ in range(3):
            try:
                await app.initialize()
                await app.start()
                init = True
                break
            except telegram_error.InvalidToken:
                clones_local = load_json(CLONES_FILE, {})
                clones_local.pop(clone_id, None)
                save_json(CLONES_FILE, clones_local)
                return
            except telegram_error.Conflict:
                return
            except Exception:
                await asyncio.sleep(3)
        if not init:
            return
        try:
            await app.updater.start_polling(drop_pending_updates=True)
        except telegram_error.Conflict:
            return
        logger.info(f"Cloned bot {clone_id} running.")
        while True:
            await asyncio.sleep(3600)
    except asyncio.CancelledError:
        logger.info(f"Clone {clone_id} cancelled.")
    except Exception as e:
        logger.error(f"Clone {clone_id} error: {e}")
    finally:
        if app is not None:
            try:
                if app.updater and app.updater.running:
                    await app.updater.stop()
            except Exception:
                pass
            try:
                if app.running:
                    await app.stop()
            except Exception:
                pass
            try:
                await app.shutdown()
            except Exception:
                pass


async def restore_cloned_bots_async():
    clones = load_json(CLONES_FILE, {})
    if not clones:
        return
    valid = {}
    seen = set()
    for cid, c in list(clones.items()):
        tok = c.get("bot_token", "").strip()
        if not tok or tok == BOT_TOKEN.strip() or tok in seen:
            continue
        info = await validate_bot_token(tok)
        if not info:
            continue
        seen.add(tok)
        c["bot_username"] = info.get("username", "")
        valid[cid] = c
    save_json(CLONES_FILE, valid)
    for cid in valid:
        asyncio.create_task(launch_cloned_bot(cid))
        await asyncio.sleep(2)


async def show_user_profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    users = load_users()
    u = users.get(str(user.id), {})
    photo_id = None
    try:
        photos = await context.bot.get_user_profile_photos(user.id, limit=1)
        if photos.photos:
            photo_id = photos.photos[0][0].file_id
    except Exception:
        pass
    referrals = get_user_referrals(user.id)
    data = await asyncio.to_thread(db_get_user_history, user.id)
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM tickets WHERE user_id = ?", (user.id,))
        row = c.fetchone()
        return row[0] if row else 0
    with db_lock:
        tickets_count = int(_db_exec(_op) or 0)
    exch_completed = await asyncio.to_thread(db_get_user_completed_exchanges, user.id)
    bal_pkr = float(u.get("balance_pkr", 0.0))
    currency = u.get("currency") or DEFAULT_CURRENCY
    bal_display = format_amount(bal_pkr, currency)
    flag = "🇵🇰" if currency == "PKR" else "🇺🇸"
    text = (
        f"👤 <b>ᴍʏ ᴘʀᴏꜰɪʟᴇ</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"📛 <b>ɴᴀᴍᴇ:</b> {esc(user.first_name)}\n"
        f"🆔 <b>ᴜꜱᴇʀ ɪᴅ:</b> <code>{user.id}</code>\n"
        f"🔗 <b>ᴜꜱᴇʀɴᴀᴍᴇ:</b> @{esc(user.username or 'N/A')}\n"
        f"{flag} <b>ᴄᴜʀʀᴇɴᴄʏ:</b> {esc(currency)}\n\n"
        f"💰 <b>ʙᴀʟᴀɴᴄᴇ:</b> <code>{esc(bal_display)}</code>\n\n"
        f"🎁 <b>ʀᴇꜰᴇʀʀᴀʟꜱ:</b> <code>{referrals}</code>\n"
        f"🔑 <b>ᴏᴛᴘꜱ ʀᴇᴄᴇɪᴠᴇᴅ:</b> <code>{data['otp_count']}</code>\n"
        f"🎫 <b>ᴛɪᴄᴋᴇᴛꜱ:</b> <code>{tickets_count}</code>\n"
        f"🔄 <b>ᴇxᴄʜᴀɴɢᴇꜱ:</b> <code>{exch_completed}</code>"
    )
    kb = InlineKeyboardMarkup([
        [btn_ok("💸 ᴡɪᴛʜᴅʀᴀᴡ", callback_data="withdraw_start")],
    ])
    if photo_id:
        try:
            await update.message.reply_photo(photo=photo_id, caption=text, parse_mode="HTML", reply_markup=kb)
            return
        except Exception:
            pass
    await update.message.reply_text(text, parse_mode="HTML", reply_markup=kb)

async def show_user_referral(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    referrals = get_user_referrals(user.id)
    link = f"{BOT_URL}?start=ref_{user.id}"
    text = (
        f"🎁 <b>ʀᴇꜰᴇʀʀᴀʟ</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"👥 <b>ᴛᴏᴛᴀʟ ʀᴇꜰᴇʀʀᴀʟꜱ:</b> <code>{referrals}</code>\n\n"
        f"🔗 <b>ʏᴏᴜʀ ʟɪɴᴋ:</b>\n<code>{link}</code>\n\n"
        f"ꜱʜᴀʀᴇ ᴛʜɪꜱ ʟɪɴᴋ ᴛᴏ ɪɴᴠɪᴛᴇ ꜰʀɪᴇɴᴅꜱ!"
    )
    await update.message.reply_text(
        text, parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([
            [btn_ok("📤 ꜱʜᴀʀᴇ ʟɪɴᴋ", url=f"https://t.me/share/url?url={link}")]
        ]))


async def wallet_set_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    currency = get_user_currency(uid)
    u = get_user_record(uid)
    wallet_type = u.get("wallet_type")
    wallet_data = u.get("wallet_data") or {}
    if wallet_type == "easypaisa":
        info = f"📱 <b>Current:</b> <code>{esc(wallet_data.get('account',''))}</code>\n👤 {esc(wallet_data.get('name',''))}"
    elif wallet_type == "binance":
        info = f"🪙 <b>Current:</b> {esc(wallet_data.get('network',''))}\n📍 <code>{esc(wallet_data.get('address',''))}</code>"
    else:
        info = "❌ No wallet set yet."
    if currency == "PKR":
        wallet_set_state[uid] = {"step": "easypaisa_account"}
        await safe_edit(q,
            f"💳 <b>ꜱᴇᴛ ᴇᴀꜱʏᴘᴀɪꜱᴀ ᴡᴀʟʟᴇᴛ</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{info}\n\n"
            f"📱 ꜱᴇɴᴅ ʏᴏᴜʀ <b>ᴇᴀꜱʏᴘᴀɪꜱᴀ ᴀᴄᴄᴏᴜɴᴛ ɴᴜᴍʙᴇʀ</b>\n\n"
            f"❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.",
            reply_markup=InlineKeyboardMarkup([[btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="wallet_cancel")]]))
    else:
        kb = []
        for net in BINANCE_NETWORKS:
            kb.append([btn_pri(f"🪙 {net}", callback_data=f"wallet_net:{net}")])
        kb.append([btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="wallet_cancel")])
        await safe_edit(q,
            f"💳 <b>ꜱᴇᴛ ʙɪɴᴀɴᴄᴇ ᴡᴀʟʟᴇᴛ</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{info}\n\n"
            f"🪙 ꜱᴇʟᴇᴄᴛ ɴᴇᴛᴡᴏʀᴋ:",
            reply_markup=InlineKeyboardMarkup(kb))


async def wallet_net_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    try:
        net = q.data.split(":", 1)[1]
    except Exception:
        return
    wallet_set_state[uid] = {"step": "binance_address", "network": net}
    await safe_edit(q,
        f"🪙 <b>Network:</b> {esc(net)}\n\n"
        f"📍 ꜱᴇɴᴅ ʏᴏᴜʀ <b>ᴅᴇᴘᴏꜱɪᴛ ᴀᴅᴅʀᴇꜱꜱ</b>\n\n"
        f"❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.",
        reply_markup=InlineKeyboardMarkup([[btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="wallet_cancel")]]))


async def wallet_cancel_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    wallet_set_state.pop(q.from_user.id, None)
    await safe_edit(q, "❌ ᴄᴀɴᴄᴇʟʟᴇᴅ.")


async def process_wallet_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    uid = update.effective_user.id
    if uid not in wallet_set_state:
        return False
    st = wallet_set_state[uid]
    text = (update.message.text or "").strip()
    if text.lower() == "/cancel":
        wallet_set_state.pop(uid, None)
        await update.message.reply_text("❌ ᴄᴀɴᴄᴇʟʟᴇᴅ.", reply_markup=await get_main_reply_keyboard_async(uid))
        return True
    step = st.get("step")
    if step == "easypaisa_account":
        if not text.isdigit() or len(text) < 10:
            await update.message.reply_text("❌ ɪɴᴠᴀʟɪᴅ ᴀᴄᴄᴏᴜɴᴛ ɴᴜᴍʙᴇʀ.")
            return True
        st["account"] = text
        st["step"] = "easypaisa_name"
        await update.message.reply_text("👤 ꜱᴇɴᴅ ᴛʜᴇ <b>ᴀᴄᴄᴏᴜɴᴛ ɴᴀᴍᴇ</b>:", parse_mode="HTML")
        return True
    if step == "easypaisa_name":
        if not text:
            await update.message.reply_text("❌ Invalid name.")
            return True
        update_user_record(uid, wallet_type="easypaisa",
                           wallet_data={"account": st["account"], "name": text})
        wallet_set_state.pop(uid, None)
        await update.message.reply_text(
            f"✅ <b>ᴡᴀʟʟᴇᴛ ꜱᴇᴛ!</b>\n\n"
            f"📱 ᴇᴀꜱʏᴘᴀɪꜱᴀ: <code>{esc(st['account'])}</code>\n"
            f"👤 ɴᴀᴍᴇ: {esc(text)}\n\n"
            f"👇 ᴄʟɪᴄᴋ ʙᴇʟᴏᴡ ᴛᴏ ᴄᴏɴᴛɪɴᴜᴇ ᴡɪᴛʜᴅʀᴀᴡ.",
            parse_mode="HTML", reply_markup=await get_main_reply_keyboard_async(uid))
        await update.message.reply_text(
            "💸 ᴘʀᴇꜱꜱ /withdraw ᴏʀ ᴛᴀᴘ 👤 ᴘʀᴏꜰɪʟᴇ → 💸 ᴡɪᴛʜᴅʀᴀᴡ",
            parse_mode="HTML")
        return True
    if step == "binance_address":
        if len(text) < 20:
            await update.message.reply_text("❌ ɪɴᴠᴀʟɪᴅ ᴀᴅᴅʀᴇꜱꜱ.")
            return True
        update_user_record(uid, wallet_type="binance",
                           wallet_data={"network": st["network"], "address": text})
        wallet_set_state.pop(uid, None)
        await update.message.reply_text(
            f"✅ <b>ᴡᴀʟʟᴇᴛ ꜱᴇᴛ!</b>\n\n"
            f"🪙 ɴᴇᴛᴡᴏʀᴋ: {esc(st['network'])}\n"
            f"📍 ᴀᴅᴅʀᴇꜱꜱ: <code>{esc(text)}</code>\n\n"
            f"👇 ᴄʟɪᴄᴋ ʙᴇʟᴏᴡ ᴛᴏ ᴄᴏɴᴛɪɴᴜᴇ ᴡɪᴛʜᴅʀᴀᴡ.",
            parse_mode="HTML", reply_markup=await get_main_reply_keyboard_async(uid))
        await update.message.reply_text(
            "💸 ᴘʀᴇꜱꜱ /withdraw ᴏʀ ᴛᴀᴘ 👤 ᴘʀᴏꜰɪʟᴇ → 💸 ᴡɪᴛʜᴅʀᴀᴡ",
            parse_mode="HTML")
        return True
    return False


async def withdraw_start_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    u = get_user_record(uid)
    currency = u.get("currency") or DEFAULT_CURRENCY
    if not u.get("wallet_type") or not u.get("wallet_data"):
        if currency == "PKR":
            wallet_set_state[uid] = {"step": "easypaisa_account"}
            await safe_edit(q,
                f"⚠️ <b>ᴡᴀʟʟᴇᴛ ɴᴏᴛ ꜱᴇᴛ</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━\n\n"
                f"ᴘʟᴇᴀꜱᴇ ꜱᴇᴛ ʏᴏᴜʀ <b>ᴇᴀꜱʏᴘᴀɪꜱᴀ</b> ᴡᴀʟʟᴇᴛ ꜰɪʀꜱᴛ.\n\n"
                f"📱 ꜱᴇɴᴅ ʏᴏᴜʀ <b>ᴇᴀꜱʏᴘᴀɪꜱᴀ ᴀᴄᴄᴏᴜɴᴛ ɴᴜᴍʙᴇʀ</b>\n\n"
                f"❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.",
                reply_markup=InlineKeyboardMarkup([[btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="wallet_cancel")]]))
        else:
            kb = []
            for net in BINANCE_NETWORKS:
                kb.append([btn_pri(f"🪙 {net}", callback_data=f"wallet_net:{net}")])
            kb.append([btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="wallet_cancel")])
            await safe_edit(q,
                f"⚠️ <b>ᴡᴀʟʟᴇᴛ ɴᴏᴛ ꜱᴇᴛ</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━\n\n"
                f"ᴘʟᴇᴀꜱᴇ ꜱᴇᴛ ʏᴏᴜʀ <b>ʙɪɴᴀɴᴄᴇ</b> ᴡᴀʟʟᴇᴛ ꜰɪʀꜱᴛ.\n\n"
                f"🪙 ꜱᴇʟᴇᴄᴛ ɴᴇᴛᴡᴏʀᴋ:",
                reply_markup=InlineKeyboardMarkup(kb))
        return
    bal_pkr = get_user_balance_pkr(uid)
    min_display = format_amount(MIN_WITHDRAW_PKR, currency)
    if bal_pkr < MIN_WITHDRAW_PKR:
        await q.answer(f"Minimum withdraw: {min_display}", show_alert=True)
        return
    wallet_data = u["wallet_data"]
    if u["wallet_type"] == "easypaisa":
        wd_info = f"📱 Easypaisa: <code>{esc(wallet_data.get('account',''))}</code>\n👤 {esc(wallet_data.get('name',''))}"
    else:
        wd_info = f"🪙 Binance {esc(wallet_data.get('network',''))}\n📍 <code>{esc(wallet_data.get('address',''))}</code>"
    bal_display = format_amount(bal_pkr, currency)
    text = (
        f"💸 <b>ᴄᴏɴꜰɪʀᴍ ᴡɪᴛʜᴅʀᴀᴡ</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💰 <b>ᴀᴍᴏᴜɴᴛ:</b> <code>{esc(bal_display)}</code>\n\n"
        f"💳 <b>ᴡᴀʟʟᴇᴛ:</b>\n{wd_info}\n\n"
        f"👇 ᴄʟɪᴄᴋ <b>ꜱᴜʙᴍɪᴛ</b> ᴛᴏ ꜱᴇɴᴅ ʀᴇǫᴜᴇꜱᴛ ᴛᴏ ᴀᴅᴍɪɴ."
    )
    kb = InlineKeyboardMarkup([
        [btn_ok("✅ ꜱᴜʙᴍɪᴛ ᴡɪᴛʜᴅʀᴀᴡ", callback_data="withdraw_confirm")],
        [btn_pri("💳 ᴄʜᴀɴɢᴇ ᴡᴀʟʟᴇᴛ", callback_data="wallet_set")],
        [btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="withdraw_cancel")],
    ])
    await safe_edit(q, text, reply_markup=kb)

async def withdraw_confirm_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    bal_pkr = get_user_balance_pkr(uid)
    currency = get_user_currency(uid)
    u = get_user_record(uid)
    if bal_pkr < MIN_WITHDRAW_PKR:
        await q.answer("Insufficient balance", show_alert=True)
        return
    if not u.get("wallet_type"):
        await q.answer("Set wallet first", show_alert=True)
        return
    if not deduct_user_balance_pkr(uid, bal_pkr):
        await q.answer("Failed to deduct", show_alert=True)
        return
    wid = db_create_withdrawal(uid, bal_pkr, currency, u["wallet_type"], u["wallet_data"])
    await safe_edit(q,
        f"✅ <b>ᴡɪᴛʜᴅʀᴀᴡ ʀᴇǫᴜᴇꜱᴛ ꜱᴜʙᴍɪᴛᴛᴇᴅ!</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🆔 #{wid}\n"
        f"💰 {esc(format_amount(bal_pkr, currency))}\n\n"
        f"⏳ ᴀᴅᴍɪɴ ᴡɪʟʟ ᴘʀᴏᴄᴇꜱꜱ ꜱᴏᴏɴ.")
    wd = db_get_withdrawal(wid)
    admin_text = f"💸 <b>ɴᴇᴡ ᴡɪᴛʜᴅʀᴀᴡ ʀᴇǫᴜᴇꜱᴛ</b>\n\n"
    admin_text += f"👤 User: <code>{uid}</code>\n"
    admin_text += f"💰 Amount: {wd['amount_display']}\n"
    if wd["wallet_type"] == "easypaisa":
        admin_text += f"📱 Easypaisa: {esc(wd['wallet_data'].get('account',''))} — {esc(wd['wallet_data'].get('name',''))}"
    else:
        admin_text += f"🪙 Binance {esc(wd['wallet_data'].get('network',''))}\n📍 <code>{esc(wd['wallet_data'].get('address',''))}</code>"
    try:
        await get_bot().send_message(chat_id=ADMIN_USER_ID, text=admin_text, parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([
                [btn_ok("✅ ᴀᴘᴘʀᴏᴠᴇ", callback_data=f"wd_approve:{wid}"),
                 btn_bad("❌ ʀᴇᴊᴇᴄᴛ", callback_data=f"wd_reject:{wid}")]
            ]))
    except Exception:
        pass


async def withdraw_cancel_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    await safe_edit(q, "❌ ᴄᴀɴᴄᴇʟʟᴇᴅ.")

async def pending_type_upload_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    parts = query.data.split(":")
    otp_type = parts[1]
    service = parts[2]
    data = pending_service_upload.get(ADMIN_USER_ID)
    if not data:
        await safe_edit(query, "⚠️ ꜱᴇꜱꜱɪᴏɴ ᴇxᴘɪʀᴇᴅ.")
        return
    data["service"] = service
    data["otp_type"] = otp_type
    pending_service_upload[ADMIN_USER_ID] = data
    emoji = SERVICE_EMOJI_MAP.get(service, "🌟")
    type_label = "📞 Voice Call" if otp_type == "voice" else "💬 SMS"
    await safe_edit(query,
        f"✅ <b>ꜱᴇʀᴠɪᴄᴇ:</b> {emoji} {service}\n"
        f"✅ <b>OTP ᴛʏᴘᴇ:</b> {type_label}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💰 <b>ꜱᴇᴛ OTP ʀᴇᴡᴀʀᴅ (PKR)</b>\n"
        f"ᴄʜᴏᴏꜱᴇ ᴅᴇꜰᴀᴜʟᴛ ᴏʀ ꜱᴇɴᴅ ᴄᴜꜱᴛᴏᴍ ᴀᴍᴏᴜɴᴛ.\n\n"
        f"📌 ᴅᴇꜰᴀᴜʟᴛ: <code>{DEFAULT_OTP_REWARD_PKR} PKR</code>",
        reply_markup=InlineKeyboardMarkup([
            [btn_ok(f"✅ ᴅᴇꜰᴀᴜʟᴛ ({DEFAULT_OTP_REWARD_PKR} PKR)", callback_data="upsrv_reward:default")],
            [btn_pri("✏️ ᴄᴜꜱᴛᴏᴍ", callback_data="upsrv_reward:custom")],
            [btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="upsrv_reward:cancel")],
        ])
    )

async def pending_service_upload_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    choice = query.data.split(":", 1)[1]
    if choice == "cancel":
        pending_service_upload.pop(ADMIN_USER_ID, None)
        await safe_edit(query, "❌ ᴄᴀɴᴄᴇʟʟᴇᴅ.")
        return
    data = pending_service_upload.get(ADMIN_USER_ID)
    if not data:
        await safe_edit(query, "⚠️ ꜱᴇꜱꜱɪᴏɴ ᴇxᴘɪʀᴇᴅ.")
        return

    if choice.lower() == "whatsapp":
        emoji = SERVICE_EMOJI_MAP.get(choice, "🌟")
        await safe_edit(
            query,
            f"✅ <b>ꜱᴇʀᴠɪᴄᴇ:</b> {emoji} {choice}\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"📡 <b>ꜱᴇʟᴇᴄᴛ OTP ʀᴇᴄᴇɪᴠɪɴɢ ᴛʏᴘᴇ</b>\n\n"
            f"How will OTPs arrive for these numbers?",
            reply_markup=InlineKeyboardMarkup([
                [btn_ok("💬 ꜱᴍꜱ OTP", callback_data=f"upsrv_type:sms:{choice}")],
                [btn_pri("📞 ᴠᴏɪᴄᴇ ᴄᴀʟʟ OTP", callback_data=f"upsrv_type:voice:{choice}")],
                [btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="upsrv_reward:cancel")],
            ])
        )
        return

    data["service"] = choice
    data["otp_type"] = "sms"
    pending_service_upload[ADMIN_USER_ID] = data
    emoji = SERVICE_EMOJI_MAP.get(choice, "🌟")
    await safe_edit(query,
        f"✅ <b>ꜱᴇʀᴠɪᴄᴇ:</b> {emoji} {choice}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💰 <b>ꜱᴇᴛ OTP ʀᴇᴡᴀʀᴅ (PKR)</b>\n"
        f"ᴄʜᴏᴏꜱᴇ ᴅᴇꜰᴀᴜʟᴛ ᴏʀ ꜱᴇɴᴅ ᴄᴜꜱᴛᴏᴍ ᴀᴍᴏᴜɴᴛ.\n\n"
        f"📌 ᴅᴇꜰᴀᴜʟᴛ: <code>{DEFAULT_OTP_REWARD_PKR} PKR</code>",
        reply_markup=InlineKeyboardMarkup([
            [btn_ok(f"✅ ᴅᴇꜰᴀᴜʟᴛ ({DEFAULT_OTP_REWARD_PKR} PKR)", callback_data="upsrv_reward:default")],
            [btn_pri("✏️ ᴄᴜꜱᴛᴏᴍ", callback_data="upsrv_reward:custom")],
            [btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="upsrv_reward:cancel")],
        ])
    )


async def pending_reward_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user.id != ADMIN_USER_ID:
        return
    action = query.data.split(":", 1)[1]
    if action == "cancel":
        pending_service_upload.pop(ADMIN_USER_ID, None)
        upload_reward_waiting.pop(ADMIN_USER_ID, None)
        await safe_edit(query, "❌ ᴄᴀɴᴄᴇʟʟᴇᴅ.")
        return
    data = pending_service_upload.get(ADMIN_USER_ID)
    if not data or "service" not in data:
        await safe_edit(query, "⚠️ ꜱᴇꜱꜱɪᴏɴ ᴇxᴘɪʀᴇᴅ.")
        return
    if action == "default":
        data["reward"] = DEFAULT_OTP_REWARD_PKR
        await _finish_service_upload_from_query(query, data)
    elif action == "custom":
        upload_reward_waiting[ADMIN_USER_ID] = True
        await safe_edit(query,
            f"💰 <b>ᴄᴜꜱᴛᴏᴍ ʀᴇᴡᴀʀᴅ</b>\n\n"
            f"ꜱᴇɴᴅ ᴛʜᴇ ʀᴇᴡᴀʀᴅ ɪɴ <b>PKR</b> (ᴇx: <code>0.005</code>)\n\n"
            f"❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.")


async def _finish_service_upload_from_query(query, data):
    numbers = data["numbers"]
    service_lower = data["service"].lower()
    emoji = SERVICE_EMOJI_MAP.get(data["service"], "🌟")
    provided_reward = data.get("reward", DEFAULT_OTP_REWARD_PKR)
    otp_type = data.get("otp_type", "sms")
    clean_numbers, already_otpd = await asyncio.to_thread(filter_numbers_by_otp_history, numbers)
    added_by_country = {}
    already_existing = 0
    panel_numbers_by_region = {}
    rate_used_by_region = {}
    for num in clean_numbers:
        if await asyncio.to_thread(db_number_exists_in_service, num, service_lower):
            already_existing += 1
            continue
        try:
            rc = phonenumbers.region_code_for_number(phonenumbers.parse(num, None)) or "XX"
        except Exception:
            rc = "XX"
        if rc not in rate_used_by_region:
            existing = await asyncio.to_thread(db_get_existing_reward, rc, service_lower)
            if existing is not None:
                rate_used_by_region[rc] = ("existing", existing)
            else:
                rate_used_by_region[rc] = ("new", provided_reward)
        reward = rate_used_by_region[rc][1]
        await asyncio.to_thread(db_add_numbers, rc, [num], service_lower, reward, otp_type)
        added_by_country.setdefault(rc, []).append(num)
        panel_numbers_by_region.setdefault(rc, []).append(num)
        await add_number_to_buffer(rc, num)
    for rc, nums in panel_numbers_by_region.items():
        if not nums:
            continue
        region_reward = rate_used_by_region.get(rc, ("new", provided_reward))[1]
        _fire_service_push("api/numbers", {
            "action": "bulk_add",
            "numbers": nums,
            "region": rc,
            "country": get_country_name(rc) if rc != "XX" else "",
            "source": service_lower,
            "reward": region_reward,
        })
    total_added = sum(len(v) for v in added_by_country.values())
    type_label = "📞 Voice Call" if otp_type == "voice" else "💬 SMS"
    lines = [
        f"✅ <b>ᴀᴅᴅᴇᴅ ᴛᴏ {emoji} {data['service']}</b>",
        f"📡 <b>OTP Type:</b> {type_label}",
        f"📊 ᴛᴏᴛᴀʟ ᴀᴅᴅᴇᴅ: <code>{total_added}</code>",
    ]
    if already_existing:
        lines.append(f"♻️ ᴇxɪꜱᴛɪɴɢ: <code>{already_existing}</code>")
    if already_otpd:
        lines.append(f"⏭ ꜱᴋɪᴘᴘᴇᴅ (OTP ʙᴇꜰᴏʀᴇ): <code>{len(already_otpd)}</code>")
    if rate_used_by_region:
        lines.append("━━━━━━━━━━━━━━━━━━━━")
        for cc, nums in added_by_country.items():
            label, rate_pkr = rate_used_by_region.get(cc, ("new", provided_reward))
            tag = "♻️ existing" if label == "existing" else "🆕 new"
            lines.append(
                f"{get_flag_emoji(cc)} {esc(get_country_name(cc))}: "
                f"<code>{len(nums)}</code> @ {format_reward_both(rate_pkr)} ({tag})"
            )
    pending_service_upload.pop(ADMIN_USER_ID, None)
    await safe_edit(query, "\n".join(lines))


async def process_custom_reward(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    uid = update.effective_user.id
    if uid != ADMIN_USER_ID:
        return False
    if not upload_reward_waiting.get(uid):
        return False
    text = (update.message.text or "").strip()
    if text.lower() == "/cancel":
        upload_reward_waiting.pop(uid, None)
        pending_service_upload.pop(uid, None)
        await update.message.reply_text("❌ ᴄᴀɴᴄᴇʟʟᴇᴅ.")
        return True
    try:
        reward = float(text)
        if reward <= 0:
            raise ValueError
    except ValueError:
        await update.message.reply_text("❌ Invalid amount. Send a positive number.")
        return True
    upload_reward_waiting.pop(uid, None)
    data = pending_service_upload.get(uid)
    if not data or "service" not in data:
        await update.message.reply_text("⚠️ ꜱᴇꜱꜱɪᴏɴ ᴇxᴘɪʀᴇᴅ.")
        return True
    data["reward"] = reward
    await _process_service_upload_message(update, context, data)
    return True


async def _process_service_upload_message(update, context, data):
    numbers = data["numbers"]
    service_lower = data["service"].lower()
    emoji = SERVICE_EMOJI_MAP.get(data["service"], "🌟")
    provided_reward = data.get("reward", DEFAULT_OTP_REWARD_PKR)
    otp_type = data.get("otp_type", "sms")
    clean_numbers, already_otpd = await asyncio.to_thread(filter_numbers_by_otp_history, numbers)
    added_by_country = {}
    already_existing = 0
    panel_numbers_by_region = {}
    rate_used_by_region = {}
    for num in clean_numbers:
        if await asyncio.to_thread(db_number_exists_in_service, num, service_lower):
            already_existing += 1
            continue
        try:
            rc = phonenumbers.region_code_for_number(phonenumbers.parse(num, None)) or "XX"
        except Exception:
            rc = "XX"
        if rc not in rate_used_by_region:
            existing = await asyncio.to_thread(db_get_existing_reward, rc, service_lower)
            if existing is not None:
                rate_used_by_region[rc] = ("existing", existing)
            else:
                rate_used_by_region[rc] = ("new", provided_reward)
        reward = rate_used_by_region[rc][1]
        await asyncio.to_thread(db_add_numbers, rc, [num], service_lower, reward, otp_type)
        added_by_country.setdefault(rc, []).append(num)
        panel_numbers_by_region.setdefault(rc, []).append(num)
        await add_number_to_buffer(rc, num)
    for rc, nums in panel_numbers_by_region.items():
        if not nums:
            continue
        region_reward = rate_used_by_region.get(rc, ("new", provided_reward))[1]
        _fire_service_push("api/numbers", {
            "action": "bulk_add",
            "numbers": nums,
            "region": rc,
            "country": get_country_name(rc) if rc != "XX" else "",
            "source": service_lower,
            "reward": region_reward,
        })
    total_added = sum(len(v) for v in added_by_country.values())
    type_label = "📞 Voice Call" if otp_type == "voice" else "💬 SMS"
    lines = [
        f"✅ <b>ᴀᴅᴅᴇᴅ ᴛᴏ {emoji} {data['service']}</b>",
        f"📡 <b>OTP Type:</b> {type_label}",
        f"📊 ᴛᴏᴛᴀʟ ᴀᴅᴅᴇᴅ: <code>{total_added}</code>",
    ]
    if already_existing:
        lines.append(f"♻️ ᴇxɪꜱᴛɪɴɢ: <code>{already_existing}</code>")
    if already_otpd:
        lines.append(f"⏭ ꜱᴋɪᴘᴘᴇᴅ (OTP ʙᴇꜰᴏʀᴇ): <code>{len(already_otpd)}</code>")
    if rate_used_by_region:
        lines.append("━━━━━━━━━━━━━━━━━━━━")
        for cc, nums in added_by_country.items():
            label, rate_pkr = rate_used_by_region.get(cc, ("new", provided_reward))
            tag = "♻️ existing" if label == "existing" else "🆕 new"
            lines.append(
                f"{get_flag_emoji(cc)} {esc(get_country_name(cc))}: "
                f"<code>{len(nums)}</code> @ {format_reward_both(rate_pkr)} ({tag})"
            )
    pending_service_upload.pop(ADMIN_USER_ID, None)
    await update.message.reply_text("\n".join(lines), parse_mode="HTML")


async def handle_admin_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_USER_ID:
        return
    document = update.message.document
    file_name = document.file_name or ""
    if not (file_name.lower().endswith(".txt") or document.mime_type == "text/plain"):
        await update.message.reply_text("❌ ꜱɪʀꜰ `.txt` ꜰɪʟᴇ ʙʜᴇᴊᴏ.")
        return
    try:
        file = await document.get_file()
        file_bytes = await file.download_as_bytearray()
        text = file_bytes.decode("utf-8", errors="ignore")
    except Exception as e:
        logger.error(f"Failed to download document: {e}")
        await update.message.reply_text("❌ ꜰɪʟᴇ ᴅᴏᴡɴʟᴏᴀᴅ ꜰᴀɪʟᴇᴅ.")
        return
    numbers = parse_numbers_from_text(text)
    if not numbers:
        await update.message.reply_text("⚠️ ᴋᴏɪ ᴠᴀʟɪᴅ ɴᴜᴍʙᴇʀꜱ ɴᴀʜɪ ᴍɪʟᴇ.")
        return
    pending_service_upload[ADMIN_USER_ID] = {"numbers": list(numbers), "file_name": file_name}
    services = list(SERVICE_EMOJI_MAP.keys())
    keyboard = []
    for srv in services:
        emoji = SERVICE_EMOJI_MAP[srv]
        keyboard.append([btn(f"{emoji} {srv}", callback_data=f"upsrv:{srv}")])
    keyboard.append([btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="upsrv:cancel")])
    await update.message.reply_text(
        f"✅ <b>{len(numbers)} ɴᴜᴍʙᴇʀꜱ ꜰᴏᴜɴᴅ</b>\n\n"
        f"🔽 <b>ꜱᴇʟᴇᴄᴛ ꜱᴇʀᴠɪᴄᴇ:</b>",
        parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))


def parse_numbers_from_text(text: str) -> Set[str]:
    numbers = set()
    tokens = re.split(r'[\s,;]+', text)
    for token in tokens:
        token = token.strip()
        if not token:
            continue
        cleaned = re.sub(r'[^\d+]', '', token)
        digits = cleaned[1:] if cleaned.startswith('+') else cleaned
        if 8 <= len(digits) <= 15:
            normalized = normalize_phone(cleaned)
            if normalized:
                numbers.add(normalized)
    return numbers


async def group_command_redirect(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return
    chat_type = update.effective_chat.type if update.effective_chat else ""
    if chat_type not in ("group", "supergroup"):
        return
    text = update.message.text or ""
    is_cmd = text.startswith("/")
    is_kb = text in REPLY_KB_TEXTS
    if not (is_cmd or is_kb):
        return
    try:
        msg = (
            "🔒 <b>ᴘʟᴇᴀꜱᴇ ᴜꜱᴇ ᴍᴇ ɪɴ ᴘʀɪᴠᴀᴛᴇ ᴅᴍ</b>\n\n"
            "ᴛʜɪꜱ ʙᴏᴛ ᴡᴏʀᴋꜱ ᴏɴʟʏ ɪɴ ᴘʀɪᴠᴀᴛᴇ ᴄʜᴀᴛ.\n"
            "👇 ᴄʟɪᴄᴋ ᴛʜᴇ ʙᴜᴛᴛᴏɴ ʙᴇʟᴏᴡ ᴛᴏ ᴏᴘᴇɴ ɪɴ ᴅᴍ."
        )
        await update.message.reply_text(
            msg, parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([
                [btn_ok("🤖 ᴏᴘᴇɴ ɪɴ ᴅᴍ", url=f"{BOT_URL}?start=start")]
            ])
        )
    except Exception as e:
        logger.error(f"Group command redirect error: {e}")
    raise ApplicationHandlerStop


def _mask_exchange_phone(phone: str) -> str:
    digits = re.sub(r"\D", "", phone or "")
    if len(digits) < 8:
        return phone
    cc = digits[:2] if not digits.startswith("1") else digits[:1]
    national = digits[len(cc):]
    if len(national) < 4:
        return f"+{cc}**"
    return f"+{cc}{national[:2]}xxx"


async def _get_exchange_service_keyboard(prefix_cb: str, back_cb: str, filter_services=None) -> InlineKeyboardMarkup:
    kb = []
    row = []
    for svc in EXCHANGE_SERVICES:
        if filter_services and svc not in filter_services:
            continue
        emoji = SERVICE_EMOJI_MAP.get(svc, "🌟")
        row.append(btn_pri(f"{emoji} {svc}", callback_data=f"{prefix_cb}:{svc}"))
        if len(row) >= 2:
            kb.append(row)
            row = []
    if row:
        kb.append(row)
    kb.append([btn_bad("🔙 ʙᴀᴄᴋ", callback_data=back_cb)])
    return InlineKeyboardMarkup(kb)


async def exchange_panel_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    if q:
        await q.answer()
    uid = q.from_user.id if q else update.effective_user.id
    if not await asyncio.to_thread(db_is_exchange_worker, uid):
        target = q.message if q else update.message
        try:
            await target.reply_text("❌ ʏᴏᴜ ᴀʀᴇ ɴᴏᴛ ᴀɴ ᴇxᴄʜᴀɴɢᴇ ᴡᴏʀᴋᴇʀ.")
        except Exception:
            pass
        return
    numbers = await asyncio.to_thread(db_get_worker_exchange_numbers, uid)
    active = await asyncio.to_thread(db_get_worker_active_requests, uid)
    text = (
        f"🎛 <b>ᴇxᴄʜᴀɴɢᴇ ᴘᴀɴᴇʟ</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"📞 <b>ʏᴏᴜʀ ɴᴜᴍʙᴇʀꜱ:</b> <code>{len(numbers)}</code>\n"
        f"📥 <b>ᴘᴇɴᴅɪɴɢ ʀᴇǫᴜᴇꜱᴛꜱ:</b> <code>{len(active)}</code>\n\n"
        f"👇 <b>ᴄʜᴏᴏꜱᴇ ᴀᴄᴛɪᴏɴ:</b>"
    )
    kb = [
        [btn_ok("➕ ᴀᴅᴅ ɴᴜᴍʙᴇʀ", callback_data="exch_add_start")],
        [btn_pri("📋 ᴍʏ ɴᴜᴍʙᴇʀꜱ", callback_data="exch_my_numbers")],
        [btn_pri("📥 ʀᴇQᴜᴇꜱᴛꜱ", callback_data="exch_requests")],
        [btn_bad("🔙 ᴍᴀɪɴ ᴍᴇɴᴜ", callback_data="joined")],
    ]
    markup = InlineKeyboardMarkup(kb)
    if q:
        await safe_edit(q, text, reply_markup=markup)
    else:
        await update.message.reply_text(text, parse_mode="HTML", reply_markup=markup)


async def exchange_add_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    exchange_worker_add_state[uid] = {"step": "phone"}
    await safe_edit(q,
        "➕ <b>ᴀᴅᴅ ɴᴜᴍʙᴇʀ — ꜱᴛᴇᴘ 1/3</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "📞 ꜱᴇɴᴅ ᴛʜᴇ <b>ᴘʜᴏɴᴇ ɴᴜᴍʙᴇʀ</b> (ᴡɪᴛʜ ᴄᴏᴜɴᴛʀʏ ᴄᴏᴅᴇ)\n\n"
        "ᴇxᴀᴍᴘʟᴇ: <code>+919876543210</code>\n"
        "🌍 ᴄᴏᴜɴᴛʀʏ ᴡɪʟʟ ʙᴇ ᴀᴜᴛᴏ-ᴅᴇᴛᴇᴄᴛᴇᴅ\n\n"
        "❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.",
        reply_markup=InlineKeyboardMarkup([[btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="exch_cancel")]]))


async def exchange_add_service_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    if uid not in exchange_worker_add_state:
        await safe_edit(q, "❌ ꜱᴇꜱꜱɪᴏɴ ᴇxᴘɪʀᴇᴅ.")
        return
    service = q.data.split(":", 1)[1]
    if service == "Other":
        exchange_worker_add_state[uid]["service_other"] = True
        exchange_worker_add_state[uid]["step"] = "service_other_name"
        await safe_edit(q,
            "🌟 <b>OTHER SERVICE</b>\n\n"
            "📝 ꜱᴇɴᴅ ᴛʜᴇ <b>ᴘʟᴀᴛꜰᴏʀᴍ ɴᴀᴍᴇ</b>\n\n"
            "❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.",
            reply_markup=InlineKeyboardMarkup([[btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="exch_cancel")]]))
        return
    exchange_worker_add_state[uid]["service"] = service
    exchange_worker_add_state[uid]["step"] = "quantity"
    emoji = SERVICE_EMOJI_MAP.get(service, "🌟")
    await safe_edit(q,
        f"➕ <b>ᴀᴅᴅ ɴᴜᴍʙᴇʀ — ꜱᴛᴇᴘ 3/3</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{emoji} <b>ꜱᴇʀᴠɪᴄᴇ:</b> {service}\n\n"
        f"🔢 ꜱᴇɴᴅ <b>Qᴜᴀɴᴛɪᴛʏ</b> (ᴇx: <code>1</code>)\n\n"
        f"❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.",
        reply_markup=InlineKeyboardMarkup([[btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="exch_cancel")]]))


async def exchange_my_numbers_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    numbers = await asyncio.to_thread(db_get_worker_exchange_numbers, uid)
    if not numbers:
        await safe_edit(q,
            "📋 <b>ᴍʏ ɴᴜᴍʙᴇʀꜱ</b>\n\n❌ ʏᴏᴜ ʜᴀᴠᴇɴ'ᴛ ᴀᴅᴅᴇᴅ ᴀɴʏ ɴᴜᴍʙᴇʀꜱ ʏᴇᴛ.",
            reply_markup=InlineKeyboardMarkup([[btn_pri("🔙 ʙᴀᴄᴋ", callback_data="exchange_panel")]]))
        return
    text = f"📋 <b>ᴍʏ ɴᴜᴍʙᴇʀꜱ ({len(numbers)})</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
    kb = []
    for num_id, country, cc, svc, phone, qty in numbers:
        flag = get_flag_emoji(cc) if cc else "🌍"
        emoji = SERVICE_EMOJI_MAP.get(svc, "🌟")
        masked = _mask_exchange_phone(phone)
        text += f"{flag} <b>{esc(country)}</b> • {emoji} {esc(svc)}\n<code>{masked}</code> — Qty: <b>{qty}</b>\n\n"
        kb.append([btn_bad(f"🗑 {flag} {country} • {svc} — {masked}", callback_data=f"exch_del:{num_id}")])
    kb.append([btn_pri("🔙 ʙᴀᴄᴋ", callback_data="exchange_panel")])
    await safe_edit(q, text, reply_markup=InlineKeyboardMarkup(kb))


async def exchange_delete_number_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    num_id = int(q.data.split(":")[1])
    ok = await asyncio.to_thread(db_remove_exchange_number, num_id, uid)
    if ok:
        await q.answer("✅ Deleted", show_alert=True)
    else:
        await q.answer("❌ Not found", show_alert=True)
    await exchange_my_numbers_callback(update, context)


async def exchange_requests_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    reqs = await asyncio.to_thread(db_get_worker_active_requests, uid)
    if not reqs:
        await safe_edit(q,
            "📥 <b>ʀᴇQᴜᴇꜱᴛꜱ</b>\n\n❌ ɴᴏ ᴀᴄᴛɪᴠᴇ ʀᴇǫᴜᴇꜱᴛꜱ.",
            reply_markup=InlineKeyboardMarkup([[btn_pri("🔙 ʙᴀᴄᴋ", callback_data="exchange_panel")]]))
        return
    text = f"📥 <b>ᴀᴄᴛɪᴠᴇ ʀᴇǫᴜᴇꜱᴛꜱ ({len(reqs)})</b>\n\n"
    kb = []
    for r in reqs[:15]:
        req_id = r[0]
        user_id = r[1]
        status = r[10]
        status_lbl = EXCHANGE_STATUS.get(status, status)
        text += f"🆔 #{req_id} • User <code>{user_id}</code>\n{status_lbl}\n\n"
        kb.append([btn_pri(f"👁 ᴠɪᴇᴡ #{req_id}", callback_data=f"exch_req_view:{req_id}")])
    kb.append([btn_pri("🔙 ʙᴀᴄᴋ", callback_data="exchange_panel")])
    await safe_edit(q, text, reply_markup=InlineKeyboardMarkup(kb))


async def exchange_view_request_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    req_id = int(q.data.split(":")[1])
    r = await asyncio.to_thread(db_get_exchange_request, req_id)
    if not r or r[2] != uid:
        await safe_edit(q, "❌ ɴᴏᴛ ꜰᴏᴜɴᴅ.")
        return
    status = r[10]
    step1_2fa = r[11] if len(r) > 11 else None
    step2_2fa = r[12] if len(r) > 12 else None
    text = (
        f"📋 <b>ʀᴇQᴜᴇꜱᴛ #{req_id}</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"👤 <b>ᴜꜱᴇʀ ɪᴅ:</b> <code>{r[1]}</code>\n"
        f"📤 <b>ɢɪᴠɪɴɢ:</b> {esc(r[4])}\n"
        f"📥 <b>ᴡᴀɴᴛɪɴɢ:</b> {esc(r[5])}\n\n"
        f"📞 <b>ʏᴏᴜʀ ɴᴜᴍʙᴇʀ:</b> <code>{esc(_mask_exchange_phone(r[6] or 'N/A'))}</code>\n"
        f"📞 <b>ᴜꜱᴇʀ ɴᴜᴍʙᴇʀ:</b> <code>{esc(_mask_exchange_phone(r[7] or 'N/A'))}</code>\n\n"
        f"🔐 <b>ꜱᴛᴇᴘ 1 OTP:</b> <code>{esc(r[8] or '-')}</code>\n"
        f"🔐 <b>ꜱᴛᴇᴘ 2 OTP:</b> <code>{esc(r[9] or '-')}</code>\n"
        f"🔑 <b>ꜱᴛᴇᴘ 1 2FA:</b> <code>{esc(step1_2fa or '-')}</code>\n"
        f"🔑 <b>ꜱᴛᴇᴘ 2 2FA:</b> <code>{esc(step2_2fa or '-')}</code>\n\n"
        f"📊 <b>ꜱᴛᴀᴛᴜꜱ:</b> {EXCHANGE_STATUS.get(status, status)}\n"
    )
    kb = []
    if status == "pending_worker_accept":
        kb.append([btn_ok("✅ ᴀᴄᴄᴇᴘᴛ", callback_data=f"exch_accept:{req_id}"),
                   btn_bad("❌ ᴅᴇᴄʟɪɴᴇ", callback_data=f"exch_decline:{req_id}")])
    elif status == "awaiting_worker_otp_request":
        kb.append([btn_ok("🔐 ʀᴇǫᴜᴇꜱᴛ OTP", callback_data=f"exch_reqotp:{req_id}")])
    elif status == "awaiting_worker_approval":
        kb.append([btn_ok("✅ ᴀᴘᴘʀᴏᴠᴇ OTP", callback_data=f"exch_approveotp:{req_id}"),
                   btn_bad("❌ ʀᴇᴊᴇᴄᴛ", callback_data=f"exch_rejectotp:{req_id}")])
    elif status == "step2_awaiting_worker_number":
        kb.append([btn_ok("📞 ꜱᴇɴᴅ ɴᴜᴍʙᴇʀ", callback_data=f"exch_sendstep2num:{req_id}")])
    elif status == "step2_awaiting_worker_otp":
        kb.append([btn_ok("🔐 ꜱᴇɴᴅ OTP", callback_data=f"exch_step2otp:{req_id}")])
    elif status == "step2_2fa_ask_worker":
        kb.append([btn_ok("✅ ʏᴇꜱ 2FA", callback_data=f"exch_2fa_step2_yes:{req_id}"),
                   btn_bad("❌ ɴᴏ 2FA", callback_data=f"exch_2fa_step2_no:{req_id}")])
    elif status == "step2_2fa_worker_password":
        kb.append([btn_ok("🔑 ꜱᴇɴᴅ ᴘᴀꜱꜱᴡᴏʀᴅ", callback_data=f"exch_step2pw:{req_id}")])
    kb.append([btn_pri("🔙 ʙᴀᴄᴋ", callback_data="exch_requests")])
    await safe_edit(q, text, reply_markup=InlineKeyboardMarkup(kb))


async def _complete_exchange_rewards(r):
    try:
        user_id = r[1]
        worker_id = r[2]
        await asyncio.to_thread(add_user_balance_pkr, user_id, EXCHANGE_REWARD_PKR)
        if worker_id != ADMIN_USER_ID:
            await asyncio.to_thread(add_user_balance_pkr, worker_id, EXCHANGE_REWARD_PKR)
        for uid in (user_id, worker_id):
            try:
                cur = await asyncio.to_thread(get_user_currency, uid)
                reward_display = format_amount(EXCHANGE_REWARD_PKR, cur)
                await get_bot().send_message(
                    chat_id=uid,
                    text=f"💰 <b>ᴇxᴄʜᴀɴɢᴇ ʀᴇᴡᴀʀᴅ:</b> +{esc(reward_display)}",
                    parse_mode="HTML",
                )
            except Exception:
                pass
    except Exception as e:
        logger.error(f"Exchange rewards failed: {e}")


async def exchange_accept_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    req_id = int(q.data.split(":")[1])
    r = await asyncio.to_thread(db_get_exchange_request, req_id)
    if not r or r[2] != uid or r[10] != "pending_worker_accept":
        await safe_edit(q, "❌ ɪɴᴠᴀʟɪᴅ ʀᴇǫᴜᴇꜱᴛ.")
        return
    await asyncio.to_thread(db_update_exchange_request, req_id, status="awaiting_user_number")
    user_id = r[1]
    try:
        await get_bot().send_message(
            chat_id=user_id,
            text=(
                f"✅ <b>ᴇxᴄʜᴀɴɢᴇ ᴀᴄᴄᴇᴘᴛᴇᴅ!</b>\n\n"
                f"🆔 Request: <code>#{req_id}</code>\n\n"
                f"📤 ᴘʟᴇᴀꜱᴇ ꜱᴇɴᴅ ʏᴏᴜʀ <b>{esc(r[4])}</b> ɴᴜᴍʙᴇʀ ɴᴏᴡ.\n"
                f"ᴛʜɪꜱ ɴᴜᴍʙᴇʀ ᴡɪʟʟ ʙᴇ ᴛᴇꜱᴛᴇᴅ ʙʏ ᴛʜᴇ ᴀᴅᴍɪɴ.\n\n"
                f"⚠️ <b>NOTE:</b> Once step 1 is verified, cancellation is not possible.\n\n"
                f"❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ (before step 1 is verified)."
            ),
            parse_mode="HTML"
        )
    except Exception:
        pass
    exchange_user_state[user_id] = {"step": "user_number", "req_id": req_id}
    await safe_edit(q, f"✅ ᴀᴄᴄᴇᴘᴛᴇᴅ. ᴡᴀɪᴛɪɴɢ ꜰᴏʀ ᴜꜱᴇʀ ɴᴜᴍʙᴇʀ.")


async def exchange_decline_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    req_id = int(q.data.split(":")[1])
    r = await asyncio.to_thread(db_get_exchange_request, req_id)
    if not r or r[2] != uid:
        await safe_edit(q, "❌ ɪɴᴠᴀʟɪᴅ.")
        return
    await asyncio.to_thread(db_update_exchange_request, req_id, status="declined")
    try:
        await get_bot().send_message(
            chat_id=r[1],
            text=f"❌ ᴇxᴄʜᴀɴɢᴇ ʀᴇǫᴜᴇꜱᴛ <code>#{req_id}</code> ᴅᴇᴄʟɪɴᴇᴅ ʙʏ ᴀᴅᴍɪɴ.",
            parse_mode="HTML"
        )
    except Exception:
        pass
    await safe_edit(q, "✅ ᴅᴇᴄʟɪɴᴇᴅ.")


async def exchange_request_otp_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    req_id = int(q.data.split(":")[1])
    r = await asyncio.to_thread(db_get_exchange_request, req_id)
    if not r or r[2] != uid or r[10] != "awaiting_worker_otp_request":
        await safe_edit(q, "❌ ɪɴᴠᴀʟɪᴅ.")
        return
    await asyncio.to_thread(db_update_exchange_request, req_id, status="awaiting_user_otp_entry")
    exchange_user_state[r[1]] = {"step": "user_otp", "req_id": req_id}
    try:
        await get_bot().send_message(
            chat_id=r[1],
            text=(
                f"📥 <b>ᴇɴᴛᴇʀ OTP</b>\n\n"
                f"🆔 Request: <code>#{req_id}</code>\n\n"
                f"ᴀᴅᴍɪɴ ɴᴇ ʏᴏᴜʀ <b>{esc(r[4])}</b> ɴᴜᴍʙᴇʀ ᴘᴀʀ OTP ʙʜᴇᴊᴀ ʜᴀɪ.\n"
                f"ᴘʟᴇᴀꜱᴇ ᴇɴᴛᴇʀ ᴛʜᴀᴛ OTP ɴᴏᴡ.\n\n"
                f"❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ."
            ),
            parse_mode="HTML"
        )
    except Exception:
        pass
    await safe_edit(q, "✅ OTP ʀᴇǫᴜᴇꜱᴛᴇᴅ ꜰʀᴏᴍ ᴜꜱᴇʀ.")


async def exchange_approve_otp_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    req_id = int(q.data.split(":")[1])
    r = await asyncio.to_thread(db_get_exchange_request, req_id)
    if not r or r[2] != uid or r[10] != "awaiting_worker_approval":
        await safe_edit(q, "❌ ɪɴᴠᴀʟɪᴅ.")
        return
    await asyncio.to_thread(db_update_exchange_request, req_id, status="step1_2fa_ask_user")
    exchange_user_state[r[1]] = {"step": "step1_2fa_ask", "req_id": req_id}
    try:
        await get_bot().send_message(
            chat_id=r[1],
            text=(
                f"✅ <b>ꜱᴛᴇᴘ 1 OTP ᴀᴘᴘʀᴏᴠᴇᴅ!</b>\n\n"
                f"🆔 Request: <code>#{req_id}</code>\n\n"
                f"🔐 <b>Question:</b> ᴅᴏᴇꜱ ʏᴏᴜʀ <b>{esc(r[4])}</b> ɴᴜᴍʙᴇʀ ʜᴀᴠᴇ <b>2-ꜱᴛᴇᴘ ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ</b>?\n\n"
                f"⚠️ ᴏɴᴄᴇ ʏᴏᴜ ᴀɴꜱᴡᴇʀ, ᴄᴀɴᴄᴇʟʟᴀᴛɪᴏɴ ɪꜱ <b>NOT</b> ᴘᴏꜱꜱɪʙʟᴇ."
            ),
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([
                [btn_ok("✅ ʏᴇꜱ (ʜᴀꜱ 2FA)", callback_data=f"u_2fa_step1_yes:{req_id}")],
                [btn_bad("❌ ɴᴏ (ꜱᴋɪᴘ)", callback_data=f"u_2fa_step1_no:{req_id}")],
            ])
        )
    except Exception:
        pass
    await safe_edit(q,
        f"✅ OTP ᴀᴘᴘʀᴏᴠᴇᴅ!\n\n"
        f"🔐 ᴡᴀɪᴛɪɴɢ ꜰᴏʀ ᴜꜱᴇʀ 2FA ᴄʜᴏɪᴄᴇ...\n"
        f"⚠️ <b>Step 1 is now locked - no cancellation possible.</b>")


async def exchange_reject_otp_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    req_id = int(q.data.split(":")[1])
    r = await asyncio.to_thread(db_get_exchange_request, req_id)
    if not r or r[2] != uid:
        return
    if r[10] not in ("awaiting_worker_approval",):
        await q.answer("Cannot reject at this stage", show_alert=True)
        return
    await asyncio.to_thread(db_update_exchange_request, req_id, status="cancelled")
    exchange_user_state.pop(r[1], None)
    try:
        await get_bot().send_message(
            chat_id=r[1],
            text=f"❌ OTP ʀᴇᴊᴇᴄᴛᴇᴅ. Exchange <code>#{req_id}</code> ᴄᴀɴᴄᴇʟʟᴇᴅ.",
            parse_mode="HTML"
        )
    except Exception:
        pass
    await safe_edit(q, "❌ ʀᴇᴊᴇᴄᴛᴇᴅ.")


async def user_2fa_step1_choice_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    parts = q.data.split(":")
    choice = parts[0]
    req_id = int(parts[1])
    r = await asyncio.to_thread(db_get_exchange_request, req_id)
    if not r or r[1] != uid or r[10] != "step1_2fa_ask_user":
        await safe_edit(q, "❌ ɪɴᴠᴀʟɪᴅ.")
        return
    if choice == "u_2fa_step1_yes":
        await asyncio.to_thread(db_update_exchange_request, req_id, status="step1_2fa_user_password")
        exchange_user_state[uid] = {"step": "step1_2fa_password", "req_id": req_id}
        await safe_edit(q,
            f"🔐 <b>2FA PASSWORD</b>\n\n"
            f"🆔 Request: <code>#{req_id}</code>\n\n"
            f"📝 ꜱᴇɴᴅ ᴛʜᴇ <b>2-ꜱᴛᴇᴘ ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ ᴘᴀꜱꜱᴡᴏʀᴅ</b> ꜰᴏʀ ʏᴏᴜʀ ɴᴜᴍʙᴇʀ.\n\n"
            f"❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.")
    else:
        await asyncio.to_thread(db_update_exchange_request, req_id, status="step2_awaiting_worker_number", step1_2fa=None)
        exchange_user_state.pop(uid, None)
        await safe_edit(q,
            f"✅ <b>ꜱᴛᴇᴘ 1 ᴄᴏᴍᴘʟᴇᴛᴇ!</b>\n\n"
            f"🆔 Request: <code>#{req_id}</code>\n\n"
            f"📥 ᴀᴅᴍɪɴ ɴᴏᴡ ɴᴇᴇᴅꜱ ᴛᴏ ꜱᴇɴᴅ ᴛʜᴇ <b>{esc(r[5])}</b> ɴᴜᴍʙᴇʀ...\n\n"
            f"⚠️ <b>ᴛʜɪꜱ ᴇxᴄʜᴀɴɢᴇ ɪꜱ ɴᴏᴡ ʟᴏᴄᴋᴇᴅ.</b>")
        try:
            await get_bot().send_message(
                chat_id=r[2],
                text=(
                    f"✅ <b>ꜱᴛᴇᴘ 1 ᴄᴏᴍᴘʟᴇᴛᴇ - 2FA ꜱᴋɪᴘᴘᴇᴅ</b>\n\n"
                    f"🆔 Request: <code>#{req_id}</code>\n\n"
                    f"📞 ᴘʟᴇᴀꜱᴇ ꜱᴇɴᴅ ᴛʜᴇ <b>{esc(r[5])}</b> ɴᴜᴍʙᴇʀ ᴛᴏ ɢɪᴠᴇ ᴛᴏ ᴜꜱᴇʀ.\n\n"
                    f"⚠️ <b>ᴛʜɪꜱ ᴇxᴄʜᴀɴɢᴇ ɪꜱ ɴᴏᴡ ʟᴏᴄᴋᴇᴅ.</b>"
                ),
                parse_mode="HTML",
                reply_markup=InlineKeyboardMarkup([
                    [btn_ok("📞 ꜱᴇɴᴅ ɴᴜᴍʙᴇʀ", callback_data=f"exch_sendstep2num:{req_id}")]
                ])
            )
        except Exception:
            pass


async def user_2fa_step1_password_input(update, context, state) -> bool:
    uid = update.effective_user.id
    text = (update.message.text or "").strip()
    req_id = state["req_id"]
    r = await asyncio.to_thread(db_get_exchange_request, req_id)
    if not r or r[10] != "step1_2fa_user_password":
        exchange_user_state.pop(uid, None)
        await update.message.reply_text("❌ Invalid state.", reply_markup=await get_main_reply_keyboard_async(uid))
        return True
    if text.lower() == "/cancel":
        exchange_user_state.pop(uid, None)
        await update.message.reply_text("❌ Cancelled.", reply_markup=await get_main_reply_keyboard_async(uid))
        return True
    await asyncio.to_thread(db_update_exchange_request, req_id, step1_2fa=text, status="step2_awaiting_worker_number")
    exchange_user_state.pop(uid, None)
    await update.message.reply_text(
        f"✅ <b>2FA PASSWORD SAVED</b>\n\n"
        f"🆔 Request: <code>#{req_id}</code>\n\n"
        f"📥 ᴀᴅᴍɪɴ ɴᴏᴡ ɴᴇᴇᴅꜱ ᴛᴏ ꜱᴇɴᴅ ᴛʜᴇ <b>{esc(r[5])}</b> ɴᴜᴍʙᴇʀ...\n\n"
        f"⚠️ <b>ᴛʜɪꜱ ᴇxᴄʜᴀɴɢᴇ ɪꜱ ɴᴏᴡ ʟᴏᴄᴋᴇᴅ.</b>",
        parse_mode="HTML",
        reply_markup=await get_main_reply_keyboard_async(uid)
    )
    try:
        await get_bot().send_message(
            chat_id=r[2],
            text=(
                f"✅ <b>ꜱᴛᴇᴘ 1 ᴄᴏᴍᴘʟᴇᴛᴇ (2FA)</b>\n\n"
                f"🆔 Request: <code>#{req_id}</code>\n"
                f"🔑 2FA: <code>{esc(text)}</code>\n\n"
                f"📞 ᴘʟᴇᴀꜱᴇ ꜱᴇɴᴅ ᴛʜᴇ <b>{esc(r[5])}</b> ɴᴜᴍʙᴇʀ.\n\n"
                f"⚠️ <b>ᴛʜɪꜱ ᴇxᴄʜᴀɴɢᴇ ɪꜱ ɴᴏᴡ ʟᴏᴄᴋᴇᴅ.</b>"
            ),
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([
                [btn_ok("📞 ꜱᴇɴᴅ ɴᴜᴍʙᴇʀ", callback_data=f"exch_sendstep2num:{req_id}")]
            ])
        )
    except Exception:
        pass
    return True


async def exchange_send_step2_number_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    req_id = int(q.data.split(":")[1])
    r = await asyncio.to_thread(db_get_exchange_request, req_id)
    if not r or r[2] != uid or r[10] != "step2_awaiting_worker_number":
        await safe_edit(q, "❌ ɪɴᴠᴀʟɪᴅ.")
        return
    exchange_worker_add_state[uid] = {"step": "step2_worker_number", "req_id": req_id}
    await safe_edit(q,
        f"📞 <b>ꜱᴛᴇᴘ 2 — ꜱᴇɴᴅ ɴᴜᴍʙᴇʀ</b>\n\n"
        f"🆔 Request: <code>#{req_id}</code>\n\n"
        f"📝 ꜱᴇɴᴅ ᴛʜᴇ <b>{esc(r[5])}</b> ɴᴜᴍʙᴇʀ ᴛᴏ ɢɪᴠᴇ ᴛᴏ ᴜꜱᴇʀ.\n\n"
        f"❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.")


async def exchange_step2_otp_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    req_id = int(q.data.split(":")[1])
    r = await asyncio.to_thread(db_get_exchange_request, req_id)
    if not r or r[2] != uid or r[10] != "step2_awaiting_worker_otp":
        await safe_edit(q, "❌ ɪɴᴠᴀʟɪᴅ.")
        return
    exchange_worker_add_state[uid] = {"step": "step2_worker_otp", "req_id": req_id}
    await safe_edit(q,
        f"🔐 <b>ꜱᴛᴇᴘ 2 — ꜱᴇɴᴅ OTP</b>\n\n"
        f"🆔 Request: <code>#{req_id}</code>\n\n"
        f"📝 ꜱᴇɴᴅ ᴛʜᴇ OTP ʏᴏᴜ ʀᴇᴄᴇɪᴠᴇᴅ ᴏɴ ᴛʜᴇ ɴᴜᴍʙᴇʀ.\n\n"
        f"❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.")


async def exchange_step2_password_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    req_id = int(q.data.split(":")[1])
    r = await asyncio.to_thread(db_get_exchange_request, req_id)
    if not r or r[2] != uid or r[10] != "step2_2fa_worker_password":
        await safe_edit(q, "❌ ɪɴᴠᴀʟɪᴅ.")
        return
    exchange_worker_add_state[uid] = {"step": "step2_worker_2fa_password", "req_id": req_id}
    await safe_edit(q,
        f"🔑 <b>ꜱᴛᴇᴘ 2 — ꜱᴇɴᴅ 2FA ᴘᴀꜱꜱᴡᴏʀᴅ</b>\n\n"
        f"🆔 Request: <code>#{req_id}</code>\n\n"
        f"📝 ꜱᴇɴᴅ ᴛʜᴇ <b>2-ꜱᴛᴇᴘ ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ ᴘᴀꜱꜱᴡᴏʀᴅ</b> ꜰᴏʀ ʏᴏᴜʀ ɴᴜᴍʙᴇʀ.\n\n"
        f"❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.")


async def exchange_step2_2fa_choice_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    parts = q.data.split(":")
    choice = parts[0]
    req_id = int(parts[1])
    r = await asyncio.to_thread(db_get_exchange_request, req_id)
    if not r or r[2] != uid or r[10] != "step2_2fa_ask_worker":
        await safe_edit(q, "❌ ɪɴᴠᴀʟɪᴅ.")
        return
    if choice == "exch_2fa_step2_yes":
        await asyncio.to_thread(db_update_exchange_request, req_id, status="step2_2fa_worker_password")
        exchange_worker_add_state[uid] = {"step": "step2_worker_2fa_password", "req_id": req_id}
        await safe_edit(q,
            f"🔑 <b>2FA PASSWORD</b>\n\n"
            f"🆔 Request: <code>#{req_id}</code>\n\n"
            f"📝 ꜱᴇɴᴅ ᴛʜᴇ <b>2-ꜱᴛᴇᴘ ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ ᴘᴀꜱꜱᴡᴏʀᴅ</b>.\n\n"
            f"❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.")
    else:
        await asyncio.to_thread(db_update_exchange_request, req_id, status="completed")
        await asyncio.to_thread(db_decrement_exchange_quantity, r[3])
        await _complete_exchange_rewards(r)
        try:
            await get_bot().send_message(
                chat_id=r[1],
                text=(
                    f"🎉 <b>ᴇxᴄʜᴀɴɢᴇ ᴄᴏᴍᴘʟᴇᴛᴇ!</b>\n\n"
                    f"🆔 Request: <code>#{req_id}</code>\n"
                    f"📞 ɴᴜᴍʙᴇʀ: <code>{esc(_mask_exchange_phone(r[6] or ''))}</code>\n"
                    f"ᴛʜᴀɴᴋ ʏᴏᴜ ꜰᴏʀ ᴛʀᴀᴅɪɴɢ!"
                ),
                parse_mode="HTML"
            )
        except Exception:
            pass
        await safe_edit(q, "🎉 ᴇxᴄʜᴀɴɢᴇ ᴄᴏᴍᴘʟᴇᴛᴇ!")


async def exchange_cancel_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    exchange_worker_add_state.pop(uid, None)
    exchange_user_state.pop(uid, None)
    await safe_edit(q, "❌ ᴄᴀɴᴄᴇʟʟᴇᴅ.")


async def user_exchange_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if await is_maintenance_block(update, context):
        return
    if not await ensure_joined(update, context):
        return
    active = await asyncio.to_thread(db_get_user_active_exchange, uid)
    if active:
        status_lbl = EXCHANGE_STATUS.get(active[10], active[10])
        await update.message.reply_text(
            f"⏳ <b>ʏᴏᴜ ʜᴀᴠᴇ ᴀɴ ᴀᴄᴛɪᴠᴇ ᴇxᴄʜᴀɴɢᴇ</b>\n\n"
            f"🆔 Request: <code>#{active[0]}</code>\n"
            f"📊 Status: {status_lbl}",
            parse_mode="HTML",
            reply_markup=await get_main_reply_keyboard_async(uid)
        )
        return
    exchange_user_state[uid] = {"step": "given_service"}
    await update.message.reply_text(
        "🔄 <b>ᴇxᴄʜᴀɴɢᴇ ɴᴜᴍʙᴇʀ — ꜱᴛᴇᴘ 1/4</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "📤 <b>ᴡʜᴀᴛ ꜱᴇʀᴠɪᴄᴇ ᴀʀᴇ ʏᴏᴜ ɢɪᴠɪɴɢ?</b>\n"
        "ꜱᴇʟᴇᴄᴛ ᴛʜᴇ ꜱᴇʀᴠɪᴄᴇ ᴡʜᴏꜱᴇ ɴᴜᴍʙᴇʀ ʏᴏᴜ'ʟʟ ᴘʀᴏᴠɪᴅᴇ.",
        parse_mode="HTML",
        reply_markup=await _get_exchange_service_keyboard("uex_given", "joined")
    )


async def user_exchange_given_service_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    if uid not in exchange_user_state:
        await safe_edit(q, "❌ ꜱᴇꜱꜱɪᴏɴ ᴇxᴘɪʀᴇᴅ.")
        return
    service = q.data.split(":", 1)[1]
    if service == "Other":
        exchange_user_state[uid]["given_other"] = True
        exchange_user_state[uid]["step"] = "given_other_name"
        await safe_edit(q,
            "🌟 <b>OTHER SERVICE</b>\n\n"
            "📝 ꜱᴇɴᴅ ᴛʜᴇ <b>ᴘʟᴀᴛꜰᴏʀᴍ ɴᴀᴍᴇ</b> ʏᴏᴜ ᴀʀᴇ ɢɪᴠɪɴɢ\n\n"
            "❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.",
            reply_markup=InlineKeyboardMarkup([[btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="uex_cancel")]]))
        return
    exchange_user_state[uid]["given_service"] = service
    exchange_user_state[uid]["step"] = "wanted_service"
    emoji = SERVICE_EMOJI_MAP.get(service, "🌟")
    await safe_edit(q,
        f"🔄 <b>ᴇxᴄʜᴀɴɢᴇ ɴᴜᴍʙᴇʀ — ꜱᴛᴇᴘ 2/4</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"📤 <b>ɢɪᴠɪɴɢ:</b> {emoji} {service}\n\n"
        f"📥 <b>ᴡʜᴀᴛ ꜱᴇʀᴠɪᴄᴇ ᴅᴏ ʏᴏᴜ ᴡᴀɴᴛ?</b>\n"
        f"<i>ᴀʟʟ ꜱᴇʀᴠɪᴄᴇꜱ ꜱʜᴏᴡɴ ɪɴᴄʟᴜᴅɪɴɢ {service}</i>",
        reply_markup=await _get_exchange_service_keyboard("uex_wanted", "uex_cancel")
    )


async def user_exchange_wanted_service_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    if uid not in exchange_user_state:
        await safe_edit(q, "❌ ꜱᴇꜱꜱɪᴏɴ ᴇxᴘɪʀᴇᴅ.")
        return
    service = q.data.split(":", 1)[1]
    if service == "Other":
        exchange_user_state[uid]["wanted_other"] = True
        exchange_user_state[uid]["step"] = "wanted_other_name"
        await safe_edit(q,
            "🌟 <b>OTHER SERVICE</b>\n\n"
            "📝 ꜱᴇɴᴅ ᴛʜᴇ <b>ᴘʟᴀᴛꜰᴏʀᴍ ɴᴀᴍᴇ</b> ʏᴏᴜ ᴡᴀɴᴛ\n\n"
            "❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.",
            reply_markup=InlineKeyboardMarkup([[btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data="uex_cancel")]]))
        return
    exchange_user_state[uid]["wanted_service"] = service
    given = exchange_user_state[uid]["given_service"]
    countries = await asyncio.to_thread(db_get_exchange_countries, given, service)
    if not countries:
        await safe_edit(q,
            f"❌ ɴᴏ ᴇxᴄʜᴀɴɢᴇ ɴᴜᴍʙᴇʀꜱ ᴀᴠᴀɪʟᴀʙʟᴇ ꜰᴏʀ {service} ʀɪɢʜᴛ ɴᴏᴡ.",
            reply_markup=InlineKeyboardMarkup([[btn_bad("🔙 ʙᴀᴄᴋ", callback_data="uex_back_wanted")]]))
        return
    exchange_user_state[uid]["step"] = "country"
    kb = []
    for cc, info in countries.items():
        flag = get_flag_emoji(cc) if cc else "🌍"
        kb.append([btn_pri(
            f"{flag} {info['country']} • {info['qty']}",
            callback_data=f"uex_country:{cc}"
        )])
    kb.append([btn_bad("🔙 ʙᴀᴄᴋ", callback_data="uex_cancel")])
    emoji = SERVICE_EMOJI_MAP.get(service, "🌟")
    await safe_edit(q,
        f"🔄 <b>ꜱᴛᴇᴘ 3/4</b>\n"
        f"📥 <b>ᴡᴀɴᴛɪɴɢ:</b> {emoji} {service}\n\n"
        f"🌍 <b>ꜱᴇʟᴇᴄᴛ ᴄᴏᴜɴᴛʀʏ:</b>",
        reply_markup=InlineKeyboardMarkup(kb)
    )


async def user_exchange_country_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    if uid not in exchange_user_state:
        await safe_edit(q, "❌ ꜱᴇꜱꜱɪᴏɴ ᴇxᴘɪʀᴇᴅ.")
        return
    cc = q.data.split(":", 1)[1]
    given = exchange_user_state[uid]["given_service"]
    wanted = exchange_user_state[uid]["wanted_service"]
    numbers = await asyncio.to_thread(db_get_exchange_numbers_by_country, given, wanted, cc)
    if not numbers:
        await safe_edit(q, "❌ ɴᴏ ɴᴜᴍʙᴇʀꜱ.")
        return
    exchange_user_state[uid]["step"] = "number"
    kb = []
    for num_id, worker_id, phone, qty in numbers[:10]:
        masked = _mask_exchange_phone(phone)
        kb.append([btn_ok(f"📞 {masked} • Qty {qty}", callback_data=f"uex_num:{num_id}")])
    kb.append([btn_bad("🔙 ʙᴀᴄᴋ", callback_data="uex_back_country")])
    flag = get_flag_emoji(cc) if cc else "🌍"
    await safe_edit(q,
        f"{flag} <b>ꜱᴇʟᴇᴄᴛ ɴᴜᴍʙᴇʀ:</b>\n"
        f"👇 ᴛᴀᴘ ᴛʜᴇ ɴᴜᴍʙᴇʀ ʏᴏᴜ ᴡᴀɴᴛ",
        reply_markup=InlineKeyboardMarkup(kb)
    )


async def user_exchange_number_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    if uid not in exchange_user_state:
        await safe_edit(q, "❌ ꜱᴇꜱꜱɪᴏɴ ᴇxᴘɪʀᴇᴅ.")
        return
    num_id = int(q.data.split(":")[1])
    num_info = await asyncio.to_thread(db_get_exchange_number_by_id, num_id)
    if not num_info:
        await safe_edit(q, "❌ ɴᴜᴍʙᴇʀ ɴᴏ ʟᴏɴɢᴇʀ ᴀᴠᴀɪʟᴀʙʟᴇ.")
        return
    _, worker_id, country, country_code, svc, phone, qty = num_info
    state = exchange_user_state.pop(uid, None)
    given = state["given_service"]
    wanted = state["wanted_service"]
    req_id = await asyncio.to_thread(
        db_create_exchange_request, uid, worker_id, num_id,
        given, wanted, phone, "pending_worker_accept"
    )
    await safe_edit(q,
        f"⏳ <b>ᴡᴀɪᴛɪɴɢ ꜰᴏʀ ᴇxᴄʜᴀɴɢᴇ ᴀᴅᴍɪɴ ᴛᴏ ᴀᴄᴄᴇᴘᴛ ʏᴏᴜʀ ʀᴇQᴜᴇꜱᴛ</b>\n\n"
        f"🆔 Request: <code>#{req_id}</code>\n\n"
        f"ᴀᴅᴍɪɴ ᴡɪʟʟ ʀᴇꜱᴘᴏɴᴅ ꜱᴏᴏɴ.",
        reply_markup=InlineKeyboardMarkup([[btn_bad("❌ ᴄᴀɴᴄᴇʟ", callback_data=f"uex_cancelreq:{req_id}")]])
    )
    flag = get_flag_emoji(country_code) if country_code else "🌍"
    try:
        await get_bot().send_message(
            chat_id=worker_id,
            text=(
                f"🔔 <b>ɴᴇᴡ ᴇxᴄʜᴀɴɢᴇ ʀᴇǫᴜᴇꜱᴛ!</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━\n\n"
                f"🆔 Request: <code>#{req_id}</code>\n"
                f"👤 User: <code>{uid}</code>\n"
                f"📤 ᴡᴀɴᴛꜱ ᴛᴏ ɢɪᴠᴇ: <b>{esc(given)}</b>\n"
                f"📥 ᴡᴀɴᴛꜱ ᴛᴏ ɢᴇᴛ: <b>{esc(wanted)}</b>\n"
                f"{flag} <b>{esc(country)}</b> ɴᴜᴍʙᴇʀ ʀᴇQᴜᴇꜱᴛᴇᴅ"
            ),
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([
                [btn_ok("✅ ᴀᴄᴄᴇᴘᴛ", callback_data=f"exch_accept:{req_id}"),
                 btn_bad("❌ ᴅᴇᴄʟɪɴᴇ", callback_data=f"exch_decline:{req_id}")]
            ])
        )
    except Exception as e:
        logger.error(f"Exchange notify worker: {e}")


async def user_exchange_cancel_request_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    req_id = int(q.data.split(":")[1])
    r = await asyncio.to_thread(db_get_exchange_request, req_id)
    if not r or r[1] != uid:
        return
    if r[10] not in ("pending_worker_accept", "awaiting_user_number"):
        await q.answer("Cannot cancel - step 1 verified", show_alert=True)
        return
    await asyncio.to_thread(db_update_exchange_request, req_id, status="cancelled")
    try:
        await get_bot().send_message(
            chat_id=r[2],
            text=f"❌ Request <code>#{req_id}</code> ᴄᴀɴᴄᴇʟʟᴇᴅ ʙʏ ᴜꜱᴇʀ.",
            parse_mode="HTML"
        )
    except Exception:
        pass
    await safe_edit(q, "❌ ʀᴇǫᴜᴇꜱᴛ ᴄᴀɴᴄᴇʟʟᴇᴅ.")


async def exchange_cancel_user_state_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    exchange_user_state.pop(q.from_user.id, None)
    await safe_edit(q, "❌ ᴄᴀɴᴄᴇʟʟᴇᴅ.")


async def exchange_back_wanted_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    if uid not in exchange_user_state:
        await safe_edit(q, "❌ ꜱᴇꜱꜱɪᴏɴ ᴇxᴘɪʀᴇᴅ.")
        return
    await safe_edit(q,
        f"🔄 ᴄʜᴏᴏꜱᴇ ꜱᴇʀᴠɪᴄᴇ ᴛᴏ ɢᴇᴛ:",
        reply_markup=await _get_exchange_service_keyboard("uex_wanted", "uex_cancel"))


async def exchange_back_country_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    if uid not in exchange_user_state:
        await safe_edit(q, "❌ ꜱᴇꜱꜱɪᴏɴ ᴇxᴘɪʀᴇᴅ.")
        return
    given = exchange_user_state[uid]["given_service"]
    wanted = exchange_user_state[uid]["wanted_service"]
    countries = await asyncio.to_thread(db_get_exchange_countries, given, wanted)
    kb = []
    for cc, info in countries.items():
        flag = get_flag_emoji(cc) if cc else "🌍"
        kb.append([btn_pri(f"{flag} {info['country']} • {info['qty']}", callback_data=f"uex_country:{cc}")])
    kb.append([btn_bad("🔙 ʙᴀᴄᴋ", callback_data="uex_cancel")])
    await safe_edit(q, "🌍 ꜱᴇʟᴇᴄᴛ ᴄᴏᴜɴᴛʀʏ:", reply_markup=InlineKeyboardMarkup(kb))


async def admin_exch_workers_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    workers = await asyncio.to_thread(db_get_exchange_workers)
    text = f"🎛 <b>ᴇxᴄʜᴀɴɢᴇ ᴡᴏʀᴋᴇʀꜱ</b>\n━━━━━━━━━━━━━━━━━━━━\n\nᴄᴏᴜɴᴛ: <code>{len(workers)}</code>\n\n"
    kb = []
    for wid in workers:
        kb.append([btn_bad(f"🗑 {wid}", callback_data=f"admin_exch_rm_worker:{wid}")])
    kb.append([btn_ok("➕ ᴀᴅᴅ ᴡᴏʀᴋᴇʀ", callback_data="admin_exch_add_worker")])
    kb.append([btn_pri("🔙 ᴀᴅᴍɪɴ", callback_data="admin_back")])
    await safe_edit(q, text, reply_markup=InlineKeyboardMarkup(kb))


async def admin_exch_add_worker_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    exchange_worker_add_state[ADMIN_USER_ID] = {"step": "add_worker_id"}
    await safe_edit(q, "📝 ꜱᴇɴᴅ ᴛʜᴇ ᴜꜱᴇʀ ID ᴛᴏ ᴀᴅᴅ ᴀꜱ ᴇxᴄʜᴀɴɢᴇ ᴡᴏʀᴋᴇʀ.\n\n❌ /cancel ᴛᴏ ᴀʙᴏʀᴛ.")


async def admin_exch_remove_worker_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    wid = int(q.data.split(":")[1])
    await asyncio.to_thread(db_remove_exchange_worker, wid)
    await admin_exch_workers_callback(update, context)


async def process_exchange_text_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    uid = update.effective_user.id
    text = (update.message.text or "").strip()
    if not text:
        return False

    if uid == ADMIN_USER_ID and uid in exchange_worker_add_state and exchange_worker_add_state[uid].get("step") == "add_worker_id":
        if text.lower() == "/cancel":
            exchange_worker_add_state.pop(uid, None)
            await update.message.reply_text("❌ Cancelled.")
            return True
        if not text.isdigit():
            await update.message.reply_text("❌ ᴜꜱᴇʀ ID ᴍᴜꜱᴛ ʙᴇ ɴᴜᴍʙᴇʀ.")
            return True
        wid = int(text)
        await asyncio.to_thread(db_add_exchange_worker, wid)
        exchange_worker_add_state.pop(uid, None)
        await update.message.reply_text(f"✅ ᴡᴏʀᴋᴇʀ <code>{wid}</code> ᴀᴅᴅᴇᴅ.", parse_mode="HTML")
        try:
            await get_bot().send_message(
                chat_id=wid,
                text=(
                    "🎉 <b>ʏᴏᴜ ᴀʀᴇ ɴᴏᴡ ᴀɴ ᴇxᴄʜᴀɴɢᴇ ᴡᴏʀᴋᴇʀ!</b>\n\n"
                    "ᴜꜱᴇ /start ᴛᴏ ꜱᴇᴇ ᴛʜᴇ ᴇxᴄʜᴀɴɢᴇ ᴘᴀɴᴇʟ ʙᴜᴛᴛᴏɴ."
                ),
                parse_mode="HTML"
            )
        except Exception:
            pass
        return True

    if uid in exchange_worker_add_state:
        st = exchange_worker_add_state[uid]
        step = st.get("step")
        if text.lower() == "/cancel":
            exchange_worker_add_state.pop(uid, None)
            await update.message.reply_text("❌ ᴄᴀɴᴄᴇʟʟᴇᴅ.", reply_markup=await get_main_reply_keyboard_async(uid))
            return True
        if step == "phone":
            num = normalize_phone(text)
            if not num:
                await update.message.reply_text("❌ ɪɴᴠᴀʟɪᴅ ᴘʜᴏɴᴇ ɴᴜᴍʙᴇʀ.")
                return True
            try:
                parsed = phonenumbers.parse(num, None)
                rc = phonenumbers.region_code_for_number(parsed) or "XX"
                country_name = get_country_name(rc) if rc != "XX" else "Unknown"
            except Exception:
                rc = "XX"
                country_name = "Unknown"
            st["phone"] = num
            st["country_code"] = rc
            st["country"] = country_name
            st["step"] = "service"
            flag = get_flag_emoji(rc) if rc != "XX" else "🌍"
            await update.message.reply_text(
                f"✅ <b>ᴅᴇᴛᴇᴄᴛᴇᴅ:</b> {flag} {esc(country_name)} ({rc})\n"
                f"📞 <code>{num}</code>\n\n"
                f"📲 ꜱᴇʟᴇᴄᴛ ᴛʜᴇ <b>ꜱᴇʀᴠɪᴄᴇ</b>:",
                parse_mode="HTML",
                reply_markup=await _get_exchange_service_keyboard("exch_add_svc", "exch_cancel")
            )
            return True
        if step == "service_other_name":
            st["service"] = text
            st["service_other"] = False
            st["step"] = "quantity"
            await update.message.reply_text(
                f"✅ ꜱᴇʀᴠɪᴄᴇ: {esc(text)}\n\n"
                f"🔢 ꜱᴇɴᴅ <b>Qᴜᴀɴᴛɪᴛʏ</b> (ᴇx: <code>1</code>)",
                parse_mode="HTML"
            )
            return True
        if step == "quantity":
            if not text.isdigit() or int(text) < 1 or int(text) > 100:
                await update.message.reply_text("❌ Qᴜᴀɴᴛɪᴛʏ ᴍᴜꜱᴛ ʙᴇ 1-100.")
                return True
            qty = int(text)
            num_id = await asyncio.to_thread(
                db_add_exchange_number,
                uid, st.get("country", "Unknown"), st.get("country_code", "XX"),
                st["service"], st["phone"], qty
            )
            exchange_worker_add_state.pop(uid, None)
            emoji = SERVICE_EMOJI_MAP.get(st["service"], "🌟")
            flag = get_flag_emoji(st.get("country_code", "XX"))
            await update.message.reply_text(
                f"✅ <b>ɴᴜᴍʙᴇʀ ᴀᴅᴅᴇᴅ!</b>\n\n"
                f"🆔 ID: <code>{num_id}</code>\n"
                f"{flag} {esc(st.get('country','Unknown'))} • {emoji} {esc(st['service'])}\n"
                f"📞 <code>{_mask_exchange_phone(st['phone'])}</code>\n"
                f"🔢 Qᴜᴀɴᴛɪᴛʏ: {qty}",
                parse_mode="HTML",
                reply_markup=await get_main_reply_keyboard_async(uid)
            )
            return True
        if step == "step2_worker_number":
            num = normalize_phone(text)
            if not num:
                await update.message.reply_text("❌ ɪɴᴠᴀʟɪᴅ.")
                return True
            req_id = st["req_id"]
            r = await asyncio.to_thread(db_get_exchange_request, req_id)
            if not r or r[10] != "step2_awaiting_worker_number":
                exchange_worker_add_state.pop(uid, None)
                await update.message.reply_text("❌ Invalid state.")
                return True
            await asyncio.to_thread(db_update_exchange_request, req_id, worker_phone=num, status="step2_awaiting_user_otp_request")
            exchange_worker_add_state.pop(uid, None)
            await update.message.reply_text(
                f"✅ ɴᴜᴍʙᴇʀ ꜱᴇɴᴛ ᴛᴏ ᴜꜱᴇʀ.\n\nᴡᴀɪᴛɪɴɢ ꜰᴏʀ ᴜꜱᴇʀ ᴛᴏ ʀᴇQᴜᴇꜱᴛ OTP...",
                reply_markup=await get_main_reply_keyboard_async(uid)
            )
            try:
                await get_bot().send_message(
                    chat_id=r[1],
                    text=(
                        f"📥 <b>ꜱᴛᴇᴘ 2 — ɴᴜᴍʙᴇʀ ʀᴇᴄᴇɪᴠᴇᴅ</b>\n\n"
                        f"🆔 Request: <code>#{req_id}</code>\n"
                        f"📞 <b>{esc(r[5])} ɴᴜᴍ:</b> <code>{num}</code>\n\n"
                        f"👇 ᴄʟɪᴄᴋ ʙᴇʟᴏᴡ ᴛᴏ ʀᴇQᴜᴇꜱᴛ OTP."
                    ),
                    parse_mode="HTML",
                    reply_markup=InlineKeyboardMarkup([
                        [btn_ok("🔐 ʀᴇǫᴜᴇꜱᴛ OTP", callback_data=f"u_req_step2otp:{req_id}")]
                    ])
                )
            except Exception:
                pass
            return True
        if step == "step2_worker_otp":
            req_id = st["req_id"]
            r = await asyncio.to_thread(db_get_exchange_request, req_id)
            if not r or r[10] != "step2_awaiting_worker_otp":
                exchange_worker_add_state.pop(uid, None)
                await update.message.reply_text("❌ Invalid state.")
                return True
            await asyncio.to_thread(db_update_exchange_request, req_id, step2_otp=text, status="step2_awaiting_user_approval")
            exchange_worker_add_state.pop(uid, None)
            await update.message.reply_text(
                f"✅ OTP ꜱᴇɴᴛ ᴛᴏ ᴜꜱᴇʀ.\n\nᴡᴀɪᴛɪɴɢ ꜰᴏʀ ᴜꜱᴇʀ ᴀᴘᴘʀᴏᴠᴀʟ...",
                reply_markup=await get_main_reply_keyboard_async(uid)
            )
            try:
                await get_bot().send_message(
                    chat_id=r[1],
                    text=(
                        f"🔐 <b>ꜱᴛᴇᴘ 2 — OTP ʀᴇᴄᴇɪᴠᴇᴅ</b>\n\n"
                        f"🆔 Request: <code>#{req_id}</code>\n"
                        f"🔑 OTP: <code>{esc(text)}</code>\n\n"
                        f"ᴠᴇʀɪꜰʏ ᴀɴᴅ ᴀᴘᴘʀᴏᴠᴇ ᴛᴏ ᴄᴏᴍᴘʟᴇᴛᴇ ᴇxᴄʜᴀɴɢᴇ."
                    ),
                    parse_mode="HTML",
                    reply_markup=InlineKeyboardMarkup([
                        [btn_ok("✅ ᴀᴘᴘʀᴏᴠᴇ", callback_data=f"u_approve_step2otp:{req_id}"),
                         btn_bad("❌ ʀᴇᴊᴇᴄᴛ", callback_data=f"u_reject_step2otp:{req_id}")]
                    ])
                )
            except Exception:
                pass
            return True
        if step == "step2_worker_2fa_password":
            req_id = st["req_id"]
            r = await asyncio.to_thread(db_get_exchange_request, req_id)
            if not r or r[10] != "step2_2fa_worker_password":
                exchange_worker_add_state.pop(uid, None)
                await update.message.reply_text("❌ Invalid state.")
                return True
            await asyncio.to_thread(db_update_exchange_request, req_id, step2_2fa=text, status="completed")
            await asyncio.to_thread(db_decrement_exchange_quantity, r[3])
            await _complete_exchange_rewards(r)
            exchange_worker_add_state.pop(uid, None)
            await update.message.reply_text(
                f"🎉 <b>ᴇxᴄʜᴀɴɢᴇ ᴄᴏᴍᴘʟᴇᴛᴇ!</b>\n\n🆔 Request: <code>#{req_id}</code>",
                parse_mode="HTML",
                reply_markup=await get_main_reply_keyboard_async(uid)
            )
            try:
                await get_bot().send_message(
                    chat_id=r[1],
                    text=(
                        f"🎉 <b>ᴇxᴄʜᴀɴɢᴇ ᴄᴏᴍᴘʟᴇᴛᴇ!</b>\n\n"
                        f"🆔 Request: <code>#{req_id}</code>\n"
                        f"📞 ɴᴜᴍʙᴇʀ: <code>{esc(_mask_exchange_phone(r[6] or ''))}</code>\n"
                        f"🔑 2FA: <code>{esc(text)}</code>\n"
                        f"ᴛʜᴀɴᴋ ʏᴏᴜ ꜰᴏʀ ᴛʀᴀᴅɪɴɢ!"
                    ),
                    parse_mode="HTML"
                )
            except Exception:
                pass
            return True

    if uid in exchange_user_state:
        st = exchange_user_state[uid]
        step = st.get("step")
        if text.lower() == "/cancel":
            exchange_user_state.pop(uid, None)
            await update.message.reply_text("❌ ᴄᴀɴᴄᴇʟʟᴇᴅ.", reply_markup=await get_main_reply_keyboard_async(uid))
            return True
        if step == "given_other_name":
            st["given_service"] = text
            st["step"] = "wanted_service"
            st.pop("given_other", None)
            await update.message.reply_text(
                f"✅ ꜱᴇʀᴠɪᴄᴇ: {esc(text)}\n\n"
                f"📥 <b>ᴡʜᴀᴛ ꜱᴇʀᴠɪᴄᴇ ᴅᴏ ʏᴏᴜ ᴡᴀɴᴛ?</b>",
                parse_mode="HTML",
                reply_markup=await _get_exchange_service_keyboard("uex_wanted", "uex_cancel")
            )
            return True
        if step == "wanted_other_name":
            st["wanted_service"] = text
            st.pop("wanted_other", None)
            given = st["given_service"]
            countries = await asyncio.to_thread(db_get_exchange_countries, given, text)
            if not countries:
                st["step"] = "wanted_service"
                await update.message.reply_text(
                    f"❌ ɴᴏ ᴇxᴄʜᴀɴɢᴇ ɴᴜᴍʙᴇʀꜱ ꜰᴏʀ {text} ʀɪɢʜᴛ ɴᴏᴡ.",
                    reply_markup=await _get_exchange_service_keyboard("uex_wanted", "uex_cancel")
                )
                return True
            st["step"] = "country"
            kb = []
            for cc, info in countries.items():
                flag = get_flag_emoji(cc) if cc else "🌍"
                kb.append([btn_pri(f"{flag} {info['country']} • {info['qty']}", callback_data=f"uex_country:{cc}")])
            kb.append([btn_bad("🔙 ʙᴀᴄᴋ", callback_data="uex_cancel")])
            await update.message.reply_text(
                f"🌍 <b>ꜱᴇʟᴇᴄᴛ ᴄᴏᴜɴᴛʀʏ:</b>",
                parse_mode="HTML",
                reply_markup=InlineKeyboardMarkup(kb)
            )
            return True
        if step == "user_number":
            num = normalize_phone(text)
            if not num:
                await update.message.reply_text("❌ ɪɴᴠᴀʟɪᴅ ɴᴜᴍʙᴇʀ.")
                return True
            req_id = st["req_id"]
            r = await asyncio.to_thread(db_get_exchange_request, req_id)
            if not r or r[10] != "awaiting_user_number":
                exchange_user_state.pop(uid, None)
                await update.message.reply_text("❌ Invalid state.")
                return True
            await asyncio.to_thread(db_update_exchange_request, req_id, user_phone=num, status="awaiting_worker_otp_request")
            exchange_user_state.pop(uid, None)
            await update.message.reply_text(
                f"✅ ɴᴜᴍʙᴇʀ ꜱᴜʙᴍɪᴛᴛᴇᴅ.\n\nᴀᴅᴍɪɴ ᴡɪʟʟ ʀᴇǫᴜᴇꜱᴛ OTP ꜱʜᴏʀᴛʟʏ.",
                reply_markup=await get_main_reply_keyboard_async(uid)
            )
            try:
                await get_bot().send_message(
                    chat_id=r[2],
                    text=(
                        f"📥 <b>ᴜꜱᴇʀ ꜱᴇɴᴛ ɴᴜᴍʙᴇʀ</b>\n\n"
                        f"🆔 Request: <code>#{req_id}</code>\n"
                        f"📞 User's {esc(r[4])} ɴᴜᴍ: <code>{num}</code>\n\n"
                        f"ᴛᴇꜱᴛ ᴛʜɪꜱ ɴᴜᴍʙᴇʀ ᴀɴᴅ ʀᴇǫᴜᴇꜱᴛ OTP."
                    ),
                    parse_mode="HTML",
                    reply_markup=InlineKeyboardMarkup([
                        [btn_ok("🔐 ʀᴇǫᴜᴇꜱᴛ OTP", callback_data=f"exch_reqotp:{req_id}")]
                    ])
                )
            except Exception:
                pass
            return True
        if step == "user_otp":
            req_id = st["req_id"]
            r = await asyncio.to_thread(db_get_exchange_request, req_id)
            if not r or r[10] != "awaiting_user_otp_entry":
                exchange_user_state.pop(uid, None)
                await update.message.reply_text("❌ Invalid state.")
                return True
            await asyncio.to_thread(db_update_exchange_request, req_id, step1_otp=text, status="awaiting_worker_approval")
            exchange_user_state.pop(uid, None)
            await update.message.reply_text(
                f"✅ OTP ꜱᴜʙᴍɪᴛᴛᴇᴅ. ᴡᴀɪᴛɪɴɢ ꜰᴏʀ ᴀᴅᴍɪɴ ᴀᴘᴘʀᴏᴠᴀʟ...",
                reply_markup=await get_main_reply_keyboard_async(uid)
            )
            try:
                await get_bot().send_message(
                    chat_id=r[2],
                    text=(
                        f"🔐 <b>OTP ʀᴇᴄᴇɪᴠᴇᴅ</b>\n\n"
                        f"🆔 Request: <code>#{req_id}</code>\n"
                        f"🔑 OTP: <code>{esc(text)}</code>\n\n"
                        f"ᴠᴇʀɪꜰʏ ᴀɴᴅ ᴀᴘᴘʀᴏᴠᴇ."
                    ),
                    parse_mode="HTML",
                    reply_markup=InlineKeyboardMarkup([
                        [btn_ok("✅ ᴀᴘᴘʀᴏᴠᴇ", callback_data=f"exch_approveotp:{req_id}"),
                         btn_bad("❌ ʀᴇᴊᴇᴄᴛ", callback_data=f"exch_rejectotp:{req_id}")]
                    ])
                )
            except Exception:
                pass
            return True
        if step == "step1_2fa_password":
            return await user_2fa_step1_password_input(update, context, st)
    return False


async def user_request_step2_otp_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    req_id = int(q.data.split(":")[1])
    r = await asyncio.to_thread(db_get_exchange_request, req_id)
    if not r or r[1] != uid or r[10] != "step2_awaiting_user_otp_request":
        await safe_edit(q, "❌ ɪɴᴠᴀʟɪᴅ.")
        return
    await asyncio.to_thread(db_update_exchange_request, req_id, status="step2_awaiting_worker_otp")
    await safe_edit(q,
        f"⏳ <b>OTP ʀᴇǫᴜᴇꜱᴛᴇᴅ</b>\n\n"
        f"🆔 Request: <code>#{req_id}</code>\n\n"
        f"ᴀᴅᴍɪɴ ᴡɪʟʟ ᴘʀᴏᴠɪᴅᴇ ᴛʜᴇ OTP ꜱᴏᴏɴ...")
    try:
        await get_bot().send_message(
            chat_id=r[2],
            text=(
                f"🔐 <b>ꜱᴛᴇᴘ 2 — ᴜꜱᴇʀ ʀᴇǫᴜᴇꜱᴛᴇᴅ OTP</b>\n\n"
                f"🆔 Request: <code>#{req_id}</code>\n\n"
                f"ᴘʟᴇᴀꜱᴇ ꜱᴇɴᴅ ᴛʜᴇ OTP ʏᴏᴜ ʀᴇᴄᴇɪᴠᴇᴅ ᴏɴ ʏᴏᴜʀ ɴᴜᴍʙᴇʀ."
            ),
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([
                [btn_ok("🔐 ꜱᴇɴᴅ OTP", callback_data=f"exch_step2otp:{req_id}")]
            ])
        )
    except Exception:
        pass


async def user_approve_step2_otp_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    req_id = int(q.data.split(":")[1])
    r = await asyncio.to_thread(db_get_exchange_request, req_id)
    if not r or r[1] != uid or r[10] != "step2_awaiting_user_approval":
        await safe_edit(q, "❌ ɪɴᴠᴀʟɪᴅ.")
        return
    await asyncio.to_thread(db_update_exchange_request, req_id, status="step2_2fa_ask_worker")
    await safe_edit(q,
        f"✅ <b>ꜱᴛᴇᴘ 2 OTP ᴀᴘᴘʀᴏᴠᴇᴅ!</b>\n\n"
        f"🆔 Request: <code>#{req_id}</code>\n\n"
        f"🔐 ᴡᴀɪᴛɪɴɢ ꜰᴏʀ ᴀᴅᴍɪɴ 2FA ᴄʜᴏɪᴄᴇ...")
    try:
        await get_bot().send_message(
            chat_id=r[2],
            text=(
                f"✅ <b>ᴜꜱᴇʀ ᴀᴘᴘʀᴏᴠᴇᴅ OTP!</b>\n\n"
                f"🆔 Request: <code>#{req_id}</code>\n\n"
                f"🔐 <b>Question:</b> ᴅᴏᴇꜱ ʏᴏᴜʀ <b>{esc(r[5])}</b> ɴᴜᴍʙᴇʀ ʜᴀᴠᴇ <b>2-ꜱᴛᴇᴘ ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ</b>?"
            ),
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([
                [btn_ok("✅ ʏᴇꜱ (ʜᴀꜱ 2FA)", callback_data=f"exch_2fa_step2_yes:{req_id}")],
                [btn_bad("❌ ɴᴏ (ꜱᴋɪᴘ)", callback_data=f"exch_2fa_step2_no:{req_id}")],
            ])
        )
    except Exception:
        pass


async def user_reject_step2_otp_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    req_id = int(q.data.split(":")[1])
    r = await asyncio.to_thread(db_get_exchange_request, req_id)
    if not r or r[1] != uid or r[10] != "step2_awaiting_user_approval":
        await safe_edit(q, "❌ ɪɴᴠᴀʟɪᴅ.")
        return
    await asyncio.to_thread(db_update_exchange_request, req_id, status="step2_awaiting_worker_otp")
    await safe_edit(q, "❌ OTP ʀᴇᴊᴇᴄᴛᴇᴅ. ᴀᴅᴍɪɴ ᴡɪʟʟ ꜱᴇɴᴅ ɴᴇᴡ OTP.")
    try:
        await get_bot().send_message(
            chat_id=r[2],
            text=f"❌ User rejected OTP for <code>#{req_id}</code>. Please send new OTP.",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([
                [btn_ok("🔐 ꜱᴇɴᴅ OTP", callback_data=f"exch_step2otp:{req_id}")]
            ])
        )
    except Exception:
        pass


async def unified_message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await process_admin_rate_input(update, context):
        return
    if not update.message:
        return
    user_id = update.effective_user.id if update.effective_user else None
    chat_id = update.effective_chat.id if update.effective_chat else None

    if chat_id is not None and chat_id in OTP_GROUP_IDS:
        return
    if chat_id is not None and chat_id == NUMBERS_GROUP_ID:
        return

    if user_id is None:
        return

    if user_id != ADMIN_USER_ID and is_user_blocked(user_id):
        await send_block_message(update, context)
        return

    if user_id == ADMIN_USER_ID and process_admin_wd_screenshot(update, context) is not None:
        try:
            if await process_admin_wd_screenshot(update, context):
                return
        except Exception:
            pass

    if user_id == ADMIN_USER_ID and ADMIN_USER_ID in admin_wd_screenshot and update.message.photo:
        if await process_admin_wd_screenshot(update, context):
            return

    u_rec = get_user_record(user_id)
    if u_rec.get("update_pending"):
        chat_type = update.effective_chat.type if update.effective_chat else ""
        if chat_type != "private":
            return
        msg_text = update.message.text or ""
        if msg_text.startswith("/"):
            return
        if update.message.text and msg_text not in REPLY_KB_TEXTS:
            try:
                await update.message.reply_text(
                    "🔄 <b>ᴜᴘᴅᴀᴛᴇ ᴄᴏᴍᴘʟᴇᴛᴇ!</b>\n\n"
                    "ᴘʟᴇᴀꜱᴇ ʀᴇꜱᴛᴀʀᴛ ʙᴏᴛ:\n"
                    "👉 /start",
                    parse_mode="HTML"
                )
            except Exception:
                pass
            return

    if await process_custom_reward(update, context):
        return

    if await process_wallet_input(update, context):
        return

    if await process_exchange_text_input(update, context):
        return

    if user_id == ADMIN_USER_ID and user_id in admin_clone_edit_state:
        if update.message.text:
            if await process_admin_clone_edit_input(update, context):
                return

    if user_id == ADMIN_USER_ID and user_id in activation_waiting:
        if update.message.text:
            if await process_session_input(update, context):
                return

    if user_id == ADMIN_USER_ID and find_otp_waiting.get(user_id):
        if update.message.text:
            if await process_find_otp_input(update, context):
                return

    if user_id == ADMIN_USER_ID and user_history_waiting.get(user_id):
        if update.message.text:
            if await process_user_history_input(update, context):
                return

    if user_id == ADMIN_USER_ID and user_id in user_manage_state:
        if update.message.text:
            if await process_user_manage_input(update, context):
                return

    if user_id == ADMIN_USER_ID and user_id in fake_otp_state:
        if update.message.text:
            if await process_fake_otp_input(update, context):
                return

    if user_id is not None and user_id in bot_edit_state:
        if update.message.text:
            if await process_bot_edit_input(update, context):
                return

    if user_id is not None and user_id in user_search_state:
        if update.message.text:
            if await process_user_search_input(update, context):
                return

    if chat_id is not None and await asyncio.to_thread(is_source_group, chat_id):
        await extra_group_forwarder(update, context)
        return

    if user_id in clone_sessions:
        if await clone_flow_handler(update, context):
            return

    if user_id in ticket_flow:
        if await process_ticket_step(update, context):
            return
        if update.message.photo:
            if await process_ticket_photo(update, context):
                return

    if user_id in admin_reply_waiting:
        await process_admin_ticket_reply(update, context)
        return

    if broadcast_waiting.get(user_id) and user_id == ADMIN_USER_ID:
        await process_broadcast(update, context)
        return

    if pending_channel_add.get(user_id) and user_id == ADMIN_USER_ID:
        pending_channel_add[user_id] = False
        text = (update.message.text or "").strip()
        if not text:
            return
        if text.startswith("http") or "t.me/" in text:
            u = extract_username(text)
            if u:
                await asyncio.to_thread(add_channel, u, text)
                await update.message.reply_text(f"✅ ᴀᴅᴅᴇᴅ @{u}")
            else:
                await update.message.reply_text("❌ ɪɴᴠᴀʟɪᴅ ʟɪɴᴋ.")
        else:
            u = text.lstrip("@")
            if u:
                await asyncio.to_thread(add_channel, u, f"https://t.me/{u}")
                await update.message.reply_text(f"✅ ᴀᴅᴅᴇᴅ @{u}")
        return

    if pending_group_add.get(user_id) and user_id == ADMIN_USER_ID:
        pending_group_add[user_id] = False
        text = (update.message.text or "").strip()
        if not text:
            return
        if text.lstrip("-").isdigit():
            gid = text.strip()
            await asyncio.to_thread(add_source_group, gid, "")
            await update.message.reply_text(f"✅ ᴀᴅᴅᴇᴅ ɢʀᴏᴜᴘ <code>{esc(gid)}</code>", parse_mode="HTML")
        elif update.message.forward_from_chat:
            fc = update.message.forward_from_chat
            await asyncio.to_thread(add_source_group, fc.id, fc.title or "")
            await update.message.reply_text(f"✅ ᴀᴅᴅᴇᴅ <code>{esc(str(fc.id))}</code> — {esc(fc.title or '')}", parse_mode="HTML")
        else:
            await update.message.reply_text("❌ ꜱᴇɴᴅ ᴀ ᴠᴀʟɪᴅ ɢʀᴏᴜᴘ ɪᴅ.")
        return

    if update.message.text and update.message.text in REPLY_KB_TEXTS:
        await handle_reply_kb(update, context)
        return

    if user_id != ADMIN_USER_ID and not is_bot_activated():
        if update.message.photo:
            return
        await show_maintenance_notice(update, context, get_activation_notice_text())
        return

    if user_id != ADMIN_USER_ID and config.get("maintenance_mode", False):
        if update.message.photo:
            return
        await show_maintenance_notice(update, context)
        return


async def handle_reply_kb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text
    if text not in REPLY_KB_TEXTS:
        return
    if is_user_blocked(user_id):
        await send_block_message(update, context)
        return
    if user_id != ADMIN_USER_ID:
        if not is_bot_activated():
            await show_maintenance_notice(update, context, get_activation_notice_text())
            return
        if config.get("maintenance_mode", False):
            await show_maintenance_notice(update, context)
            return
        missing = await check_membership(user_id)
        if missing:
            await show_join_prompt(update, context, missing)
            return
    if text == REPLY_GET_NUMBER:
        await getnum_callback(update, context)
    elif text == REPLY_TRAFFIC:
        await send_traffic_view(update, context, admin_mode=False)
    elif text == REPLY_SEARCH:
        user_search_state[user_id] = {"step": "input"}
        await update.message.reply_text(
            "🔍 <b>Search OTPs</b>\n───────────────────\n\n"
            "Send any digits (3-15) — I'll search everywhere.\n\n"
            "❌ /cancel to abort.",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[btn_bad("❌ Cancel", callback_data="usearch_cancel")]])
        )
    elif text == REPLY_CLONE:
        existing_cid, existing_clone = find_user_clone(user_id)
        if existing_cid:
            await show_bot_edit_menu(update, context, existing_cid, existing_clone)
        else:
            await clone_start_from_message(update, context)
    elif text == REPLY_SUPPORT:
        keyboard = [[btn_ok("📝 ᴄʀᴇᴀᴛᴇ ᴛɪᴄᴋᴇᴛ", callback_data="create_ticket")]]
        await update.message.reply_text(
            "🎧 <b>ꜱᴜᴘᴘᴏʀᴛ ᴄᴇɴᴛᴇʀ</b>",
            parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))
    elif text == REPLY_HELP:
        msg = (
            f"📚 <b>ʜᴇʟᴘ</b>\n━━━━━━━━━━━━━━━━━━━━\n\n"
            f"📱 <b>ɢᴇᴛ ɴᴜᴍʙᴇʀ</b> → ᴘɪᴄᴋ ꜱᴇʀᴠɪᴄᴇ\n"
            f"📋 <b>ᴄᴏᴘʏ</b> → ᴛᴀᴘ ᴛʜᴇ ɴᴜᴍʙᴇʀ ʙᴜᴛᴛᴏɴ\n"
            f"🔍 <b>ꜱᴇᴀʀᴄʜ ᴏᴛᴘ</b> → ꜰɪɴᴅ ᴏᴛᴘꜱ ʙʏ ꜱᴜꜰꜰɪx\n"
            f"🔄 <b>ʀᴇꜰʀᴇꜱʜ</b> → 3 ɴᴇᴡ ɴᴜᴍʙᴇʀꜱ\n"
            f"👤 <b>ᴘʀᴏꜰɪʟᴇ</b> → ʙᴀʟᴀɴᴄᴇ & ᴡɪᴛʜᴅʀᴀᴡ\n"
            f"🎁 <b>ʀᴇꜰᴇʀʀᴀʟ</b> → ʏᴏᴜʀ ʀᴇꜰᴇʀʀᴀʟ ʟɪɴᴋ\n"
            f"🔄 <b>ᴇxᴄʜᴀɴɢᴇ</b> → ᴇxᴄʜᴀɴɢᴇ ɴᴜᴍʙᴇʀꜱ\n\n"
            f"<b>ᴄᴏᴍᴍᴀɴᴅꜱ:</b>\n/number • /mybot • /support • /developer • /pre <range> • /cancel"
        )
        await update.message.reply_text(msg, parse_mode="HTML", reply_markup=await get_main_reply_keyboard_async(user_id))
    elif text == REPLY_PROFILE:
        await show_user_profile(update, context)
    elif text == REPLY_REFERRAL:
        await show_user_referral(update, context)
    elif text == REPLY_EXCHANGE:
        await user_exchange_start(update, context)
    elif text == REPLY_EXCHANGE_PANEL:
        await exchange_panel_callback(update, context)


async def initialize_with_retry(application: Application, max_attempts: int = 15):
    for attempt in range(1, max_attempts + 1):
        try:
            await application.initialize()
            await application.start()
            await application.updater.start_polling(drop_pending_updates=True)
            logger.info(f"Bot polling started on attempt {attempt}.")
            return True
        except telegram_error.Conflict as ce:
            logger.error(f"Startup CONFLICT: {ce}")
            try:
                if application.updater and application.updater.running:
                    await application.updater.stop()
            except Exception:
                pass
            try:
                if application.running:
                    await application.stop()
            except Exception:
                pass
            try:
                await application.shutdown()
            except Exception:
                pass
            await asyncio.sleep(15)
        except (telegram_error.TimedOut, telegram_error.NetworkError) as e:
            logger.warning(f"Startup attempt {attempt} failed: {e}")
            await asyncio.sleep(min(30, 5 * attempt))
        except Exception as e:
            logger.error(f"Startup error on attempt {attempt}: {e}")
            await asyncio.sleep(5)
    return False


async def startup_notify():
    try:
        status_line = "Session: ACTIVE" if is_bot_activated() else "Session: NOT SET"
        fwd_ready = bool(FORWARDER_BOT_TOKEN and FORWARDER_BOT_TOKEN.strip())
        users_count = await asyncio.to_thread(db_get_user_count)
        clones_count = len(load_json(CLONES_FILE, {}))
        exch_count = len(await asyncio.to_thread(db_get_exchange_workers))
        pending_wd = len(db_get_pending_withdrawals())
        await get_bot().send_message(
            chat_id=ADMIN_USER_ID,
            text=(
                f"🚀 <b>ʙᴏᴛ ꜱᴛᴀʀᴛᴇᴅ!</b>\n\n"
                f"🤖 {esc(BOT_NAME)}\n{status_line}\n"
                f"🔀 ꜰᴏʀᴡᴀʀᴅᴇʀ: {'🟢 ON' if fwd_ready else '🔴 OFF'}\n"
                f"👥 ᴜꜱᴇʀꜱ: <code>{users_count}</code>\n"
                f"🤖 ᴄʟᴏɴᴇ ʙᴏᴛꜱ: <code>{clones_count}</code>\n"
                f"🎛 ᴇxᴄʜᴀɴɢᴇ ᴡᴏʀᴋᴇʀꜱ: <code>{exch_count}</code>\n"
                f"💳 ᴘᴇɴᴅɪɴɢ ᴡɪᴛʜᴅʀᴀᴡᴀʟꜱ: <code>{pending_wd}</code>\n"
                f"🕒 <code>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</code>"
            ),
            parse_mode="HTML")
    except Exception as e:
        logger.error(f"Startup notify failed: {e}")


async def remove_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_USER_ID:
        return
    services = await asyncio.to_thread(db_get_services_with_counts)
    if not services:
        await update.message.reply_text("❌ ɴᴏ ɴᴜᴍʙᴇʀꜱ.")
        return
    keyboard = []
    for srv, cnt in services.items():
        srv_cap = srv.capitalize() if srv else "Other"
        emoji = SERVICE_EMOJI_MAP.get(srv_cap, "🌟")
        keyboard.append([btn_bad(f"{emoji} {srv_cap} ({cnt})", callback_data=f"delservice:{srv}")])
    keyboard.append([btn_pri("🔙 ᴄᴀɴᴄᴇʟ", callback_data="cancel_remove")])
    await update.message.reply_text(
        "🗑 <b>ꜱᴇʟᴇᴄᴛ ꜱᴇʀᴠɪᴄᴇ:</b>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def remove_local_numbers(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_USER_ID:
        return
    await asyncio.to_thread(db_clear_all_numbers, False)
    await asyncio.to_thread(save_json, OTP_STORE_FILE, {})
    _fire_service_push("api/numbers", {"action": "clear_all"})
    await update.message.reply_text("✅ ᴀʟʟ ɴᴜᴍʙᴇʀꜱ ᴅᴇʟᴇᴛᴇᴅ.")


async def cleanup_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_USER_ID:
        return
    deleted = await asyncio.to_thread(cleanup_otpd_numbers_from_pool)
    await update.message.reply_text(
        f"✅ <b>ᴄʟᴇᴀɴᴜᴘ ᴄᴏᴍᴘʟᴇᴛᴇ</b>\n\n"
        f"🧹 ʀᴇᴍᴏᴠᴇᴅ: <code>{deleted}</code>",
        parse_mode="HTML"
    )


async def log_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_USER_ID:
        return
    args = context.args
    if not args or args[0].lower() not in ['on', 'off']:
        await update.message.reply_text("Usage: /log on ᴏʀ /log off")
        return
    state = args[0].lower()
    config["api_alerts_enabled"] = (state == "on")
    save_config()
    await update.message.reply_text(f"✅ Alerts {'ON' if state == 'on' else 'OFF'}.")


async def chatids_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_USER_ID:
        return
    chats = get_recent_chats(30)
    text = "📋 <b>ʀᴇᴄᴇɴᴛ ᴜꜱᴇʀʙᴏᴛ ᴄʜᴀᴛꜱ</b>\n\n"
    if not chats:
        text += "<i>ɴᴏ ᴄʜᴀᴛꜱ ꜱᴇᴇɴ ʏᴇᴛ.</i>"
    else:
        for c in chats:
            text += f"• <code>{c.get('chat_id')}</code> — {esc(str(c.get('title') or 'Unknown')[:40])} <i>({c.get('count', 0)})</i>\n"
    await update.message.reply_text(text, parse_mode="HTML")


async def ubdebug_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_USER_ID:
        return
    lines = await asyncio.to_thread(read_userbot_debug, 20)
    skips = get_recent_skips(15)
    text = "📝 <b>ᴜꜱᴇʀʙᴏᴛ ᴅᴇʙᴜɢ</b>\n\n"
    text += f"🔌 ꜱᴛᴀᴛᴜꜱ: <code>{esc(api_status.get('userbot_status', 'unknown'))}</code>\n"
    text += f"📨 ᴀʟʟ: <code>{api_status.get('userbot_total_all', 0)}</code>\n"
    text += f"👁 ᴡᴀᴛᴄʜ: <code>{api_status.get('userbot_total_seen', 0)}</code>\n"
    text += f"⏭ ꜱᴋɪᴘᴘᴇᴅ: <code>{api_status.get('userbot_total_skipped', 0)}</code>\n"
    text += f"✅ ᴏᴛᴘꜱ: <code>{api_status.get('userbot_total_otps', 0)}</code>\n"
    if skips:
        text += f"\n<b>ꜱᴋɪᴘꜱ:</b>\n"
        for s in skips:
            text += f"<pre>{esc(s[:250])}</pre>\n"
    text += "\n"
    if not lines:
        text += "<i>ɴᴏ ᴍᴇꜱꜱᴀɢᴇꜱ ʏᴇᴛ.</i>"
    else:
        for line in lines:
            text += f"<pre>{esc(line[:300])}</pre>\n"
    await update.message.reply_text(text, parse_mode="HTML")


async def clearlog_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_USER_ID:
        return
    try:
        def _do():
            ensure_debug_file()
            with open(USERBOT_DEBUG_FILE, "w", encoding="utf-8") as f:
                f.write("")
        await asyncio.to_thread(_do)
        with recent_skips_lock:
            recent_skips.clear()
        await update.message.reply_text("✅ Log cleared.")
    except Exception as e:
        await update.message.reply_text(f"❌ {e}")


async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_USER_ID:
        await update.message.reply_text("❌ Admin only.")
        return
    await show_admin_panel(update, context)


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_USER_ID:
        return
    countries = await asyncio.to_thread(db_get_countries_with_counts)
    users_count = await asyncio.to_thread(db_get_user_count)
    otps_count = await asyncio.to_thread(db_get_otp_count)
    tickets = await asyncio.to_thread(db_get_tickets, "open")
    clones_count = len(load_json(CLONES_FILE, {}))
    exch_count = len(await asyncio.to_thread(db_get_exchange_workers))
    pending_wd = len(db_get_pending_withdrawals())
    msg = (
        f"📊 <b>ꜱᴛᴀᴛɪꜱᴛɪᴄꜱ</b>\n\n"
        f"👥 ᴜꜱᴇʀꜱ: <code>{users_count}</code>\n"
        f"📞 ɴᴜᴍʙᴇʀꜱ: <code>{sum(countries.values())}</code>\n"
        f"🔑 ᴏᴛᴘꜱ: <code>{otps_count}</code>\n"
        f"🎫 ᴛɪᴄᴋᴇᴛꜱ: <code>{len(tickets)}</code>\n"
        f"🤖 ᴄʟᴏɴᴇ ʙᴏᴛꜱ: <code>{clones_count}</code>\n"
        f"🎛 ᴇxᴄʜᴀɴɢᴇ ᴡᴏʀᴋᴇʀꜱ: <code>{exch_count}</code>\n"
        f"💳 ᴘᴇɴᴅɪɴɢ ᴡɪᴛʜᴅʀᴀᴡᴀʟꜱ: <code>{pending_wd}</code>\n"
        f"🔀 ꜰᴏʀᴡᴀʀᴅᴇʀ: <code>{api_status.get('forwarder_total_otps', 0)}</code>\n"
        f"⏭ ᴅᴜᴘʟɪᴄᴀᴛᴇꜱ: <code>{api_status.get('duplicate_otps_skipped', 0)}</code>\n"
        f"⏭ ᴄʟᴏɴᴇ ᴅᴜᴘ: <code>{api_status.get('clone_otp_dedup_skipped', 0)}</code>\n\n"
    )
    for cc, count in list(countries.items())[:10]:
        msg += f"{get_flag_emoji(cc)} {esc(get_country_name(cc))}: <code>{count}</code>\n"
    await update.message.reply_text(msg, parse_mode="HTML")


async def broadcast_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_USER_ID:
        return
    broadcast_waiting[update.effective_user.id] = True
    await update.message.reply_text("📢 ꜱᴇɴᴅ ᴛʜᴇ ᴍᴇꜱꜱᴀɢᴇ ᴛᴏ ʙʀᴏᴀᴅᴄᴀꜱᴛ.")


async def process_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    broadcast_waiting[update.effective_user.id] = False
    msg = update.message
    if not (msg.text or msg.photo):
        await msg.reply_text("❌ Send text or photo.")
        return
    broadcast_choice_waiting[update.effective_user.id] = {
        "msg_chat_id": msg.chat_id,
        "msg_id": msg.message_id,
        "text": msg.text,
        "photo": msg.photo[-1].file_id if msg.photo else None,
        "caption": msg.caption,
    }
    kb = [
        [btn_ok("📤 OWN BOT ONLY", callback_data="bc_own")],
        [btn_ok("📤 ALL BOTS (OWN + CLONES)", callback_data="bc_all")],
        [btn_pri("🔙 Cancel", callback_data="bc_cancel")],
    ]
    await msg.reply_text(
        "📢 <b>WHERE TO SEND?</b>\n\n"
        "👉 <b>OWN BOT</b> — only main OTP bot\n"
        "👉 <b>ALL BOTS</b> — main + all clone bots",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(kb)
    )


async def bc_own_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    data = broadcast_choice_waiting.pop(ADMIN_USER_ID, None)
    if not data:
        await safe_edit(q, "❌ Session expired.")
        return
    await safe_edit(q, "📤 Sending to own bot...")
    asyncio.create_task(_do_broadcast_own(data))


async def bc_all_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    data = broadcast_choice_waiting.pop(ADMIN_USER_ID, None)
    if not data:
        await safe_edit(q, "❌ Session expired.")
        return
    await safe_edit(q, "📤 Sending to all bots...")
    asyncio.create_task(_do_broadcast_all(data))


async def bc_cancel_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.from_user.id != ADMIN_USER_ID:
        return
    broadcast_choice_waiting.pop(ADMIN_USER_ID, None)
    await safe_edit(q, "❌ Broadcast cancelled.")


async def _do_broadcast_own(data: Dict[str, Any]):
    bot = get_bot()
    sent = 0
    failed = 0
    user_ids = await asyncio.to_thread(db_get_all_users)
    for uid in user_ids:
        try:
            if data.get("photo"):
                await bot.send_photo(chat_id=uid, photo=data["photo"], caption=data.get("caption") or "", parse_mode="HTML")
            else:
                await bot.send_message(chat_id=uid, text=data.get("text") or "", parse_mode="HTML")
            sent += 1
        except Exception:
            failed += 1
        await asyncio.sleep(0.05)
    await notify_admin(f"📢 <b>OWN BOT BROADCAST</b>\n\n✅ ꜱᴇɴᴛ: <code>{sent}</code>\n❌ ꜰᴀɪʟᴇᴅ: <code>{failed}</code>")


async def _do_broadcast_all(data: Dict[str, Any]):
    bot = get_bot()
    sent = 0
    failed = 0
    user_ids = await asyncio.to_thread(db_get_all_users)
    for uid in user_ids:
        try:
            if data.get("photo"):
                await bot.send_photo(chat_id=uid, photo=data["photo"], caption=data.get("caption") or "", parse_mode="HTML")
            else:
                await bot.send_message(chat_id=uid, text=data.get("text") or "", parse_mode="HTML")
            sent += 1
        except Exception:
            failed += 1
        await asyncio.sleep(0.05)
    clones = load_json(CLONES_FILE, {})
    clone_sent = 0
    clone_failed = 0
    for cid, c in clones.items():
        clone_bot = get_clone_bot(c.get("bot_token", ""))
        if not clone_bot:
            continue
        users = c.get("users", [])
        for uid in users:
            try:
                if data.get("photo"):
                    await clone_bot.send_photo(chat_id=uid, photo=data["photo"], caption=data.get("caption") or "", parse_mode="HTML")
                else:
                    await clone_bot.send_message(chat_id=uid, text=data.get("text") or "", parse_mode="HTML")
                clone_sent += 1
            except Exception:
                clone_failed += 1
            await asyncio.sleep(0.05)
    await notify_admin(
        f"📢 <b>ALL BOTS BROADCAST</b>\n\n"
        f"<b>Own bot:</b> ✅ <code>{sent}</code> / ❌ <code>{failed}</code>\n"
        f"<b>Clones:</b> ✅ <code>{clone_sent}</code> / ❌ <code>{clone_failed}</code>"
    )


async def servicestatus_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_USER_ID:
        return
    url_line = esc(SERVICE_API_URL) if SERVICE_API_URL else "Not set"
    msg = (
        f"🔗 <b>SERVICE API STATUS</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🌐 <b>URL:</b> <code>{url_line}</code>\n"
        f"🔑 <b>KEY:</b> {'✅ set' if SERVICE_API_KEY else '❌ missing'}"
    )
    await update.message.reply_text(msg, parse_mode="HTML")


async def pushnumbers_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_USER_ID:
        return
    await update.message.reply_text("⏳ Pushing numbers...")
    def _get_all():
        def _op(conn):
            c = conn.cursor()
            c.execute("SELECT phone, country, source, reward FROM numbers")
            return c.fetchall()
        with db_lock:
            return _db_exec(_op) or []
    numbers = await asyncio.to_thread(_get_all)
    if not numbers:
        await update.message.reply_text("❌ No numbers.")
        return
    by_region = {}
    for phone, country, source, reward in numbers:
        region = country or "XX"
        by_region.setdefault(region, []).append((phone, source, reward))
    total_queued = 0
    for region, items in by_region.items():
        source_default = items[0][1] if items else "other"
        reward_default = items[0][2] if items else DEFAULT_OTP_REWARD_PKR
        chunk = []
        for phone, _src, _r in items:
            chunk.append(phone)
            if len(chunk) >= 20:
                _fire_service_push("api/numbers", {
                    "action": "bulk_add",
                    "numbers": chunk,
                    "region": region,
                    "country": get_country_name(region) if region != "XX" else "",
                    "source": source_default,
                    "reward": reward_default,
                })
                total_queued += len(chunk)
                chunk = []
        if chunk:
            _fire_service_push("api/numbers", {
                "action": "bulk_add",
                "numbers": chunk,
                "region": region,
                "country": get_country_name(region) if region != "XX" else "",
                "source": source_default,
                "reward": reward_default,
            })
            total_queued += len(chunk)
    await update.message.reply_text(f"✅ Queued <b>{total_queued}</b> numbers.", parse_mode="HTML")


async def clones_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_USER_ID:
        return
    clones = load_json(CLONES_FILE, {})
    if not clones:
        await update.message.reply_text("❌ No clone bots.")
        return
    kb = []
    for cid, c in clones.items():
        uname = c.get("bot_username", "?")
        owner = c.get("owner_id", "?")
        feats = get_clone_features(c)
        active = "🟢" if feats.get("services_active", True) else "🔴"
        kb.append([btn_pri(f"{active} @{uname} (owner {owner})", callback_data=f"admin_clone_view:{cid}")])
    await update.message.reply_text(
        f"🤖 <b>ᴀʟʟ ᴄʟᴏɴᴇ ʙᴏᴛꜱ ({len(clones)})</b>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(kb)
    )


async def startup_cleanup():
    try:
        deleted = await asyncio.to_thread(cleanup_otpd_numbers_from_pool)
        if deleted > 0:
            logger.info(f"Startup cleanup removed {deleted} numbers")
    except Exception as e:
        logger.error(f"Startup cleanup failed: {e}")


def migrate_services_to_whatsapp() -> int:
    total = 0
    def _op(conn):
        c = conn.cursor()
        c.execute("SELECT id, service FROM otp_history WHERE service IS NOT NULL AND service != '' AND LOWER(service) != 'whatsapp'")
        rows = c.fetchall()
        updates = []
        for rid, svc in rows:
            if not svc:
                continue
            if _is_whatsapp_related(svc):
                updates.append(rid)
        if updates:
            placeholders = ",".join("?" * len(updates))
            c.execute(f"UPDATE otp_history SET service = 'WhatsApp' WHERE id IN ({placeholders})", updates)
        c.execute("SELECT id, source FROM numbers WHERE source IS NOT NULL AND source != '' AND LOWER(source) != 'whatsapp'")
        nrows = c.fetchall()
        nupdates = []
        for rid, src in nrows:
            if not src:
                continue
            if _is_whatsapp_related(src):
                nupdates.append(rid)
        if nupdates:
            placeholders = ",".join("?" * len(nupdates))
            c.execute(f"UPDATE numbers SET source = 'whatsapp' WHERE id IN ({placeholders})", nupdates)
        conn.commit()
        return len(updates) + len(nupdates)
    with db_lock:
        total = int(_db_exec(_op) or 0)
    return total


async def main():
    logger.info("=" * 50)
    logger.info(f"Starting {BOT_NAME}")
    logger.info("=" * 50)

    ensure_debug_file()
    await asyncio.to_thread(migrate_services_to_whatsapp)
    await startup_cleanup()

    application = Application.builder().token(BOT_TOKEN).request(build_http_request()).get_updates_request(build_http_request()).build()

    asyncio.create_task(userbot_otp_processor())
    asyncio.create_task(otp_sender_worker())
    asyncio.create_task(service_push_worker())
    asyncio.create_task(clone_otp_sender_worker())
    asyncio.create_task(numbers_file_sender_worker())
    asyncio.create_task(forwarder_otp_sender_worker())
    asyncio.create_task(run_forwarder_bot_app())
    asyncio.create_task(_voice_cleanup_worker())

    saved_session = get_saved_session()
    if saved_session:
        logger.info("Saved session found — starting userbot.")
        asyncio.create_task(restart_userbot(saved_session))
    else:
        api_status["userbot_status"] = "not_activated"
        logger.warning("No session saved.")

    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.ChatType.PRIVATE,
            group_command_redirect
        ),
        group=-1
    )

    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("admin", admin_command))
    application.add_handler(CommandHandler("number", number_command))
    application.add_handler(CommandHandler("mybot", mybot_command))
    application.add_handler(CommandHandler("support", support_command))
    application.add_handler(CommandHandler("developer", developer_command))
    application.add_handler(CommandHandler("cancel", cancel_command))
    application.add_handler(CommandHandler("skip", skip_photo_command))
    application.add_handler(CommandHandler("stats", stats_command))
    application.add_handler(CommandHandler("broadcast", broadcast_command))
    application.add_handler(CommandHandler("ticket", admin_ticket_command))
    application.add_handler(CommandHandler("remove", remove_command))
    application.add_handler(CommandHandler("remove_local", remove_local_numbers))
    application.add_handler(CommandHandler("cleanup", cleanup_command))
    application.add_handler(CommandHandler("log", log_command))
    application.add_handler(CommandHandler("traffic", traffic_command))
    application.add_handler(CommandHandler("ubdebug", ubdebug_command))
    application.add_handler(CommandHandler("clearlog", clearlog_command))
    application.add_handler(CommandHandler("chatids", chatids_command))
    application.add_handler(CommandHandler("fwdtest", fwdtest_command))
    application.add_handler(CommandHandler("fwdstatus", fwdstatus_command))
    application.add_handler(CommandHandler("servicestatus", servicestatus_command))
    application.add_handler(CommandHandler("pushnumbers", pushnumbers_command))
    application.add_handler(CommandHandler("clones", clones_command))
    application.add_handler(CommandHandler("pre", pre_command))
    application.add_handler(CommandHandler("download", download_command))
    application.add_handler(CommandHandler("usersdebug", usersdebug_command))

    application.add_handler(CallbackQueryHandler(noop_callback, pattern="^noop$"))
    application.add_handler(CallbackQueryHandler(select_currency_callback, pattern="^sel_currency:"))
    application.add_handler(CallbackQueryHandler(wallet_set_callback, pattern="^wallet_set$"))
    application.add_handler(CallbackQueryHandler(wallet_net_callback, pattern="^wallet_net:"))
    application.add_handler(CallbackQueryHandler(wallet_cancel_callback, pattern="^wallet_cancel$"))
    application.add_handler(CallbackQueryHandler(withdraw_start_callback, pattern="^withdraw_start$"))
    application.add_handler(CallbackQueryHandler(withdraw_confirm_callback, pattern="^withdraw_confirm$"))
    application.add_handler(CallbackQueryHandler(withdraw_cancel_callback, pattern="^withdraw_cancel$"))
    application.add_handler(CallbackQueryHandler(admin_withdrawals_callback, pattern="^admin_withdrawals$"))
    application.add_handler(CallbackQueryHandler(wd_view_callback, pattern="^wd_view:"))
    application.add_handler(CallbackQueryHandler(wd_approve_callback, pattern="^wd_approve:"))
    application.add_handler(CallbackQueryHandler(wd_reject_callback, pattern="^wd_reject:"))

    application.add_handler(CallbackQueryHandler(pending_service_upload_callback, pattern="^upsrv:"))
    application.add_handler(CallbackQueryHandler(pending_type_upload_callback, pattern="^upsrv_type:"))
    application.add_handler(CallbackQueryHandler(pending_reward_callback, pattern="^upsrv_reward:"))
    application.add_handler(CallbackQueryHandler(user_search_svc_callback, pattern="^usearch_svc:"))
    application.add_handler(CallbackQueryHandler(user_search_cc_callback, pattern="^usearch_cc:"))
    application.add_handler(CallbackQueryHandler(user_search_cancel_callback, pattern="^usearch_cancel$"))
    application.add_handler(CallbackQueryHandler(user_search_back_callback, pattern="^usearch_back$"))
    application.add_handler(CallbackQueryHandler(bot_edit_callback, pattern="^bedit:"))
    application.add_handler(CallbackQueryHandler(admin_session_callback, pattern="^admin_session$"))
    application.add_handler(CallbackQueryHandler(admin_session_set_callback, pattern="^admin_session_set$"))
    application.add_handler(CallbackQueryHandler(admin_session_cancel_set_callback, pattern="^admin_session_cancel_set$"))
    application.add_handler(CallbackQueryHandler(admin_session_clear_callback, pattern="^admin_session_clear$"))
    application.add_handler(CallbackQueryHandler(admin_session_restart_callback, pattern="^admin_session_restart$"))
    application.add_handler(CallbackQueryHandler(admin_stats_callback, pattern="^admin_stats$"))
    application.add_handler(CallbackQueryHandler(admin_broadcast_callback, pattern="^admin_broadcast$"))
    application.add_handler(CallbackQueryHandler(admin_tickets_menu_callback, pattern="^admin_tickets_menu$"))
    application.add_handler(CallbackQueryHandler(admin_remove_callback, pattern="^admin_remove$"))
    application.add_handler(CallbackQueryHandler(admin_clear_all_callback, pattern="^admin_clear_all$"))
    application.add_handler(CallbackQueryHandler(admin_clear_otps_callback, pattern="^admin_clear_otps$"))
    application.add_handler(CallbackQueryHandler(admin_clear_otps_confirm_callback, pattern="^admin_clear_otps_confirm$"))
    application.add_handler(CallbackQueryHandler(admin_log_toggle_callback, pattern="^admin_log_toggle$"))
    application.add_handler(CallbackQueryHandler(admin_otp_toggle_callback, pattern="^admin_otp_toggle$"))
    application.add_handler(CallbackQueryHandler(admin_update_toggle_callback, pattern="^admin_update_toggle$"))
    application.add_handler(CallbackQueryHandler(admin_channels_callback, pattern="^admin_channels$"))
    application.add_handler(CallbackQueryHandler(admin_add_channel_callback, pattern="^admin_add_channel$"))
    application.add_handler(CallbackQueryHandler(delchannel_callback, pattern="^delchannel:"))
    application.add_handler(CallbackQueryHandler(admin_source_groups_callback, pattern="^admin_source_groups$"))
    application.add_handler(CallbackQueryHandler(admin_add_group_callback, pattern="^admin_add_group$"))
    application.add_handler(CallbackQueryHandler(delgroup_callback, pattern="^delgroup:"))
    application.add_handler(CallbackQueryHandler(admin_ub_debug_callback, pattern="^admin_ub_debug$"))
    application.add_handler(CallbackQueryHandler(admin_ub_clear_callback, pattern="^admin_ub_clear$"))
    application.add_handler(CallbackQueryHandler(admin_ub_chats_callback, pattern="^admin_ub_chats$"))
    application.add_handler(CallbackQueryHandler(admin_find_otp_callback, pattern="^admin_find_otp$"))
    application.add_handler(CallbackQueryHandler(admin_find_otp_cancel_callback, pattern="^admin_find_otp_cancel$"))
    application.add_handler(CallbackQueryHandler(admin_traffic_callback, pattern="^admin_traffic$"))
    application.add_handler(CallbackQueryHandler(admin_toggle_clone_callback, pattern="^admin_toggle_clone$"))
    application.add_handler(CallbackQueryHandler(admin_toggle_maint_callback, pattern="^admin_toggle_maint$"))
    application.add_handler(CallbackQueryHandler(admin_back_callback, pattern="^admin_back$"))
    application.add_handler(CallbackQueryHandler(user_panel_callback, pattern="^user_panel$"))
    application.add_handler(CallbackQueryHandler(admin_user_history_callback, pattern="^admin_user_history$"))
    application.add_handler(CallbackQueryHandler(admin_user_manage_callback, pattern="^admin_user_manage$"))
    application.add_handler(CallbackQueryHandler(user_block_callback, pattern="^user_block:"))
    application.add_handler(CallbackQueryHandler(user_unblock_callback, pattern="^user_unblock:"))
    application.add_handler(CallbackQueryHandler(admin_fake_otp_callback, pattern="^admin_fake_otp$"))
    application.add_handler(CallbackQueryHandler(fake_mode_callback, pattern="^fake_mode:"))
    application.add_handler(CallbackQueryHandler(range_refresh_callback, pattern="^range_refresh:"))
    application.add_handler(CallbackQueryHandler(range_cctoggle_callback, pattern="^range_cctoggle:"))

    application.add_handler(CallbackQueryHandler(admin_clones_list_callback, pattern="^admin_clones_list$"))
    application.add_handler(CallbackQueryHandler(admin_clone_view_callback, pattern="^admin_clone_view:"))
    application.add_handler(CallbackQueryHandler(admin_clone_edit_callback, pattern="^admin_clone_edit:"))
    application.add_handler(CallbackQueryHandler(admin_clone_toggle_callback, pattern="^admin_clone_toggle:"))
    application.add_handler(CallbackQueryHandler(admin_clone_delete_callback, pattern="^admin_clone_delete:"))

    application.add_handler(CallbackQueryHandler(bc_own_callback, pattern="^bc_own$"))
    application.add_handler(CallbackQueryHandler(bc_all_callback, pattern="^bc_all$"))
    application.add_handler(CallbackQueryHandler(bc_cancel_callback, pattern="^bc_cancel$"))

    application.add_handler(CallbackQueryHandler(remove_service_callback, pattern="^delservice:"))
    application.add_handler(CallbackQueryHandler(remove_service_country_callback, pattern="^delsvccountry:"))
    application.add_handler(CallbackQueryHandler(remove_country_callback, pattern="^delcountry:"))
    application.add_handler(CallbackQueryHandler(cancel_remove_callback, pattern="^cancel_remove$"))
    application.add_handler(CallbackQueryHandler(joined_callback, pattern="^joined$"))
    application.add_handler(CallbackQueryHandler(getnum_callback, pattern="^getnum$"))
    application.add_handler(CallbackQueryHandler(numtype_callback, pattern="^numtype:"))
    application.add_handler(CallbackQueryHandler(otptype_callback, pattern="^otptype:"))
    application.add_handler(CallbackQueryHandler(countries_callback, pattern="^countries$"))
    application.add_handler(CallbackQueryHandler(country_callback, pattern="^country:"))
    application.add_handler(CallbackQueryHandler(refresh_callback, pattern="^refresh:"))
    application.add_handler(CallbackQueryHandler(cc_toggle_callback, pattern="^cctoggle:"))
    application.add_handler(CallbackQueryHandler(help_callback, pattern="^help$"))
    application.add_handler(CallbackQueryHandler(support_menu_callback, pattern="^support_menu$"))
    application.add_handler(CallbackQueryHandler(create_ticket_callback, pattern="^create_ticket$"))
    application.add_handler(CallbackQueryHandler(admin_tickets_callback, pattern="^admin_tickets_"))
    application.add_handler(CallbackQueryHandler(view_ticket_callback, pattern="^view_ticket:"))
    application.add_handler(CallbackQueryHandler(ticket_status_callback, pattern="^ticket_status:"))
    application.add_handler(CallbackQueryHandler(reply_ticket_callback, pattern="^reply_ticket:"))
    application.add_handler(CallbackQueryHandler(clone_start_callback, pattern="^clone_start$"))
    application.add_handler(CallbackQueryHandler(clone_cancel_callback, pattern="^clone_cancel$"))

    application.add_handler(CallbackQueryHandler(exchange_panel_callback, pattern="^exchange_panel$"))
    application.add_handler(CallbackQueryHandler(exchange_add_start, pattern="^exch_add_start$"))
    application.add_handler(CallbackQueryHandler(exchange_add_service_cb, pattern="^exch_add_svc:"))
    application.add_handler(CallbackQueryHandler(exchange_my_numbers_callback, pattern="^exch_my_numbers$"))
    application.add_handler(CallbackQueryHandler(exchange_delete_number_callback, pattern="^exch_del:"))
    application.add_handler(CallbackQueryHandler(exchange_requests_callback, pattern="^exch_requests$"))
    application.add_handler(CallbackQueryHandler(exchange_view_request_callback, pattern="^exch_req_view:"))
    application.add_handler(CallbackQueryHandler(exchange_accept_callback, pattern="^exch_accept:"))
    application.add_handler(CallbackQueryHandler(exchange_decline_callback, pattern="^exch_decline:"))
    application.add_handler(CallbackQueryHandler(exchange_request_otp_callback, pattern="^exch_reqotp:"))
    application.add_handler(CallbackQueryHandler(exchange_approve_otp_callback, pattern="^exch_approveotp:"))
    application.add_handler(CallbackQueryHandler(exchange_reject_otp_callback, pattern="^exch_rejectotp:"))
    application.add_handler(CallbackQueryHandler(exchange_send_step2_number_callback, pattern="^exch_sendstep2num:"))
    application.add_handler(CallbackQueryHandler(exchange_step2_otp_callback, pattern="^exch_step2otp:"))
    application.add_handler(CallbackQueryHandler(exchange_step2_password_callback, pattern="^exch_step2pw:"))
    application.add_handler(CallbackQueryHandler(exchange_step2_2fa_choice_callback, pattern="^exch_2fa_step2_"))
    application.add_handler(CallbackQueryHandler(exchange_cancel_callback, pattern="^exch_cancel$"))
    application.add_handler(CallbackQueryHandler(user_exchange_given_service_cb, pattern="^uex_given:"))
    application.add_handler(CallbackQueryHandler(user_exchange_wanted_service_cb, pattern="^uex_wanted:"))
    application.add_handler(CallbackQueryHandler(user_exchange_country_cb, pattern="^uex_country:"))
    application.add_handler(CallbackQueryHandler(user_exchange_number_cb, pattern="^uex_num:"))
    application.add_handler(CallbackQueryHandler(user_exchange_cancel_request_cb, pattern="^uex_cancelreq:"))
    application.add_handler(CallbackQueryHandler(exchange_cancel_user_state_cb, pattern="^uex_cancel$"))
    application.add_handler(CallbackQueryHandler(exchange_back_wanted_cb, pattern="^uex_back_wanted$"))
    application.add_handler(CallbackQueryHandler(exchange_back_country_cb, pattern="^uex_back_country$"))
    application.add_handler(CallbackQueryHandler(user_2fa_step1_choice_callback, pattern="^u_2fa_step1_"))
    application.add_handler(CallbackQueryHandler(user_request_step2_otp_callback, pattern="^u_req_step2otp:"))
    application.add_handler(CallbackQueryHandler(user_approve_step2_otp_callback, pattern="^u_approve_step2otp:"))
    application.add_handler(CallbackQueryHandler(user_reject_step2_otp_callback, pattern="^u_reject_step2otp:"))
    application.add_handler(CallbackQueryHandler(admin_exch_workers_callback, pattern="^admin_exch_workers$"))
    application.add_handler(CallbackQueryHandler(admin_exch_add_worker_callback, pattern="^admin_exch_add_worker$"))
    application.add_handler(CallbackQueryHandler(admin_exch_remove_worker_callback, pattern="^admin_exch_rm_worker:"))
    application.add_handler(CallbackQueryHandler(already_added_callback, pattern="^already_added:"))
    application.add_handler(CallbackQueryHandler(admin_set_usd_rate_callback, pattern="^admin_set_usd_rate$"))
    application.add_handler(CallbackQueryHandler(dl_file_callback, pattern="^dl_file:"))
    application.add_handler(CallbackQueryHandler(dl_files_menu_callback, pattern="^dl_files_menu$"))
    application.add_handler(CallbackQueryHandler(toggle_otp_source_callback, pattern="^toggle_otp_source$"))
    application.add_handler(CallbackQueryHandler(unknown_callback_logger))

    application.add_handler(
        MessageHandler(
            filters.Document.TEXT & filters.Chat(chat_id=NUMBERS_GROUP_ID) & filters.User(user_id=ADMIN_USER_ID),
            handle_admin_document
        )
    )

    application.add_handler(MessageHandler(filters.TEXT | filters.PHOTO, unified_message_handler))
    application.add_error_handler(global_error_handler)

    asyncio.create_task(restore_cloned_bots_async())

    started = await initialize_with_retry(application, max_attempts=15)
    if not started:
        logger.error("Failed to start after retries.")

    asyncio.create_task(startup_notify())

    if not saved_session:
        asyncio.create_task(activation_prompt_loop())

    try:
        stop_event = asyncio.Event()
        await stop_event.wait()
    except asyncio.CancelledError:
        logger.info("Shutting down...")
    finally:
        try:
            await application.updater.stop()
            await application.stop()
            await application.shutdown()
        except Exception:
            pass
        try:
            _db_holder["conn"].close()
        except Exception:
            pass

async def usersdebug_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_USER_ID:
        return
    lines = [
        f"<b>🔍 ᴜꜱᴇʀꜱ ᴅᴇʙᴜɢ</b>",
        f"━━━━━━━━━━━━━━━━━━━━",
        f"📁 <b>USERS_FILE:</b> <code>{esc(USERS_FILE)}</code>",
        f"✅ <b>Exists:</b> {os.path.exists(USERS_FILE)}",
    ]
    if os.path.exists(USERS_FILE):
        try:
            size = os.path.getsize(USERS_FILE)
            lines.append(f"📦 <b>Size:</b> {size} bytes")
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                raw = f.read()
            lines.append(f"📄 <b>First 80 chars:</b>")
            lines.append(f"<code>{esc(raw[:80])}</code>")
            try:
                data = json.loads(raw)
                if isinstance(data, dict):
                    lines.append(f"✅ <b>Valid JSON dict:</b> {len(data)} users")
                    keys = list(data.keys())[:5]
                    if keys:
                        lines.append(f"🔑 <b>Sample IDs:</b> <code>{', '.join(keys)}</code>")
                elif isinstance(data, list):
                    lines.append(f"⚠️ <b>JSON is list:</b> {len(data)} entries")
                else:
                    lines.append(f"❌ <b>JSON type:</b> {type(data).__name__}")
            except json.JSONDecodeError as e:
                lines.append(f"❌ <b>JSON Error:</b> <code>{esc(str(e)[:100])}</code>")
        except Exception as e:
            lines.append(f"❌ <b>Read Error:</b> <code>{esc(str(e)[:100])}</code>")
    try:
        count = len(load_users())
        lines.append(f"📊 <b>load_users() count:</b> <code>{count}</code>")
    except Exception as e:
        lines.append(f"❌ <b>load_users error:</b> {esc(str(e)[:100])}")
    lines.append(f"📁 <b>CWD:</b> <code>{esc(os.getcwd())}</code>")
    await update.message.reply_text("\n".join(lines), parse_mode="HTML")

async def unknown_callback_logger(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    logger.warning(f"UNHANDLED_CALLBACK | {q.data}")
    try:
        await q.answer("⚠️ Unknown action", show_alert=False)
    except Exception:
        pass


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped.")
    except Exception as e:
        logger.error(f"FATAL: {e}", exc_info=True)
        sys.exit(1)
