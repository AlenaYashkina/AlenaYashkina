"""Offline portfolio illustration, not production scheduler code.

Run: python telegram_scheduler_demo.py
Uses fictional destinations/listings and timestamps. No Telegram API, no
credentials, no access to the actual queue, and no messages are sent.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


@dataclass(frozen=True)
class Rule:
    chat_gap_minutes: int
    listing_gap_minutes: int
    media_required: bool = True
    confirmed: bool = True
    enabled: bool = True


def dry_run(rule, now, last_chat, last_listing, has_photo, moderation_hold=False):
    """Return a deterministic scheduling decision, without sending anything."""
    if not rule.enabled:
        return "SKIP: disabled"
    if not rule.confirmed:
        return "HOLD: rules unconfirmed"
    if moderation_hold:
        return "HOLD: review moderation"
    if rule.media_required and not has_photo:
        return "SKIP: media required"
    if last_chat and now - last_chat < timedelta(minutes=rule.chat_gap_minutes):
        return "WAIT: chat interval"
    if last_listing and now - last_listing < timedelta(minutes=rule.listing_gap_minutes):
        return "WAIT: listing cooldown"
    return "READY: dry-run only"


if __name__ == "__main__":
    now = datetime(2026, 1, 15, 12, tzinfo=timezone.utc)
    one_hour_weekly = Rule(60, 7 * 24 * 60)
    daily = Rule(24 * 60, 24 * 60)
    scenarios = [
        ("Community A / same listing yesterday", one_hour_weekly,
         now - timedelta(hours=2), now - timedelta(days=1), True, False,
         "WAIT: listing cooldown"),
        ("Community A / different listing", one_hour_weekly,
         now - timedelta(hours=2), None, True, False, "READY: dry-run only"),
        ("Community A / just posted", one_hour_weekly,
         now - timedelta(minutes=20), None, True, False, "WAIT: chat interval"),
        ("Community B / daily limit", daily,
         now - timedelta(hours=12), None, True, False, "WAIT: chat interval"),
        ("Community B / missing image", daily,
         None, None, False, False, "SKIP: media required"),
        ("Community C / unclear rules", Rule(60, 60, confirmed=False),
         None, None, True, False, "HOLD: rules unconfirmed"),
        ("Community C / moderation signal", Rule(60, 60),
         None, None, True, True, "HOLD: review moderation"),
    ]
    for name, rule, last_chat, last_listing, photo, hold, expected in scenarios:
        actual = dry_run(rule, now, last_chat, last_listing, photo, hold)
        assert actual == expected, (name, actual, expected)
        print(f"{name:42} {actual}")
    print(f"\n{len(scenarios)} synthetic scenarios passed. No messages sent.")
