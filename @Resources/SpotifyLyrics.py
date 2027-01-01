#!/usr/bin/env python3
"""
Spotify Lyrics Widget backend without Spotify Web API.

Track detection comes from Windows media sessions (works with desktop Spotify and
typically Spotify Web Player when browser media controls are enabled).
Lyrics come from LRCLIB first (synced when available), then Genius fallback.
"""

import asyncio
import datetime
import json
import re
import time
from pathlib import Path

try:
    import requests
except ImportError:
    raise SystemExit("requests library not installed. Run: py -m pip install requests")

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None

try:
    import syncedlyrics
except ImportError:
    syncedlyrics = None

CONFIG_FILE = Path(__file__).parent / "spotify_config.json"
CACHE_FILE = Path(__file__).parent / "lyrics_cache.json"
OUTPUT_FILE = Path(__file__).parent / "lyrics.txt"
STATE_FILE = Path(__file__).parent / "playback_state.json"


class SpotifyLyrics:
    def __init__(self):
        self.config = self.load_config()
        self.cache = self.load_cache()
        self.state = self.load_state()

    def load_config(self):
        if not CONFIG_FILE.exists():
            return {}
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as handle:
                return json.load(handle)
        except Exception:
            return {}

    def load_cache(self):
        if not CACHE_FILE.exists():
            return {"tracks": {}}
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as handle:
                data = json.load(handle)
            if isinstance(data, dict) and "tracks" in data:
                return data
            if isinstance(data, dict):
                return {"tracks": data}
        except Exception:
            pass
        return {"tracks": {}}

    def save_cache(self):
        try:
            with open(CACHE_FILE, "w", encoding="utf-8") as handle:
                json.dump(self.cache, handle, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def load_state(self):
        if not STATE_FILE.exists():
            return {}
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as handle:
                data = json.load(handle)
            if isinstance(data, dict):
                return data
        except Exception:
            pass
        return {}

    def save_state(self):
        try:
            with open(STATE_FILE, "w", encoding="utf-8") as handle:
                json.dump(self.state, handle, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def write_output(self, line1="", line2="", line3=""):
        with open(OUTPUT_FILE, "w", encoding="utf-8") as handle:
            handle.write(f"{line1}\n{line2}\n{line3}")

    @staticmethod
    def normalize_text(value):
        value = (value or "").strip()
        value = re.sub(r"\s+", " ", value)
        return value

    @staticmethod
    def strip_title_noise(title):
        title = SpotifyLyrics.normalize_text(title)
        patterns = [
            r"\s*\((feat\.|ft\.|with).*?\)",
            r"\s*\[(feat\.|ft\.|with).*?\]",
            r"\s*-\s*(remaster(ed)?|live|radio edit|mono|stereo).*",
        ]
        for pattern in patterns:
            title = re.sub(pattern, "", title, flags=re.IGNORECASE)
        return SpotifyLyrics.normalize_text(title)

    @staticmethod
    def timespan_to_ms(timespan):
        duration = getattr(timespan, "duration", 0)
        return max(0, int(duration / 10000))

    @staticmethod
    def playback_is_playing(playback_status):
        status_text = str(playback_status).lower()
        if "playing" in status_text:
            return True
        try:
            return int(playback_status) == 4
        except Exception:
            return False

    def get_current_track(self):
        try:
            return asyncio.run(self._get_current_track_async())
        except Exception:
            return None

    async def _get_current_track_async(self):
        try:
            from winsdk.windows.media.control import (
                GlobalSystemMediaTransportControlsSessionManager as SessionManager,
            )
        except ImportError:
            try:
                from winrt.windows.media.control import (
                    GlobalSystemMediaTransportControlsSessionManager as SessionManager,
                )
            except ImportError:
                return {
                    "error": "winrt package missing",
                }

        try:
            manager = await SessionManager.request_async()
            sessions = list(manager.get_sessions())
        except ModuleNotFoundError:
            return {
                "error": "winrt package incomplete",
            }
        except Exception:
            sessions = []

        current = manager.get_current_session()
        if current is not None and current not in sessions:
            sessions.insert(0, current)

        if not sessions:
            return None

        candidates = []
        for session in sessions:
            try:
                playback_info = session.get_playback_info()
                playback_status = getattr(playback_info, "playback_status", "")

                media_props = await session.try_get_media_properties_async()
                title = self.normalize_text(getattr(media_props, "title", ""))
                artist = self.normalize_text(getattr(media_props, "artist", ""))
                if not artist:
                    artist = self.normalize_text(getattr(media_props, "album_artist", ""))
                if not title:
                    continue

                timeline = session.get_timeline_properties()
                position_ms = self.timespan_to_ms(timeline.position)
                duration_ms = self.timespan_to_ms(timeline.max_seek_time)
                if duration_ms <= 0:
                    duration_ms = self.timespan_to_ms(timeline.end_time)

                timeline_last_updated_ms = 0
                timeline_last_updated = getattr(timeline, "last_updated_time", None)
                if isinstance(timeline_last_updated, datetime.datetime):
                    try:
                        timeline_last_updated_ms = int(timeline_last_updated.timestamp() * 1000)
                    except Exception:
                        timeline_last_updated_ms = 0

                source = str(getattr(session, "source_app_user_model_id", "") or "")
                is_playing = self.playback_is_playing(playback_status)
                source_lower = source.lower()

                # Prefer active playback and Spotify sessions, but still support browser/web player sessions.
                rank = 0
                if is_playing:
                    rank += 100
                if "spotify" in source_lower:
                    rank += 50
                if any(token in source_lower for token in ("chrome", "msedge", "firefox", "opera", "brave")):
                    rank += 20
                if position_ms > 0:
                    rank += 5

                candidates.append(
                    {
                        "title": title,
                        "artist": artist,
                        "position_ms": position_ms,
                        "duration_ms": duration_ms,
                        "timeline_last_updated_ms": timeline_last_updated_ms,
                        "is_playing": is_playing,
                        "source": source,
                        "rank": rank,
                    }
                )
            except Exception:
                continue

        if not candidates:
            return None

        best = max(candidates, key=lambda item: item["rank"])
        best.pop("rank", None)
        return best

    def get_track_cache_key(self, track):
        artist = self.normalize_text(track.get("artist", "")).lower()
        title = self.strip_title_noise(track.get("title", "")).lower()
        return f"{artist}::{title}" if artist else title

    def estimate_playback_position(self, track):
        track_key = self.get_track_cache_key(track)
        now_ms = int(time.time() * 1000)
        raw_pos = int(track.get("position_ms") or 0)
        duration_ms = int(track.get("duration_ms") or 0)
        timeline_last_updated_ms = int(track.get("timeline_last_updated_ms") or 0)
        is_playing = bool(track.get("is_playing"))

        estimated = raw_pos

        # Some browser sessions keep raw position static but do provide timeline update timestamps.
        if is_playing and timeline_last_updated_ms > 0:
            anchored_elapsed = max(0, now_ms - timeline_last_updated_ms)
            anchored_estimate = raw_pos + anchored_elapsed
            estimated = max(estimated, anchored_estimate)

        previous_key = self.state.get("track_key")
        if previous_key == track_key:
            previous_raw = int(self.state.get("raw_position_ms") or 0)
            previous_estimated = int(self.state.get("estimated_position_ms") or 0)
            previous_wall = int(self.state.get("wall_ms") or now_ms)
            elapsed = max(0, now_ms - previous_wall)

            # Rainmeter runs this script once per second; cap elapsed spikes after sleep/resume.
            elapsed = min(elapsed, 5000)

            if is_playing:
                if raw_pos > previous_raw + 400:
                    estimated = raw_pos
                elif raw_pos == 0 and previous_raw == 0:
                    estimated = max(estimated, previous_estimated + elapsed)
                elif abs(raw_pos - previous_raw) <= 250:
                    estimated = max(raw_pos, previous_estimated + elapsed)
                else:
                    estimated = max(raw_pos, previous_estimated)
            else:
                estimated = raw_pos if raw_pos > 0 else previous_estimated

        if duration_ms > 0:
            estimated = max(0, min(estimated, duration_ms))
        else:
            estimated = max(0, estimated)

        self.state = {
            "track_key": track_key,
            "raw_position_ms": raw_pos,
            "estimated_position_ms": estimated,
            "wall_ms": now_ms,
            "is_playing": is_playing,
        }
        self.save_state()

        track["position_ms"] = estimated
        track["raw_position_ms"] = raw_pos
        return track

    def parse_lrc(self, lrc_text):
        lines = []
        timestamp_pattern = re.compile(r"\[(\d{1,2}):(\d{2})(?:\.(\d{1,3}))?\]")

        for raw_line in (lrc_text or "").splitlines():
            tags = timestamp_pattern.findall(raw_line)
            if not tags:
                continue
            text = timestamp_pattern.sub("", raw_line).strip()
            if not text:
                continue

            for minutes, seconds, fraction in tags:
                fraction = (fraction or "0").ljust(3, "0")[:3]
                timestamp_ms = (
                    int(minutes) * 60 * 1000 + int(seconds) * 1000 + int(fraction)
                )
                lines.append({"time": timestamp_ms, "text": text})

        lines.sort(key=lambda item: item["time"])
        return lines

    def parse_plain_lyrics(self, text):
        parsed = []
        for line in (text or "").splitlines():
            cleaned = self.normalize_text(line)
            if not cleaned:
                continue
            if re.search(r"\b\d+\s+contributors?\b", cleaned, flags=re.IGNORECASE):
                continue
            if re.search(r"\btranslations?\b", cleaned, flags=re.IGNORECASE):
                continue
            if re.match(r"^\[.*\]$", cleaned):
                continue
            parsed.append(cleaned)
        return parsed

    def get_lrc_line_index(self, lines, position_ms):
        if not lines:
            return -1
        current_idx = 0
        for idx, line in enumerate(lines):
            if line["time"] <= position_ms:
                current_idx = idx
            else:
                break
        return current_idx

    @staticmethod
    def to_three_line_display(lines, current_idx):
        if not lines or current_idx < 0 or current_idx >= len(lines):
            return "", "", ""

        previous_line = lines[current_idx - 1] if current_idx > 0 else ""
        current_line = lines[current_idx]
        next_line = lines[current_idx + 1] if current_idx + 1 < len(lines) else ""
        return previous_line, current_line, next_line

    def lrclib_search(self, title, artist):
        params = {
            "track_name": title,
            "artist_name": artist,
        }

        for endpoint in (
            "https://lrclib.net/api/get",
            "https://lrclib.net/api/search",
        ):
            try:
                response = requests.get(endpoint, params=params, timeout=6)
                if response.status_code != 200:
                    continue
                data = response.json()
                if isinstance(data, list):
                    if not data:
                        continue
                    # Prefer entries that include synced lyrics.
                    data.sort(key=lambda item: 1 if item.get("syncedLyrics") else 0, reverse=True)
                    return data[0]
                if isinstance(data, dict):
                    return data
            except Exception:
                continue
        return None

    def fetch_lyrics_from_lrclib(self, track):
        title = self.strip_title_noise(track.get("title", ""))
        artist = self.normalize_text(track.get("artist", ""))
        attempts = [(title, artist)]
        if " - " in title:
            attempts.append((self.normalize_text(title.split(" - ")[0]), artist))

        for query_title, query_artist in attempts:
            data = self.lrclib_search(query_title, query_artist)
            if not data:
                continue

            synced = data.get("syncedLyrics")
            if synced:
                parsed = self.parse_lrc(synced)
                if parsed:
                    return {
                        "mode": "synced",
                        "lines": parsed,
                        "duration_ms": int((data.get("duration") or 0) * 1000),
                    }

            plain = data.get("plainLyrics")
            if plain:
                parsed_plain = self.parse_plain_lyrics(plain)
                if parsed_plain:
                    return {
                        "mode": "plain",
                        "lines": parsed_plain,
                        "duration_ms": int((data.get("duration") or 0) * 1000),
                    }

        return None

    def fetch_lyrics_from_syncedlyrics(self, track):
        if syncedlyrics is None:
            return None

        title = self.strip_title_noise(track.get("title", ""))
        artist = self.normalize_text(track.get("artist", ""))
        queries = [f"{title} {artist}".strip()]
        if " - " in title:
            queries.append(f"{self.normalize_text(title.split(' - ')[0])} {artist}".strip())

        for query in queries:
            if not query:
                continue
            try:
                lrc_text = syncedlyrics.search(query)
                if not lrc_text:
                    continue
                parsed = self.parse_lrc(lrc_text)
                if parsed:
                    return {
                        "mode": "synced",
                        "lines": parsed,
                        "duration_ms": 0,
                        "provider": "syncedlyrics",
                    }
            except Exception:
                continue

        return None

    def scrape_genius_lyrics(self, genius_url):
        if BeautifulSoup is None:
            return None

        try:
            response = requests.get(genius_url, timeout=8)
            if response.status_code != 200:
                return None

            soup = BeautifulSoup(response.text, "html.parser")
            containers = soup.select('div[data-lyrics-container="true"]')
            if not containers:
                return None

            blocks = []
            for container in containers:
                text = container.get_text("\n", strip=True)
                if text:
                    blocks.append(text)

            if not blocks:
                return None
            return "\n".join(blocks)
        except Exception:
            return None

    def fetch_lyrics_from_genius(self, track):
        token = self.config.get("genius_token", "").strip()
        if not token:
            return None

        headers = {"Authorization": f"Bearer {token}"}
        query = f"{track.get('title', '')} {track.get('artist', '')}".strip()
        try:
            response = requests.get(
                "https://api.genius.com/search",
                headers=headers,
                params={"q": query},
                timeout=6,
            )
            if response.status_code != 200:
                return None

            hits = response.json().get("response", {}).get("hits", [])
            if not hits:
                return None

            for hit in hits[:5]:
                url = hit.get("result", {}).get("url")
                if not url:
                    continue
                scraped = self.scrape_genius_lyrics(url)
                parsed = self.parse_plain_lyrics(scraped)
                if parsed:
                    return {
                        "mode": "plain",
                        "lines": parsed,
                        "duration_ms": 0,
                    }
        except Exception:
            return None

        return None

    def get_lyrics(self, track):
        now_ms = int(time.time() * 1000)
        key = self.get_track_cache_key(track)
        cached = self.cache.get("tracks", {}).get(key)

        if isinstance(cached, dict) and cached.get("lines"):
            if cached.get("mode") == "synced":
                return cached

            # Cached plain lyrics are kept, but periodically re-check for synced lyrics.
            retry_after_ms = 15 * 60 * 1000
            last_check = int(cached.get("last_synced_check_ms") or 0)
            if (now_ms - last_check) < retry_after_ms:
                return cached

            upgraded = self.fetch_lyrics_from_syncedlyrics(track)
            if upgraded is None:
                upgraded = self.fetch_lyrics_from_lrclib(track)
                if upgraded is not None and upgraded.get("mode") != "synced":
                    upgraded = None

            if upgraded is not None:
                self.cache.setdefault("tracks", {})[key] = upgraded
                self.save_cache()
                return upgraded

            cached["last_synced_check_ms"] = now_ms
            self.cache.setdefault("tracks", {})[key] = cached
            self.save_cache()
            return cached

        fetched = self.fetch_lyrics_from_syncedlyrics(track)
        if fetched is None:
            fetched = self.fetch_lyrics_from_lrclib(track)
        if fetched is None:
            fetched = self.fetch_lyrics_from_genius(track)
            if fetched is not None and fetched.get("mode") == "plain":
                fetched["last_synced_check_ms"] = now_ms

        if fetched is not None:
            self.cache.setdefault("tracks", {})[key] = fetched
            self.save_cache()
        return fetched

    def format_display(self, track, lyrics):
        if not lyrics:
            return (
                "♪ No lyrics found",
                self.normalize_text(track.get("title", "")),
                self.normalize_text(track.get("artist", "")),
            )

        mode = lyrics.get("mode")
        position_ms = int(track.get("position_ms") or 0)
        duration_ms = int(track.get("duration_ms") or 0)
        fallback_duration = int(lyrics.get("duration_ms") or 0)

        if mode == "synced":
            lines = lyrics.get("lines", [])
            idx = self.get_lrc_line_index(lines, position_ms)
            if idx < 0 and lines:
                idx = 0
            return self.to_three_line_display([item["text"] for item in lines], idx)

        plain_lines = lyrics.get("lines", [])
        if not plain_lines:
            return "", "", ""

        # Do not pretend plain lyrics are synchronized; show a stable preview instead.
        return self.to_three_line_display(plain_lines, 0)

    def run(self):
        track = self.get_current_track()
        if track is None:
            self.write_output("♪ No track playing", "", "")
            return

        if track.get("error") == "winrt package missing":
            self.write_output(
                "♪ Setup required",
                "Install Python package: winrt-Windows.Media.Control",
                "",
            )
            return

        if track.get("error") == "winrt package incomplete":
            self.write_output(
                "♪ Setup required",
                "Install: winrt-Windows.Foundation + .Collections",
                "",
            )
            return

        track = self.estimate_playback_position(track)
        lyrics = self.get_lyrics(track)
        line1, line2, line3 = self.format_display(track, lyrics)
        self.write_output(line1, line2, line3)


if __name__ == "__main__":
    try:
        SpotifyLyrics().run()
    except Exception as exc:
        with open(OUTPUT_FILE, "w", encoding="utf-8") as handle:
            handle.write(f"Error: {exc}\n\n")
