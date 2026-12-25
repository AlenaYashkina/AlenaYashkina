# Rule-aware Telegram publishing automation

**Business problem:** publish apartment listings to relevant Telegram communities without manually checking every community's posting schedule or violating its rules.  
**My role:** operational problem definition, workflow design, AI-assisted implementation, pilot testing, diagnostics and ongoing maintenance.  
**Tools:** Python (AI-assisted), SQLite, Telegram/Telethon, local web control panel, Windows background runner.

## The challenge

Each community has its own posting policy. Some allow one advertisement per hour but the same apartment only once a week; others allow one post per day, require media, or prohibit free advertising. Paid promotion was tried separately and did not produce useful results in that test. A simple timer or one universal schedule would waste time and create moderation risk.

I wanted a system that could handle the repetitive scheduling work while preserving account access, respecting local rules, and giving the operator clear control over when **not** to publish.

## How the workflow was designed

```mermaid
flowchart LR
    A["Review public community rules"] --> B["Store chat-specific rules"]
    C["Listing catalog + photos"] --> D["SQLite publishing queue"]
    B --> D
    D --> E{"Check rules, intervals, media and status"}
    E -->|Missing, blocked or unclear| F["Skip / hold / operator review"]
    E -->|Eligible| G["Dry run or authorized send"]
    G --> H["Record send result and message IDs"]
    H --> I["Verify visibility and complete album"]
    I -->|Missing or uncertain| F
    I -->|Confirmed| J["Update journal and next eligible time"]
    J --> D
```

- **Rules and inventory:** I reviewed and structured the rules for each community, separating chat-wide frequency from the cooldown for an individual listing. A catalog carries apartment text and photo albums. The original Excel source was imported into SQLite; the local web panel is used to control enabled chats, apartments and posting content.
- **Scheduling:** the background worker selects an eligible item; a chat-level time window, separate intervals, per-listing cooldowns, enabled status and retry state keep it from simply broadcasting everything at once. Dry-run mode lets an operator examine the workflow before using live publishing.
- **Operational safety:** the sender checks restrictions and recent duplicates. A successful API call alone is not treated as proof that the advertisement remains visible. The journal records publication attempts, message/album IDs, visibility checks and moderation signals. Uncertain results require review rather than repeated sends. The system does not bypass restrictions or paid-posting requirements.
- **Maintenance:** a SQLite queue and worker lease support state persistence and controlled recovery. A Windows background runner and local start/stop controls make the workflow practical to operate.

## Testing and iteration

I started with a small batch of communities, examined failures, and only then increased the configured scope. For example:

| Observed problem | What I changed or verified |
| --- | --- |
| Text-only posting fails where a photo is required | Distinguish media requirements and use eligible image-based listings. |
| A sent post is removed shortly after publishing | Track the actual message/album receipt and later visibility; keep a moderation event separate from a confirmed send. |
| Community permits frequent ads but not repeated listings | Keep two independent cooldowns: chat and listing. |
| Partial album delivery or unclear message identity | Verify returned IDs, topic and expected text; do not label an incomplete result as verified. |
| Temporary access/flood/retry issue | Retain state, defer where necessary, and review the journal without forcing a repeat. |

The production test suite includes cases for album receipts, duplicate or ambiguous mentions, partial/missing/unavailable messages and later recovery, cooldown rules, and restart/catch-up behavior. No claim is made that every delivery is guaranteed.

## Evidence of scale

A read-only aggregate check of the operational database on **25 December 2026** found **48 enabled community configurations, 23 enabled apartment records, and 1,056 enabled chat/listing queue combinations**. In the preceding seven days the posting history had 984 records marked sent and 147 error records. These are logged attempts/results, **not independently verified public impressions, unique prospects or bookings**.

The value is less repeated manual scheduling, better traceability of publication outcomes, and the ability to review failures instead of guessing. Booking conversion or time savings were not independently measured for this project.

## Small reproducible example

The table below uses fictional communities and listings to illustrate why a single fixed-frequency timer is insufficient.

| Synthetic example | Dry-run decision |
| --- | --- |
| Community A allows hourly ads, but the same listing was sent yesterday and has a seven-day limit | Wait: listing cooldown |
| Same community; a different listing, last chat post two hours ago | Ready: dry-run only |
| Community A, previous post 20 minutes ago | Wait: chat interval |
| Community B, daily limit, prior post 12 hours ago | Wait: chat interval |
| Community B, image required but no image | Skip: media required |
| Community C, rules not confirmed | Hold: rules unconfirmed |
| Community C, moderation signal to review | Hold: review moderation |

[Run the offline Python illustration](examples/telegram_scheduler_demo.py) with `python telegram_scheduler_demo.py`. All seven synthetic cases pass; it has no Telegram connection and sends nothing. This is a deliberately small portfolio reconstruction, not the proprietary production scheduler.

## What I learnt

The core of this project was not writing a bot for its own sake. It was translating messy operational requirements into a reliable, controllable process: define constraints, test against real failures, distinguish sent from verified, and make the state visible to an operator.

**Privacy boundary:** the production code, contact details, chat identities, account/session data, listing records and actual journals are not published. I built the operational workflow using AI-assisted coding and tested and maintained it; the published example uses invented data and illustrates the decision logic only.

[Back to portfolio](../README.md) · [Connected property operations](property-management-automation.md)
