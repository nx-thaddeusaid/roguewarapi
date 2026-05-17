# roguewarapi

Python client library for the [roguewar.org](http://roguewar.org) REST API. Provides programmatic access to the RogueTech persistent war map — star system ownership, faction standings, activity data, and more.

**Upstream repo:** [wmtorode/roguewarapi](https://github.com/wmtorode/roguewarapi)

---

## Installation

```bash
pip install -e .
```

Or to install from the repo directly:

```bash
git clone https://github.com/wmtorode/roguewarapi.git
cd roguewarapi
pip install -e .
```

**Requires:** Python 3.6+, `requests`

---

## Quick start

API access requires an app name and secret issued by the RogueTech team. Request credentials through the [RogueTech Discord](https://discord.gg/roguetech).

```python
from roguewarapi import RogueWarApi

api = RogueWarApi(appName="your-app-name", appSecret="your-secret")
api.authenticate()

star_map = api.getStarMap()
for system in star_map.systems:
    print(system.name, system.owner)
```

---

## Key classes

| Class | Description |
|---|---|
| `RogueWarApi` | Main entry point. Handles auth, caching, and all API calls. |
| `StarMap` | Snapshot of the full war map. |
| `StarSystem` | A single star system: name, owner, coordinates, tags. |
| `CacheManager` | In-process TTL cache to avoid hammering the API. |
| `StarSystemConst` | Constants for system tags and faction IDs. |

---

## Authentication

The API uses bearer token auth. Call `authenticate()` before making other requests — the library stores the token and re-authenticates automatically when it expires.

```python
api = RogueWarApi(appName="my-bot", appSecret="secret", url="http://roguewar.org")
api.authenticate()
```

Pass a custom `url` to target a local or staging instance.

---

## Logging

Pass any standard `logging.Handler` to get request-level logs:

```python
import logging
handler = logging.StreamHandler()
api = RogueWarApi("name", "secret", loggerhandler=handler)
```
