"""MongoDB Atlas persistence layer for CodeVerse.

Reads MONGODB_URL and MONGODB_DB from environment or local .env file (which is gitignored).
Never returns or logs credentials.
"""

import os
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_dotenv():
    env_path = ROOT / ".env"
    if not env_path.is_file():
        return
    try:
        for line in env_path.read_text(encoding="utf8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = val
    except OSError:
        pass


_load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL", "")
MONGODB_DB = os.getenv("MONGODB_DB", "codeverse")

_client = None
_db = None


def get_db():
    global _client, _db
    if not MONGODB_URL:
        return None
    if _db is not None:
        return _db
    try:
        from pymongo import MongoClient

        _client = MongoClient(MONGODB_URL, serverSelectionTimeoutMS=6000)
        _client.admin.command("ping")
        _db = _client[MONGODB_DB]
        return _db
    except Exception:
        return None


def sync_catalog():
    db = get_db()
    if db is None:
        return {"connected": False}
    from pymongo import UpdateOne
    from .curriculum import MISSIONS, WORLDS
    from .syllabus import SYLLABUS

    now = time.time()
    if WORLDS:
        db.worlds.bulk_write(
            [
                UpdateOne({"_id": w["id"]}, {"$set": {**w, "_updated": now}}, upsert=True)
                for w in WORLDS
            ],
            ordered=False,
        )
    if MISSIONS:
        db.missions.bulk_write(
            [
                UpdateOne(
                    {"_id": m["id"]},
                    {"$set": {**m, "_updated": now}},
                    upsert=True,
                )
                for m in MISSIONS.values()
            ],
            ordered=False,
        )
    if SYLLABUS:
        db.syllabus.bulk_write(
            [
                UpdateOne(
                    {"_id": mod["id"]},
                    {"$set": {**mod, "_updated": now}},
                    upsert=True,
                )
                for mod in SYLLABUS
            ],
            ordered=False,
        )
    return status()


def save_tutorial(user_id, item_id, url, label):
    db = get_db()
    if db is None:
        return
    try:
        db.tutorials.update_one(
            {"_id": f"{user_id}:{item_id}"},
            {
                "$set": {
                    "user_id": user_id,
                    "mission": item_id,
                    "url": url,
                    "label": label,
                    "updated": time.time(),
                }
            },
            upsert=True,
        )
    except Exception:
        pass


def delete_tutorial(user_id, item_id):
    db = get_db()
    if db is None:
        return
    try:
        db.tutorials.delete_one({"_id": f"{user_id}:{item_id}"})
    except Exception:
        pass


def save_draft(user_id, mission_id, code):
    db = get_db()
    if db is None:
        return
    try:
        db.drafts.update_one(
            {"_id": f"{user_id}:{mission_id}"},
            {
                "$set": {
                    "user_id": user_id,
                    "mission": mission_id,
                    "code": code,
                    "updated": time.time(),
                }
            },
            upsert=True,
        )
    except Exception:
        pass


def save_user(user_doc):
    db = get_db()
    if db is None:
        return
    try:
        safe = {k: v for k, v in user_doc.items() if k != "password"}
        db.users.update_one(
            {"_id": safe["id"]},
            {"$set": {**safe, "_updated": time.time()}},
            upsert=True,
        )
    except Exception:
        pass


def save_user_preferences(user_id, nickname, preferences):
    db = get_db()
    if db is None:
        return
    try:
        db.users.update_one(
            {"_id": user_id},
            {
                "$set": {
                    "id": user_id,
                    "nickname": nickname,
                    "preferences": preferences,
                    "email": preferences.get("email", ""),
                    "reminders_enabled": bool(preferences.get("reminders_enabled", True)),
                    "reminder_time": preferences.get("reminder_time", "09:00"),
                    "_updated": time.time(),
                }
            },
            upsert=True,
        )
    except Exception:
        pass


def mark_reminder_sent(user_id, date_key):
    db = get_db()
    if db is None:
        return
    try:
        db.users.update_one(
            {"_id": user_id},
            {"$set": {"last_reminder_date": date_key, "_updated": time.time()}},
        )
    except Exception:
        pass


def status():
    db = get_db()
    if db is None:
        return {
            "engine": "sqlite",
            "mongodb_configured": bool(MONGODB_URL),
            "mongodb_connected": False,
        }
    try:
        return {
            "engine": "mongodb",
            "database": MONGODB_DB,
            "mongodb_configured": True,
            "mongodb_connected": True,
            "collections": {
                "worlds": db.worlds.count_documents({}),
                "missions": db.missions.count_documents({}),
                "syllabus": db.syllabus.count_documents({}),
                "tutorials": db.tutorials.count_documents({}),
                "drafts": db.drafts.count_documents({}),
                "users": db.users.count_documents({}),
            },
        }
    except Exception:
        return {
            "engine": "sqlite",
            "mongodb_configured": bool(MONGODB_URL),
            "mongodb_connected": False,
        }
