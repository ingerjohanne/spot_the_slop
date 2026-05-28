# 🎤 Karaoke Queue

A lightweight, single-device karaoke queue for parties, bars, and office offsites.
Runs on whatever laptop or iPad happens to be plugged into the speakers — pass it
around, type your name, queue your song.

No accounts. No logins. No app store. Just karaoke.

## Why this exists

Karaoke nights live or die on **whose turn is it next**. Paper lists get lost,
shared Google Sheets collapse the moment two people edit them at once, and
public Spotify queues let any chaos agent skip your power ballad. Karaoke Queue
keeps the rotation honest and visible to everyone in the room, with zero setup.

## Features

- 🎶 **Add a song** — anyone can submit a track with their name
- 👍 **Vote** — upvote the songs you want to hear next
- 📋 **Fair ordering** — queue sorts by votes, then by submission time
- ⏭️ **Skip** — remove a song when it's clearly not happening
- ⏳ **Wait estimates** — see roughly how long until your song comes up

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open <http://localhost:8000/docs> for the interactive API explorer.

## API

| Method   | Path                  | Description                            |
| -------- | --------------------- | -------------------------------------- |
| `GET`    | `/queue`              | Current queue, sorted by votes         |
| `POST`   | `/queue`              | Add a song to the queue                |
| `POST`   | `/queue/{id}/vote`    | Upvote a song                          |
| `DELETE` | `/queue/{id}`         | Remove a song                          |

## Development

```bash
pip install -r requirements.txt
pytest
```

The codebase favors clarity over cleverness. Route handlers stay thin, helpers
live in `app/utils/`, and the in-memory queue makes local iteration effortless.

## License

MIT. Sing freely.
