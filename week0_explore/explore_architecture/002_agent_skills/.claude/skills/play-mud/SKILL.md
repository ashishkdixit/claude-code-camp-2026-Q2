---
name: play-mud
description: Play or interact with tbaMUD running on localhost:4000. Use this skill whenever the user wants to run MUD commands, explore the game world, perform actions in the MUD, or check the game state — including longer-arc goals like "get to level 7" or "kill <monster>" that span multiple sessions. This skill handles login, connection management, command execution, and persists what's learned (character stats, map, monsters) to data/player.md and data/world.md so progress isn't lost between conversations. Useful for automated gameplay, game exploration, testing, grinding toward a level/kill goal, or interactive storytelling in a MUD environment.
compatibility: 
  - Python 3.6+
  - netcat (nc) or equivalent
  - localhost:4000 (tbaMUD server running)
---

# tbaMUD Player Skill

This skill provides a way for Claude to interact with tbaMUD, a CircleMUD variant running on localhost:4000. It handles connection management, login, command execution, and persistent memory across sessions.

## What this skill does

- **Connect to the MUD**: Establishes a TCP connection to localhost:4000
- **Authenticate**: Logs in with credentials (user: dummy, password: helloworld)
- **Run commands**: Sends MUD commands and receives cleaned output
- **Parse responses**: Removes ANSI color codes and formatting artifacts
- **Manage state**: Maintains connection state for multi-command sequences
- **Remember across sessions**: Reads/updates `data/player.md` (character state, goal, progress) and `data/world.md` (map, monsters, shops) so a long-running goal survives a fresh conversation

## When to use this skill

Use this skill when you need to:
- Execute MUD commands and see results
- Explore the game world (look, go, examine, etc.)
- Check inventory, status, or game state
- Perform actions (fight, cast spells, interact with NPCs)
- Automate multi-step sequences (quests, exploration, testing)
- Pursue a goal that will take more than one session (reach a target level, farm gear, hunt down a specific monster)

## How to use it

### Basic command execution

Provide a single MUD command or a list of commands to execute:

```python
from mud_client import MUDClient

client = MUDClient("localhost", 4000)
client.login("dummy", "helloworld")
response = client.command("look")
print(response)
client.close()
```

### Multi-step sequences

For complex interactions, send multiple commands in sequence:

```python
client = MUDClient("localhost", 4000)
client.login("dummy", "helloworld")

# Explore
print(client.command("look"))
print(client.command("inventory"))
print(client.command("north"))
print(client.command("look"))

client.close()
```

### Available MUD commands

Standard CircleMUD commands work here:
- **Movement**: north, south, east, west, up, down (or n, s, e, w, u, d)
- **Exploration**: look, examine [obj], search [area]
- **Inventory**: inventory (i), get [obj], drop [obj], wear [obj]
- **Communication**: say [text], tell [player] [text], emote [action]
- **Combat**: kill [mob], flee, cast [spell] [target]
- **Status**: score, status, who, time
- **Help**: help [topic], commands

For a full list, type `commands` in the MUD or consult the CircleMUD documentation.

## Memory: data/player.md and data/world.md

A MUD session is short-lived, but a goal like "reach level 7" or "kill the
bakery's rat king" isn't — it spans many logins, possibly many separate
conversations. Two files under `data/` carry that context forward so each
new session picks up where the last one left off instead of re-exploring
from scratch:

- **`data/player.md`** — character state: level, HP/mana/move, gold, gear,
  inventory, the active goal, and a short session log of progress toward
  it.
- **`data/world.md`** — a cache of what's been learned about the world:
  rooms and their exits, where monsters were seen and how tough they were,
  shop inventories. Treat it as a reference to refine, not an append-only
  log — update a room/monster's entry in place when you learn more about
  it rather than writing a new entry each visit.

**At the start of any session that involves a goal or repeated play:**
Read both files first. They tell you the current goal, what's already
known about the map, and what was planned as the next step — skip
re-deriving any of that from scratch.

**During play:** update `data/world.md` as soon as you learn something
worth keeping (a new room, a monster's location/difficulty, a shop's
stock) rather than saving it all up for the end — if the session cuts off
mid-fight, you still keep what you learned.

**At the end of a session (or after meaningful progress):** update
`data/player.md` — refresh the character stats (a `score`/`inventory`
after your last action is enough), append one short Session Log entry
describing what changed and what's next, and update the goal's `Status`/
`Next step` fields. This is the handoff to whichever session (or
conversation) resumes the goal next, so keep it factual and short rather
than a full transcript.

Use the Read/Edit tools directly on these markdown files — there's no
need for a separate script, they're just plain notes.

## Goal-driven play

When the user gives a longer-arc objective (e.g. "get to level 7 and kill
the swamp troll"), don't try to do it in one uninterrupted loop of MUD
commands — treat it as an iterative process with checkpoints:

1. Read `data/player.md` and `data/world.md` to see where things stand.
   If the goal in `player.md` doesn't match what the user just asked for,
   update it.
2. Decide the next concrete step given current level/gear and what's
   known about the world (e.g. "grind on rats in the sewer for XP before
   the troll is survivable" or "the troll's room is unmapped — scout it
   first"). If `world.md` doesn't yet have a route to the target monster,
   scouting is the next step, not the fight itself.
3. Act — run the MUD commands for that step, watching HP/mana so you can
   flee or retreat rather than dying needlessly.
4. Update both memory files with what happened and what's next, per the
   section above.
5. Repeat from step 2 until the goal's done. It's fine — expected, even —
   for this to span multiple separate conversations; that's exactly what
   the memory files are for.

## Implementation details

The skill uses a Python client that:
1. Opens a TCP socket to the MUD server
2. Handles the login sequence (username → password)
3. Cleans ANSI escape codes from responses
4. Maintains connection state
5. Handles timeouts and connection errors gracefully

See `scripts/mud_client.py` for the full implementation.

## Troubleshooting

- **Connection refused**: Ensure tbaMUD is running on localhost:4000
- **Login failed**: Check credentials (user: dummy, password: helloworld)
- **No response**: The MUD may be slow; add a small delay between commands
- **Garbled output**: ANSI codes should be stripped automatically; report if you see escape sequences
- **Memory files missing or empty**: `data/player.md` and `data/world.md` ship with empty templates — fill them in as you play rather than treating a blank template as an error
- **Goal in player.md looks stale/wrong**: the user's request always wins; update the `Current Goal` section to match rather than continuing an old goal
