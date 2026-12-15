# -*- coding: utf-8 -*-
"""
JXE BR RANK GLORY — Integrated Guest Account Generator
Merged with SIAM CODEX MajorLogin parser, Ping heartbeat, and strict validation.
"""

import hmac
import hashlib
import re
import requests
import string
import random
import json
import time
import os
import uuid
import threading
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Optional, List, Any, Tuple

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
import urllib3
import socket

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
try:
    import urllib3.util.connection as _u3_conn
    _u3_conn.allowed_gai_family = lambda: socket.AF_INET
except Exception:
    pass

# ==================== CONFIG ====================
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ACCOUNTS_FILE = os.path.join(CURRENT_DIR, "accounts.json")
DEVICES_FILE = os.path.join(CURRENT_DIR, "devices.json")


class Config:
    ACCOUNTS_FILE = ACCOUNTS_FILE
    DEVICES_FILE = DEVICES_FILE

    API_HEX_KEY = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
    API_SECRET_KEY = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
    CLIENT_SECRET = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"

    AES_KEY = b"Yg&tc%DEuh6%Zc^8"
    AES_IV = b"6oyZDr22E3ychjM%"

    APP_ID = 100067
    RELEASE_VER = "OB55"
    GAME_VERSION = "1.134.21"
    GAME_VERSION_CODE = "2019121269"
    UNITY_VERSION = "2018.4.12f1"
    MSDK_UA = f"GarenaMSDK/4.0.42(NX809J ;Android 9;en;US;app {GAME_VERSION} 2024010012;)"

    URL_GUEST_REGISTER = "https://100067.connect.garena.com/api/v2/oauth/guest:register"
    URL_TOKEN_GRANT = "https://100067.connect.garena.com/api/v2/oauth/guest/token:grant"
    DEFAULT_LOGIN_HOST = "loginbp.ppmainecoonghj.com"
    DEFAULT_LOGIN_URL = f"https://{DEFAULT_LOGIN_HOST}"
    DEFAULT_GOP_URL = "https://ffmconnect.ppmainecoonghj.com"

    REGION_LANG = {
        "BD": "bn", "IND": "hi", "PK": "ur", "SG": "en", "ID": "id",
        "ME": "ar", "CIS": "ru", "TH": "th", "EU": "en", "US": "en",
        "SAC": "es", "LK": "en", "VN": "vi", "BR": "pt", "NA": "en"
    }

    BRAND = "XMahd"
    PASSWORD_PREFIX = "XMahd"
    NICK_PREFIX = "XMahd"


REGIONAL_IPS = {
    "BD": ["103.145.210.140", "103.191.178.178", "103.191.179.228", "103.205.180.12", "103.108.144.50"],
    "IND": ["103.212.144.10", "49.36.128.45", "106.51.72.18", "117.211.89.20"],
    "ME": ["178.130.120.15", "82.167.12.33", "212.100.220.14"],
    "SG": ["103.252.112.5", "118.189.15.22", "165.225.112.44"],
    "ID": ["103.10.66.12", "180.252.88.19", "114.124.200.55"],
    "PK": ["110.37.224.15", "182.185.120.25"],
}

REGIONAL_AREAS = {
    "BD": [("Dhaka", "A"), ("Chittagong", "B"), ("Rajshahi", "C"), ("Sylhet", "E"), ("Khulna", "D")],
    "IND": [("Mumbai", "A"), ("Delhi", "B"), ("Bangalore", "C"), ("Kolkata", "D")],
    "ME": [("Riyadh", "A"), ("Dubai", "B"), ("Jeddah", "C"), ("Cairo", "D")],
    "SG": [("Singapore", "A")],
    "ID": [("Jakarta", "A"), ("Surabaya", "B"), ("Bandung", "C")],
    "PK": [("Karachi", "A"), ("Lahore", "B"), ("Islamabad", "C")],
}

DEVICES = [
    ("Asus ASUS_AI2501_B", "Android OS 12 / API-31 (SP1A.210812.016.C2)", "Adreno (TM) 640", "OpenGL ES 3.2"),
    ("Redmi Note 12 Pro", "Android OS 13 / API-33 (TP1A.220624.014)", "Adreno (TM) 618", "OpenGL ES 3.2"),
    ("Samsung SM-M135F", "Android OS 13 / API-33 (TP1A.220624.014)", "Mali-G68", "OpenGL ES 3.2"),
    ("Realme RMX3630", "Android OS 12 / API-31 (SP1A.210812.016)", "Adreno (TM) 610", "OpenGL ES 3.2"),
    ("Vivo V2149", "Android OS 13 / API-33 (TP1A.220624.014)", "Adreno (TM) 642L", "OpenGL ES 3.2"),
    ("OnePlus CPH2411", "Android OS 13 / API-33 (TP1A.220624.014)", "Adreno (TM) 730", "OpenGL ES 3.2"),
    ("Poco M4 Pro 5G", "Android OS 12 / API-31 (SP1A.210812.016)", "Mali-G57 MC2", "OpenGL ES 3.2"),
]

FIELD_22 = bytes.fromhex(
    "47475245010101008202000048d0c6912766f3f72cedb7201cf7a7098d74888b"
    "9eb4070aec58e1cd29f26559fb3b8d32cc302d17c00fe629c20b94bece7b7586"
    "7df5d2c63ad694fe754b06ca5f200fcc316532ee2d705c69d64e873a976d73f1"
    "bada85dedb1271bfd90f13e6eb1f607b197ea5741550829c40b5b9ab59f305fd"
    "460c462ac2ba9a50561b453053303105b3329e6aef4bf468da4ae276023c26fa"
    "39932d0ec40d874a849550e72f67b2f1e0974f835df6a8b5f3cd886483abd0da"
    "7cbccc6cd4df72aa5b104e63ea2bfeaf7b08d5176d2a9b128b8630468f625392"
    "397e2e43f63969e842f6e2c001c6da1cab2660eacaf8fdbc20520e1316a53840"
    "6c480f3eefae89171f542b6aa5a8da797673764b0b05ac26a31511759cbdad68"
    "26ab621d208e0cf5282a76eb8453f8f768fd8d52dd408d64c0063149605de6af"
    "9b34bdf22202ea8d132cd797bbfb6ac72455000c493b18085957df0144f73b36"
    "b1aec77f8f5ca3c838d1c2b7e065db59df08b0e8b87dc6769a12ed8ed729c5a3"
    "c58468afc6f0c52604a3448b3dbca6a587ccff08bbdcd22e7671699499427421"
    "42f52f837bfe97f49c801cad0b2d3fd22101188bd5e1dafeeabc4259abe0c7f2"
    "b96c5ded89eac5843e7cb95177755b6cf63edd6abaccf03fadcb7084988b2c28"
    "d7f3574da8775f6a2de3a429513837ad8319fefa6eb9bfaa1a1a8b06f9d58778"
    "c953ab1fc38b4569879416e65625d15ce233cbfffb2cbd56aeb16e07e05da7a5"
    "2bff20f1d4e11643a328b28105ab74256507f9fccab3bfd0575b4b6fb0fdbeb4"
    "48c9a1e4e780a4dfdabb2b487cd83f42764816d9a6f3e313349b95ce6fb5ca6d"
    "bb60d2f5c3b5157da94c84e2b7ce0e47e5dcbf4d7c146089b104979a5627e4f7"
    "0a0a8d51a9ce358761119e0eb5ec3d2d7fea4f87227f9dfeaeb3a4ccd2b4cd38"
    "caa754c827d45ff0d00d520db11a49fdb6f0b4010203"
)

KEYSTREAM = bytes([
    0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37, 0x30,
    0x30, 0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37,
    0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30, 0x31,
    0x37, 0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30,
])

_VERSION_CONFIG_CACHE: Dict[str, Tuple[str, str, str, str, str]] = {}
_VERCFG_SIGN_CACHE: Dict[str, str] = {"IND": "1.6168622e0868ddbd", "BD": "1.9393e7b8e53e8aeb"}
DEFAULT_VERCFG_SIGN = "1.9393e7b8e53e8aeb"

_REG_LOCK = threading.Lock()
_LAST_REG_AT = 0.0
_REG_MIN_GAP = 1.4
_REG_COOLDOWN_UNTIL = 0.0
_FILE_LOCK = threading.Lock()


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def utc_now_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def encode_varint(n: int) -> bytes:
    if n < 0:
        n &= (1 << 64) - 1
    res = bytearray()
    while True:
        towrite = n & 0x7F
        n >>= 7
        if n:
            res.append(towrite | 0x80)
        else:
            res.append(towrite)
            break
    return bytes(res)


def decode_varint(data: bytes, offset: int) -> Tuple[Optional[int], int]:
    result = 0
    shift = 0
    while offset < len(data):
        b = data[offset]
        offset += 1
        result |= (b & 0x7F) << shift
        if not (b & 0x80):
            return result, offset
        shift += 7
        if shift > 64:
            return None, offset
    return None, offset


def decode_protobuf_dict(data: bytes) -> dict:
    result: Dict[str, Any] = {}
    offset = 0
    while offset < len(data):
        tag, offset = decode_varint(data, offset)
        if tag is None:
            break
        wire_type = tag & 0x07
        field_num = str(tag >> 3)
        if wire_type == 0:
            val, offset = decode_varint(data, offset)
            result[field_num] = {"type": "int", "data": val}
        elif wire_type == 2:
            length, offset = decode_varint(data, offset)
            if length is None or offset + length > len(data):
                break
            val_bytes = data[offset:offset + length]
            offset += length
            try:
                result[field_num] = {"type": "str", "data": val_bytes.decode("utf-8")}
            except Exception:
                result[field_num] = {"type": "bytes", "data": val_bytes}
        elif wire_type == 1:
            if offset + 8 > len(data):
                break
            offset += 8
        elif wire_type == 5:
            if offset + 4 > len(data):
                break
            offset += 4
        else:
            break
    return result


def create_proto(fields: Dict[Any, Any]) -> bytes:
    buf = bytearray()
    for fn in sorted(int(k) for k in fields.keys()):
        value = fields[fn] if fn in fields else fields.get(str(fn))
        if value is None:
            continue
        if isinstance(value, bool):
            buf.extend(encode_varint((fn << 3) | 0))
            buf.extend(encode_varint(int(value)))
        elif isinstance(value, int):
            buf.extend(encode_varint((fn << 3) | 0))
            buf.extend(encode_varint(value))
        elif isinstance(value, str):
            enc = value.encode("utf-8")
            buf.extend(encode_varint((fn << 3) | 2))
            buf.extend(encode_varint(len(enc)))
            buf.extend(enc)
        elif isinstance(value, (bytes, bytearray)):
            buf.extend(encode_varint((fn << 3) | 2))
            buf.extend(encode_varint(len(value)))
            buf.extend(value)
        elif isinstance(value, dict):
            sub = create_proto(value)
            buf.extend(encode_varint((fn << 3) | 2))
            buf.extend(encode_varint(len(sub)))
            buf.extend(sub)
    return bytes(buf)


def aes_cbc_encrypt(data: bytes) -> bytes:
    cipher = AES.new(Config.AES_KEY, AES.MODE_CBC, Config.AES_IV)
    return cipher.encrypt(pad(data, AES.block_size))


def _parse_major_login_res(raw: bytes) -> Optional[Dict[str, Any]]:
    """Strict protobuf parser for MajorLogin response to verify JWT structure."""
    if not raw or len(raw) < 20:
        return None
    offsets = [0, 64] + [o for o in range(1, min(128, len(raw))) if o != 64]
    for off in offsets:
        if off >= len(raw):
            continue
        buf = raw[off:]
        pos = 0
        n = len(buf)
        fields: Dict[int, Any] = {}
        ok = True
        while pos < n:
            key = shift = 0
            while pos < n:
                b = buf[pos]
                pos += 1
                key |= (b & 0x7F) << shift
                if not (b & 0x80):
                    break
                shift += 7
                if shift > 63:
                    ok = False
                    break
            else:
                ok = False
            if not ok or key == 0:
                ok = False
                break
            fn, wt = key >> 3, key & 7
            if fn == 0:
                ok = False
                break
            if wt == 0:
                v = shift = 0
                while pos < n:
                    b = buf[pos]
                    pos += 1
                    v |= (b & 0x7F) << shift
                    if not (b & 0x80):
                        break
                    shift += 7
                    if shift > 63:
                        ok = False
                        break
                else:
                    ok = False
                if not ok:
                    break
                fields.setdefault(fn, v)
            elif wt == 2:
                ln = shift = 0
                while pos < n:
                    b = buf[pos]
                    pos += 1
                    ln |= (b & 0x7F) << shift
                    if not (b & 0x80):
                        break
                    shift += 7
                    if shift > 63:
                        ok = False
                        break
                else:
                    ok = False
                if not ok or pos + ln > n:
                    ok = False
                    break
                fields.setdefault(fn, buf[pos:pos + ln])
                pos += ln
            elif wt == 1:
                if pos + 8 > n:
                    ok = False
                    break
                pos += 8
            elif wt == 5:
                if pos + 4 > n:
                    ok = False
                    break
                pos += 4
            else:
                ok = False
                break

        if ok and pos == n and 8 in fields and isinstance(fields[8], bytes):
            try:
                jwt_tok = fields[8].decode("utf-8").strip()
                if len(jwt_tok) > 40 and "." in jwt_tok:
                    reg_str = fields.get(2, b"").decode("utf-8", errors="ignore").strip() if isinstance(fields.get(2), bytes) else ""
                    url_str = fields.get(10, b"").decode("utf-8", errors="ignore").strip() if isinstance(fields.get(10), bytes) else ""
                    acc_num = str(fields.get(1, "")) if isinstance(fields.get(1), int) else ""
                    ak_bytes = fields.get(22) if isinstance(fields.get(22), (bytes, bytearray)) and len(fields.get(22)) == 16 else b""
                    iv_bytes = fields.get(23) if isinstance(fields.get(23), (bytes, bytearray)) and len(fields.get(23)) == 16 else b""
                    st_val = fields.get(21) if isinstance(fields.get(21), int) else None
                    return {
                        "jwt_token": jwt_tok,
                        "region": reg_str,
                        "server_url": url_str,
                        "account_id": acc_num,
                        "server_time": st_val,
                        "aes_ak": ak_bytes.hex() if ak_bytes else "",
                        "iv_i": iv_bytes.hex() if iv_bytes else "",
                        "__RAW_HEX__": raw.hex(),
                        "__OFFSET__": off,
                    }
            except Exception:
                pass
    return None


_FIELD_102_BYTES = create_proto({8: 3602980918476556118})


def _save_device_entry(uid_key: str, device_id: str, client_ip: str, dev_tuple: Optional[Tuple[str, str, str, str]] = None) -> None:
    model, sys_sw, gpu_r, gpu_v = dev_tuple or random.choice(DEVICES)
    brand = model.split()[0] if model else "Xiaomi"
    with _FILE_LOCK:
        try:
            devs = {}
            if os.path.exists(Config.DEVICES_FILE):
                with open(Config.DEVICES_FILE, "r", encoding="utf-8") as f:
                    d = json.load(f)
                    if isinstance(d, dict):
                        devs = d
            devs[str(uid_key)] = {
                "unique_device_id": device_id,
                "client_ip": client_ip,
                "brand": brand,
                "model": model,
                "gpu_renderer": gpu_r,
                "gpu_version": gpu_v,
                "system_software": sys_sw,
            }
            tmp = Config.DEVICES_FILE + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(devs, f, indent=2)
            os.replace(tmp, Config.DEVICES_FILE)
        except Exception:
            pass


def generate_random_name(prefix: str = "JXE") -> str:
    clean_pfx = (prefix or "JXE").strip().rstrip("_")
    chars = string.ascii_uppercase + string.digits
    suffix = "".join(random.choices(chars, k=5))
    return f"{clean_pfx}_{suffix}"


def generate_password() -> str:
    return "".join(random.choices(string.ascii_letters + string.digits, k=32))


def fetch_version_config(region: str = "BD", session: Optional[requests.Session] = None) -> Tuple[str, str, str, str, str]:
    reg = region.upper()
    if reg in _VERSION_CONFIG_CACHE:
        return _VERSION_CONFIG_CACHE[reg]

    app_version = "2.133.1" if reg == "IND" else "1.134.1"
    s = session or requests.Session()
    _ps_pkg = "com.dts.freefiremax" if reg == "IND" else "com.dts.freefireth"
    try:
        ps = s.get(
            f"https://play.google.com/store/apps/details?id={_ps_pkg}&hl=en&gl=US",
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=3,
            verify=False,
        )
        if ps.status_code == 200:
            matches = re.findall(r'\[\[\["(\d+\.\d+\.\d+)"\]\]', ps.text)
            if matches:
                best = max(matches, key=lambda v: tuple(int(x) for x in v.split(".")))
                if tuple(int(x) for x in best.split(".")) >= (1, 134, 1):
                    app_version = best
    except Exception:
        pass

    lang = Config.REGION_LANG.get(reg, "en")
    url = (
        f"https://version.ggwhitehawk.com/live/ver.php?version={app_version}"
        f"&lang={lang}&device=android&channel=android&appstore=googleplay"
        f"&region={reg}&whitelist_version=1.3.0&whitelist_sp_version=1.0.0"
    )
    res = (Config.RELEASE_VER, Config.GAME_VERSION, Config.DEFAULT_LOGIN_URL, Config.DEFAULT_GOP_URL, app_version)
    try:
        r = s.get(url, timeout=5, verify=False)
        if r.status_code == 200:
            j = r.json()
            server_url = j.get("server_url") or Config.DEFAULT_LOGIN_URL
            remote_version = j.get("remote_version") or Config.GAME_VERSION
            latest_release = j.get("latest_release_version") or Config.RELEASE_VER
            gops = [u.strip() for u in j.get("gop_url", "").split(";") if u.strip()]
            gop_1 = gops[0] if gops else Config.DEFAULT_GOP_URL
            if j.get("vercfg_sign"):
                _VERCFG_SIGN_CACHE[reg] = str(j["vercfg_sign"])
            res = (latest_release, remote_version, server_url, gop_1, app_version)
    except Exception:
        pass

    _VERSION_CONFIG_CACHE[reg] = res
    return res


def build_login_and_data_payloads(
    access_token: str,
    open_id: str,
    platform: Any,
    game_version: str,
    lang_code: str = "en",
    region: str = "BD",
    client_ip: Optional[str] = None,
    device_id: Optional[str] = None,
    device_profile: Optional[Dict[str, Any]] = None,
) -> Tuple[bytes, bytes]:
    device_id = device_id or f"Google|{uuid.uuid4()}"
    plat_str = str(platform)
    plat_int = int(platform) if str(platform).isdigit() else 4
    now_str_val = utc_now_str()

    reg_upper = region.upper()
    if not client_ip or client_ip == "direct":
        ip_pool = REGIONAL_IPS.get(reg_upper, REGIONAL_IPS["BD"])
        client_ip = random.choice(ip_pool)

    area_city, area_state = random.choice(REGIONAL_AREAS.get(reg_upper, REGIONAL_AREAS["BD"]))

    if reg_upper == "IND":
        major_login = {
            3: now_str_val,
            4: "free fire",
            5: 1,
            7: str(game_version),
            8: "Android OS 14 / API-34 (UP1A.231005.007/E156BXXS6AYD4)",
            9: "Handheld",
            10: "airtel",
            11: "CarrierDataNetwork",
            12: 2340,
            13: 1080,
            14: "295",
            15: "ARM64 FP ASIMD AES | 2200 | 8",
            16: 5586,
            17: "Mali-G57 MC2",
            18: "OpenGL ES 3.2 v1.r38p1",
            19: device_id,
            20: client_ip,
            21: lang_code or "en",
            22: str(open_id),
            23: plat_str or "4",
            24: "Handheld",
            25: "samsung SM-A155F",
            26: "IND",
            29: str(access_token),
            30: 1,
            41: "airtel",
            42: "4G",
            57: "7428b253defc164018c604a1ebbfebdf",
            60: 108009,
            61: 3859,
            62: 5023,
            64: 3987,
            65: 108009,
            66: 3987,
            67: 108009,
            70: 4,
            73: 3,
            74: "/data/app/~~OlJmIW-Yzl-44x2WnJP4Nw==/com.garena.game.ffi-_eDk_pQQMiFk1YUeqwJBvQ==/lib/arm64",
            76: 3,
            77: "dd9d4c174e0472d34b7fd34bd5924bc9|/data/app/~~OlJmIW-Yzl-44x2WnJP4Nw==/com.garena.game.ffi-_eDk_pQQMiFk1YUeqwJBvQ==/base.apk",
            78: 3,
            79: 2,
            81: "64",
            83: Config.GAME_VERSION_CODE,
            85: 3,
            86: "OpenGLES2",
            87: 8191,
            88: plat_int,
            90: area_city,
            91: area_state,
            92: random.randint(5000, 9500),
            93: "android",
            94: "KqsHT54jON6bxITmlrRyOrXWBqKqZ4BoqPzT/mhtriAfRt2dt7gC8pnAJfj11alcEUA5sD8BshSYQhxXT9RFmU6YzcI1FKK4MwxJcF4+kvelPD1H",
            95: 111207,
            96: '{"cur_rate":null,"support_etc2":false}',
            97: 1,
            99: plat_str or "4",
            100: plat_str or "4",
            102: _FIELD_102_BYTES,
            104: 11921,
            105: 1,
            106: "https://dl-tata.freefireind.in/live/ABHotUpdates/|https://core-tata.freefireind.in/live/ABHotUpdates/|dff941d41e6e3a9e76f05ed71fdc8d87",
            107: _VERCFG_SIGN_CACHE.get("IND", "1.6168622e0868ddbd"),
        }
    else:
        major_login = {
            3: now_str_val,
            4: "free fire",
            5: 1,
            7: str(game_version),
            8: "Android OS 14 / API-34 (UP1A.231005.007/V816.0.15.0.UNQMIXM)",
            9: "Handheld",
            10: "Grameenphone",
            11: "WIFI",
            12: 1666,
            13: 750,
            14: "352",
            15: "ARM64 FP ASIMD AES | 2400 | 8",
            16: 5563,
            17: "Mali-G57 MC2",
            18: "OpenGL ES 3.2 v1.r32p1-01eac0.0a0b917d9265b4c01be9925306306139",
            19: device_id,
            20: client_ip,
            21: lang_code or "en",
            22: str(open_id),
            23: plat_str or "4",
            24: "Handheld",
            25: "Xiaomi 2312DRAABI",
            26: reg_upper,
            29: str(access_token),
            30: 1,
            41: "Grameenphone",
            42: "WIFI",
            57: "7428b253defc164018c604a1ebbfebdf",
            60: 109685,
            61: 58294,
            62: 797,
            63: 18000,
            64: 58818,
            65: 109685,
            66: 58818,
            67: 109685,
            73: 2,
            74: "/data/app/~~cqQgpdMykLQEM3odipXatw==/com.dts.freefireth-G6e5yOt1dtuXG5Ambhj18g==/lib/arm64",
            76: 1,
            77: "b8e0cd5e295eee42f5860d3c86e483dd|/data/app/~~cqQgpdMykLQEM3odipXatw==/com.dts.freefireth-G6e5yOt1dtuXG5Ambhj18g==/base.apk",
            78: 3,
            79: 2,
            81: "64",
            83: Config.GAME_VERSION_CODE,
            85: 3,
            86: "OpenGLES2",
            87: 4095,
            88: plat_int,
            90: area_city,
            91: area_state,
            92: random.randint(5000, 9000),
            93: "android",
            94: "KqsHT4XbSZhqerDNUhjbS3DxG/4+I62zQU2tZFJN91kBUICAlZ5yujshLKvjlk/KiShfKfis8EeB1PMhFHIodWPncZC4fCHYF3TcTwNj95aWY/S3",
            95: 111207,
            96: '{"cur_rate":[60,90,120],"support_etc2":false}',
            97: 1,
            98: 1,
            99: plat_str or "4",
            100: plat_str or "4",
            102: _FIELD_102_BYTES,
            103: 1,
            104: 45174,
            105: 1,
            106: "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|a4332cb1c1a84e51dd77441e4856ed5a",
            107: _VERCFG_SIGN_CACHE.get(reg_upper, DEFAULT_VERCFG_SIGN),
        }

    if isinstance(device_profile, dict):
        if device_profile.get("system_software"):
            major_login[8] = str(device_profile["system_software"])
        if device_profile.get("gpu_renderer"):
            major_login[17] = str(device_profile["gpu_renderer"])
        if device_profile.get("gpu_version"):
            major_login[18] = str(device_profile["gpu_version"])
        if device_profile.get("model"):
            major_login[25] = str(device_profile["model"])

    get_login_data = dict(major_login)
    get_login_data[99] = "0"
    get_login_data[103] = 1

    return aes_cbc_encrypt(create_proto(major_login)), aes_cbc_encrypt(create_proto(get_login_data))


class GarenaClient:
    def __init__(self, session: Optional[requests.Session] = None):
        self.session = session or requests.Session()
        self.last_error = ""

    def register_account(self, password: str, gop_url: str, app_version: str, retries: int = 3, status_cb=None) -> Optional[int]:
        global _LAST_REG_AT, _REG_COOLDOWN_UNTIL
        url = Config.URL_GUEST_REGISTER
        body = {
            "app_id": Config.APP_ID,
            "client_type": 2,
            "password": password,
            "source": 2,
        }
        data_str = json.dumps(body, separators=(",", ":"))
        sig = hmac.new(Config.API_SECRET_KEY.encode(), data_str.encode(), hashlib.sha256).hexdigest()

        for att in range(retries):
            with _REG_LOCK:
                now = time.time()
                wait_until = max(_LAST_REG_AT + _REG_MIN_GAP + random.uniform(0.1, 0.4), _REG_COOLDOWN_UNTIL)
                if wait_until > now:
                    gap = wait_until - now
                    if gap > 2.0 and status_cb:
                        status_cb(f"[RATE LIMIT] Waiting {gap:.1f}s before next guest registration...")
                    time.sleep(gap)
                _LAST_REG_AT = time.time()

            headers = {
                "Host": "100067.connect.garena.com",
                "Accept": "application/json",
                "Accept-Encoding": "gzip",
                "Connection": "Keep-Alive",
                "Content-Type": "application/json; charset=utf-8",
                "User-Agent": Config.MSDK_UA,
                "Authorization": f"Signature {sig}",
            }
            try:
                resp = self.session.post(url, headers=headers, data=data_str, verify=False, timeout=12)
                if resp.status_code == 200:
                    rj = resp.json()
                    uid = rj.get("data", {}).get("uid") or rj.get("uid")
                    if uid:
                        self.last_error = ""
                        return int(uid)
                    self.last_error = f"guest:register missing uid: {rj}"
                elif resp.status_code == 429 or "too_many_requests" in resp.text:
                    ra = resp.headers.get("Retry-After")
                    try:
                        wait_s = max(6.0, min(60.0, float(ra))) if ra else min(20.0, 6.0 * (att + 1))
                    except Exception:
                        wait_s = 8.0 * (att + 1)
                    with _REG_LOCK:
                        _REG_COOLDOWN_UNTIL = max(_REG_COOLDOWN_UNTIL, time.time() + wait_s)
                    self.last_error = f"429 error_too_many_requests (cooldown {wait_s:.0f}s)"
                    if status_cb:
                        status_cb(f"[429 RATE LIMIT] Backing off {wait_s:.0f}s...")
                    time.sleep(wait_s)
                    continue
                else:
                    self.last_error = f"guest:register HTTP {resp.status_code}: {resp.text[:120]}"
            except Exception as e:
                self.last_error = f"guest:register err: {e}"
            time.sleep(0.5 * (att + 1))
        return None

    def grant_token(self, uid: int, password: str, gop_url: str, app_version: str, retries: int = 3) -> Optional[Dict[str, Any]]:
        url = Config.URL_TOKEN_GRANT
        body = {
            "client_id": Config.APP_ID,
            "client_secret": Config.CLIENT_SECRET,
            "client_type": 2,
            "password": password,
            "response_type": "token",
            "uid": int(uid),
        }
        data_str = json.dumps(body, separators=(",", ":"))
        for att in range(retries):
            headers = {
                "Host": "100067.connect.garena.com",
                "Accept": "application/json",
                "Accept-Encoding": "gzip",
                "Connection": "Keep-Alive",
                "Content-Type": "application/json; charset=utf-8",
                "User-Agent": Config.MSDK_UA,
            }
            try:
                resp = self.session.post(url, headers=headers, data=data_str, verify=False, timeout=12)
                if resp.status_code == 200:
                    rj = resp.json()
                    data = rj.get("data", {})
                    if "open_id" in data and "access_token" in data:
                        self.last_error = ""
                        return data
                    self.last_error = f"token:grant bad body: {rj}"
                elif resp.status_code == 429:
                    time.sleep(3.0 * (att + 1))
                    continue
                else:
                    self.last_error = f"token:grant HTTP {resp.status_code}: {resp.text[:120]}"
            except Exception as e:
                self.last_error = f"token:grant err: {e}"
            time.sleep(0.3 * (att + 1))
        return None

    def major_register(
        self,
        release_v: str,
        access_token: str,
        open_id: str,
        name: str,
        game_version: str,
        login_url: str,
        lang: str = "en",
        prefix: str = "JXE",
        sync_ts: Optional[int] = None,
    ) -> Optional[str]:
        base = login_url.rstrip("/")
        url = f"{base}/MajorRegister"
        host_hdr = base.replace("https://", "").replace("http://", "").split("/")[0] or Config.DEFAULT_LOGIN_HOST
        field14 = bytes(ord(c) ^ KEYSTREAM[i % len(KEYSTREAM)] for i, c in enumerate(open_id))
        tag = (prefix or "JXE").strip().rstrip("_")
        sv_str = str(sync_ts or int(time.time()))

        candidates = [
            name[:12],
            f"{tag}{''.join(random.choices(string.ascii_uppercase + string.digits, k=5))}"[:12],
            f"FF_{''.join(random.choices(string.ascii_uppercase + string.digits, k=5))}"[:12],
        ]
        for cand in candidates:
            fields = {
                1: cand,
                2: access_token,
                3: open_id,
                5: 102000007,
                6: 4,
                7: 1,
                8: 4,
                13: 1,
                14: field14,
                15: lang,
                16: 1,
                20: game_version,
                21: 1,
                22: FIELD_22,
            }
            payload = aes_cbc_encrypt(create_proto(fields))
            hdrs = {
                "Host": host_hdr,
                "Accept": "*/*",
                "Accept-Encoding": "deflate, gzip",
                "Authorization": "Bearer",
                "Connection": "Keep-Alive",
                "Content-Type": "application/x-www-form-urlencoded",
                "ReleaseVersion": str(release_v),
                "User-Agent": f"UnityPlayer/{Config.UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
                "X-GA": "v1 1",
                "X-GA-SV": sv_str,
                "X-Unity-Version": Config.UNITY_VERSION,
            }
            for _ in range(2):
                try:
                    resp = self.session.post(url, headers=hdrs, data=payload, verify=False, timeout=12)
                    if resp.status_code == 200:
                        self.last_error = ""
                        return cand
                    body_low = resp.text.lower()
                    self.last_error = f"MajorRegister HTTP {resp.status_code}: {resp.text[:100]}"
                    if "dirty" in body_low or "exist" in body_low or "invalid" in body_low:
                        break
                except Exception as e:
                    self.last_error = f"MajorRegister err: {e}"
                time.sleep(0.2)
        return None

    def major_login(
        self,
        payload: bytes,
        login_url: str,
        release_version: str,
        retries: int = 3,
        sync_ts: Optional[int] = None,
    ) -> Optional[Dict[str, Any]]:
        base = login_url.rstrip("/")
        url = f"{base}/MajorLogin"
        host_hdr = base.replace("https://", "").replace("http://", "").split("/")[0] or Config.DEFAULT_LOGIN_HOST
        sv_str = str(sync_ts or int(time.time()))
        hdrs = {
            "Host": host_hdr,
            "Accept": "*/*",
            "Accept-Encoding": "deflate, gzip",
            "Authorization": "Bearer ",
            "Content-Type": "application/x-www-form-urlencoded",
            "ReleaseVersion": str(release_version),
            "User-Agent": f"UnityPlayer/{Config.UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "X-GA": "v1 1",
            "X-GA-SV": sv_str,
            "X-Unity-Version": Config.UNITY_VERSION,
        }
        for _ in range(retries):
            try:
                resp = self.session.post(url, headers=hdrs, data=payload, verify=False, timeout=10)
                if resp.status_code not in (200, 201) or len(resp.content) < 20:
                    self.last_error = f"MajorLogin HTTP {resp.status_code}: {resp.text[:100]}"
                    continue
                if b"Protection Bypass" in resp.content or b"account banned" in resp.content.lower():
                    self.last_error = "MajorLogin blocked/banned response"
                    return None
                parsed = _parse_major_login_res(resp.content)
                if parsed and parsed.get("jwt_token"):
                    self.last_error = ""
                    return parsed
                self.last_error = "MajorLogin invalid/missing JWT in response"
            except Exception as e:
                self.last_error = f"MajorLogin err: {e}"
                time.sleep(0.05)
        return None

    def choose_region(self, region: str, jwt_token: str, login_url: str, release_version: str, sync_ts: Optional[int] = None) -> bool:
        region_code = region.upper()
        url = f"{login_url.rstrip('/')}/ChooseRegion"
        payload = aes_cbc_encrypt(create_proto({1: region_code}))
        hdrs = {
            "Accept-Encoding": "gzip",
            "Authorization": f"Bearer {jwt_token}",
            "Connection": "Keep-Alive",
            "Content-Type": "application/x-www-form-urlencoded",
            "ReleaseVersion": str(release_version),
            "User-Agent": f"UnityPlayer/{Config.UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "X-GA": "v1 1",
            "X-GA-SV": str(sync_ts or int(time.time())),
            "X-Unity-Version": Config.UNITY_VERSION,
        }
        try:
            r = self.session.post(url, data=payload, headers=hdrs, verify=False, timeout=8)
            return r.status_code == 200
        except Exception:
            return False

    def choose_newbie_choice(self, access_token: str, jwt_token: str, login_url: str, release_version: str, sync_ts: Optional[int] = None) -> bool:
        auth_token = jwt_token or access_token
        payload = aes_cbc_encrypt(create_proto({1: 1}))
        url = f"{login_url.rstrip('/')}/ChooseNewbieChoice"
        hdrs = {
            "User-Agent": f"UnityPlayer/{Config.UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "Accept": "*/*",
            "Accept-Encoding": "deflate, gzip",
            "Authorization": f"Bearer {auth_token}",
            "X-GA": "v1 1",
            "X-GA-SV": str(sync_ts or int(time.time())),
            "ReleaseVersion": str(release_version),
            "Content-Type": "application/x-www-form-urlencoded",
            "X-Unity-Version": Config.UNITY_VERSION,
        }
        try:
            r = self.session.post(url, headers=hdrs, data=payload, verify=False, timeout=8)
            return r.status_code == 200
        except Exception:
            return False

    def ping_heartbeat(self, jwt_token: str, login_url: str, release_version: str, sync_ts: Optional[int] = None) -> bool:
        if not jwt_token:
            return False
        url = f"{login_url.rstrip('/')}/Ping"
        payload = aes_cbc_encrypt(create_proto({1: 1}))
        hdrs = {
            "User-Agent": f"UnityPlayer/{Config.UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "Accept": "*/*",
            "Accept-Encoding": "deflate, gzip",
            "X-GA-SV": str(sync_ts or int(time.time())),
            "Authorization": f"Bearer {jwt_token}",
            "X-GA": "v1 1",
            "ReleaseVersion": str(release_version),
            "Content-Type": "application/x-www-form-urlencoded",
            "X-Unity-Version": Config.UNITY_VERSION,
        }
        try:
            r = self.session.post(url, headers=hdrs, data=payload, verify=False, timeout=8)
            return r.status_code == 200
        except Exception:
            return False

    def get_login_data(self, payload: bytes, jwt_token: str, server_url: str, release_version: str, sync_ts: Optional[int] = None) -> Optional[Dict[str, Any]]:
        base = server_url.rstrip("/")
        url = f"{base}/GetLoginData"
        hdrs = {
            "Accept": "*/*",
            "Accept-Encoding": "deflate, gzip",
            "Authorization": f"Bearer {jwt_token}",
            "Content-Type": "application/x-www-form-urlencoded",
            "Host": base.replace("https://", "").replace("http://", "").split("/")[0],
            "ReleaseVersion": str(release_version),
            "User-Agent": f"UnityPlayer/{Config.UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "X-GA": "v1 1",
            "X-GA-SV": str(sync_ts or int(time.time())),
            "X-Unity-Version": Config.UNITY_VERSION,
            "X-EP-Counter": "1",
        }
        try:
            resp = self.session.post(url, headers=hdrs, data=payload, verify=False, timeout=12)
            if resp.status_code != 200 or len(resp.content) < 20:
                return None
            for off in [0, 64, 48, 32, 16, 8, 4]:
                if off >= len(resp.content):
                    continue
                cand = decode_protobuf_dict(resp.content[off:])
                if cand and any((k in cand or int(k) in cand) for k in ("6", "7", "14", "4", "1")):
                    return cand
            return None
        except Exception:
            return None


def _save_account_record(data: Dict[str, Any], output_filename: Optional[str] = None) -> None:
    filename = output_filename or Config.ACCOUNTS_FILE
    with _FILE_LOCK:
        existing = []
        if os.path.exists(filename):
            try:
                with open(filename, "r", encoding="utf-8") as f:
                    content = json.load(f)
                    if isinstance(content, list):
                        existing = content
            except Exception:
                existing = []
        for acc in existing:
            if str(acc.get("uid")) == str(data.get("uid")):
                return
        existing.append(data)
        try:
            tmp = filename + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(existing, f, indent=2, ensure_ascii=False)
            os.replace(tmp, filename)
        except Exception:
            pass


class AccountGenerator:
    @classmethod
    def create_one(
        cls,
        region: str = "BD",
        prefix: str = "JXE",
        session: Optional[requests.Session] = None,
        custom_password: Optional[str] = None,
        output_filename: Optional[str] = None,
        active_mode: bool = True,
        callback=None,
    ) -> Optional[Dict[str, Any]]:
        api = GarenaClient(session)
        release_v, game_version, login_url, gop_url, app_version = fetch_version_config(region, api.session)
        lang = Config.REGION_LANG.get(region.upper(), "en")

        for _attempt in range(2):
            try:
                sync_ts = int(time.time())
                password = custom_password or generate_password()

                uid = api.register_account(password, gop_url, app_version, status_cb=callback)
                if not uid:
                    if callback and api.last_error:
                        callback(f"[WARN] {api.last_error}")
                    if "429" in api.last_error:
                        break
                    continue

                tok = api.grant_token(uid, password, gop_url, app_version)
                if not tok:
                    if callback and api.last_error:
                        callback(f"[WARN] {api.last_error}")
                    continue

                open_id = tok["open_id"]
                access_token = tok["access_token"]
                platform = tok.get("platform", 4)
                client_ip = random.choice(REGIONAL_IPS.get(region.upper(), REGIONAL_IPS["BD"]))
                device_id = f"Google|{uuid.uuid4()}"
                dev_tuple = random.choice(DEVICES)
                dev_prof = {
                    "model": dev_tuple[0],
                    "system_software": dev_tuple[1],
                    "gpu_renderer": dev_tuple[2],
                    "gpu_version": dev_tuple[3],
                }
                _save_device_entry(uid, device_id, client_ip, dev_tuple=dev_tuple)
                _save_device_entry(open_id, device_id, client_ip, dev_tuple=dev_tuple)

                nick = generate_random_name(prefix)
                mreg_nick = api.major_register(
                    release_v, access_token, open_id, nick, game_version, login_url, lang, prefix=prefix, sync_ts=sync_ts
                )
                if not mreg_nick:
                    if callback and api.last_error:
                        callback(f"[WARN] {api.last_error}")
                    continue
                nick = mreg_nick

                if active_mode:
                    api.choose_newbie_choice(access_token, "", login_url, release_v, sync_ts=sync_ts)

                parsed_login = None
                login_payload = b""
                for _login_att in range(3):
                    mp, lp = build_login_and_data_payloads(
                        access_token, open_id, platform, game_version, lang, region, client_ip,
                        device_id=device_id, device_profile=dev_prof
                    )
                    parsed_login = api.major_login(mp, login_url, release_v, sync_ts=sync_ts)
                    if parsed_login and parsed_login.get("jwt_token"):
                        login_payload = lp
                        break
                    time.sleep(0.05)

                if not parsed_login or not parsed_login.get("jwt_token"):
                    if callback and api.last_error:
                        callback(f"[WARN] {api.last_error}")
                    continue

                jwt_token = parsed_login["jwt_token"]
                server_url_raw = parsed_login.get("server_url") or ""
                account_id = parsed_login.get("account_id") or ""

                if not server_url_raw:
                    api.choose_region(region, jwt_token, login_url, release_v, sync_ts=sync_ts)
                    for _login_att2 in range(3):
                        _, lp2 = build_login_and_data_payloads(
                            access_token, open_id, platform, game_version, lang, region, client_ip,
                            device_id=device_id, device_profile=dev_prof
                        )
                        mp2, _ = build_login_and_data_payloads(
                            access_token, open_id, platform, game_version, lang, region, client_ip,
                            device_id=device_id, device_profile=dev_prof
                        )
                        parsed2 = api.major_login(mp2, login_url, release_v, sync_ts=sync_ts)
                        if parsed2 and parsed2.get("server_url"):
                            parsed_login = parsed2
                            jwt_token = parsed2.get("jwt_token") or jwt_token
                            server_url_raw = parsed2.get("server_url") or ""
                            account_id = parsed2.get("account_id") or account_id
                            login_payload = lp2
                            break
                        time.sleep(0.05)

                if not server_url_raw:
                    continue

                if region.upper() == "IND" and (
                    "client.ind.freefiremobile.com" in str(server_url_raw)
                    or "ppmainecoonghj.com" in str(server_url_raw)
                ):
                    server_url_raw = "https://clientbp.freefireind.in"

                ak_hex = parsed_login.get("aes_ak") or ""
                iv_hex = parsed_login.get("iv_i") or ""
                st_val = parsed_login.get("server_time") or int(time.time())

                level = 1
                exp = 0
                func_addrs = "" if region.upper() == "IND" else "202.81.106.94:39699"
                info_addrs = "" if region.upper() == "IND" else "202.81.106.13:39801"
                activated = False

                if active_mode:
                    api.ping_heartbeat(jwt_token, login_url, release_v, sync_ts=sync_ts)
                    ld_data = api.get_login_data(login_payload, jwt_token, server_url_raw, release_v, sync_ts=sync_ts)
                    if ld_data:
                        activated = True
                        def _gf(f, d=None):
                            v = ld_data.get(str(f), {}).get("data")
                            return v if v is not None else d
                        level = int(_gf(6, 2) or 2)
                        exp = int(_gf(7, 48) or 48)
                        nick = _gf(4, nick) or nick
                        func_addrs = _gf(14, func_addrs) or func_addrs
                        info_addrs = _gf(32, info_addrs) or info_addrs
                        acc_id_ld = _gf(1)
                        if acc_id_ld:
                            account_id = str(acc_id_ld)
                    else:
                        level = 2
                        exp = 48
                    api.choose_newbie_choice(access_token, jwt_token, login_url, release_v, sync_ts=sync_ts)

                record = {
                    "uid": str(uid),
                    "password": password,
                    "account_id": str(account_id or ""),
                    "name": nick,
                    "region": region.upper(),
                    "date_created": now_str(),
                    "jwt_token": jwt_token,
                    "server_url": server_url_raw,
                    "functional_addrs": func_addrs if active_mode else "202.81.106.94:39699",
                    "informational_addrs": info_addrs if active_mode else "202.81.106.13:39801",
                    "access_token": access_token,
                    "server_time": st_val,
                    "aes_ak": ak_hex,
                    "iv_i": iv_hex,
                    "activation": bool(active_mode and activated),
                    "activated": bool(active_mode and activated),
                    "status": "ACTIVE" if (active_mode and activated) else "NON-ACTIVE",
                    "password_source": "custom" if custom_password else "generated",
                    "level": level if active_mode else 1,
                    "exp": exp if active_mode else 0,
                    "bio": None,
                    "bio_status": False,
                }

                _save_account_record(record, output_filename)
                return record

            except Exception:
                time.sleep(0.1)

        return None

    @classmethod
    def generate_batch(
        cls,
        count: int = 4,
        region: str = "BD",
        prefix: str = "JXE",
        active_mode: bool = True,
        callback=None,
    ) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        cb_lock = threading.Lock()

        def _emit(msg: str):
            if callback:
                with cb_lock:
                    callback(msg)

        mode_label = "Active" if active_mode else "Non-Active"
        _emit(f"Initializing JXE {mode_label} Guest Generation ({count} accounts, Region: {region})...")

        def _worker(idx: int) -> Optional[Dict[str, Any]]:
            _emit(f"[Account {idx}/{count}] Generating guest credentials ({prefix}_)...")
            acc = cls.create_one(region=region, prefix=prefix, active_mode=active_mode, callback=_emit)
            if acc:
                _emit(f"[OK] [Account {idx}/{count}] Created: {acc.get('name')} | UID: {acc.get('uid')} | Status: {acc.get('status')}")
                return acc
            _emit(f"[WARN] [Account {idx}/{count}] Generation failed, retrying...")
            retry_acc = cls.create_one(region=region, prefix=prefix, active_mode=active_mode, callback=_emit)
            if retry_acc:
                _emit(f"[OK] [Account {idx}/{count}] Created: {retry_acc.get('name')} | UID: {retry_acc.get('uid')}")
                return retry_acc
            return None

        max_workers = min(max(1, count), 4)
        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            futures = [pool.submit(_worker, idx) for idx in range(1, count + 1)]
            for fut in as_completed(futures):
                try:
                    acc = fut.result()
                    if acc:
                        results.append(acc)
                except Exception:
                    pass

        _emit(f"Generated {len(results)}/{count} JXE accounts successfully.")
        return results


if __name__ == "__main__":
    print("=" * 60)
    print("  JXE BR RANK GLORY — GUEST ACCOUNT GENERATOR")
    print("=" * 60)
    def _print_cb(msg):
        print(f"[*] {msg}")
    res = AccountGenerator.generate_batch(count=4, region="BD", prefix="JXE", callback=_print_cb)
    print(f"\nCompleted! Generated {len(res)} accounts.")
    for r in res:
        print(f"UID: {r['uid']} | Password: {r['password']} | Name: {r['name']}")
