# Spotify Lyrics for Rainmeter

Floating, line-by-line lyrics for the current Spotify track, with smooth vertical animation and UTF-8 support (including CJK). Three lines are always in view: previous, current, next.

**The current version is Broke Boi.** It does not need Spotify Premium or Spotify Developer credentials. It reads the playing track from Windows media sessions and fetches lyrics from LRCLIB, with an optional Genius fallback.

The older API version is kept in [`Older API Version`](Older%20API%20Version/). That edition uses the Spotify Web API and needs Premium plus API credentials.

The image below is a layout preview of the three-line display.

![Layout preview of the three-line lyric widget](images/lyrics-preview.png)

## Versions

| Version | Location | Track detection | Lyrics | Needs Spotify Premium or API keys |
| --- | --- | --- | --- | --- |
| Broke Boi (current) | Repository root | Windows media sessions | LRCLIB, then optional Genius | No |
| Older API version | [`Older API Version`](Older%20API%20Version/) | Spotify Web API | Spotify timing plus Genius | Yes |

Load the current skin from `SpotifyLyrics.ini` at the repository root. Load the older skin from `Older API Version\SpotifyLyrics.ini` if you still want the API edition.

## Current version: Broke Boi

This version does not use Spotify Web API credentials.

- Track detection uses Windows media sessions (GlobalSystemMediaTransportControls)
- Lyrics source priority:
  1. LRCLIB (free, synced lyrics when available)
  2. Genius (optional fallback token for plain lyrics)
- The Rainmeter display stays a 3-line carousel driven by `lyrics.txt`

### Features

- No Spotify Premium or API app required
- Works with Spotify desktop and usually Spotify Web Player (via the browser media session)
- Synced lyric scrolling when LRCLIB provides timestamps
- Genius fallback for songs with no synced source
- UTF-8 rendering with MS Gothic fallback for CJK

### Requirements

- Rainmeter 4.3 or later: [rainmeter.net](https://www.rainmeter.net/)
- Python 3.8+ with the `py` launcher: [python.org](https://www.python.org/)
- Python packages: `requests`, `beautifulsoup4`, `syncedlyrics`, `winrt-runtime`, `winrt-Windows.Foundation`, `winrt-Windows.Foundation.Collections`, `winrt-Windows.Media.Control`
- Optional: Genius token (`genius_token`) for fallback lyrics

### Setup

1. Copy this repository into your Rainmeter Skins folder as `SpotifyLyrics`.

2. Install Python dependencies:

```powershell
py -m pip install --upgrade requests beautifulsoup4 syncedlyrics winrt-runtime winrt-Windows.Foundation winrt-Windows.Foundation.Collections winrt-Windows.Media.Control
```

You can also run `setup.bat`.

3. Optional Genius token:
- Create a token at [genius.com/api-clients](https://genius.com/api-clients)
- Copy `@Resources\spotify_config.example.json` to `@Resources\spotify_config.json`
- Set `genius_token`

```json
{
  "genius_token": "YOUR_GENIUS_TOKEN"
}
```

4. Load the skin in Rainmeter:
- Manage, then Refresh all
- Load `SpotifyLyrics\SpotifyLyrics.ini`

### Notes

- If the WinRT packages are missing, the widget shows a setup message in the lyric area.
- If no synced lyrics exist, plain lyrics are still shown and advanced across the track duration.

### Troubleshooting

- No track detected:
  - Make sure media controls are enabled in Spotify or the browser.
  - Play audio first, then refresh the skin.
- Lyrics not updating:
  - Confirm `py` works in a normal terminal.
  - Check the Rainmeter log for RunCommand errors.
- Garbled text:
  - Keep `CodePage=65001` in the skin and view `@Resources\lyrics.txt` as UTF-8.

## Older API version

The original skin lives in [`Older API Version`](Older%20API%20Version/). Use that folder only if you specifically want the Spotify Web API edition.

That version needs:

- A Spotify Web API app (Client ID, Client Secret, and refresh token)
- A Genius API access token
- Spotify Premium, because the Web API playback endpoint requires it

Setup notes for that edition are in [`Older API Version/README.md`](Older%20API%20Version/README.md). Keep `spotify_config.json` private.

## File layout

```
SpotifyLyrics/
├─ SpotifyLyrics.ini               # Current Broke Boi skin
├─ setup.bat                       # Installs current Python dependencies
├─ README.md
├─ images/
│  └─ lyrics-preview.png           # Layout preview
├─ @Resources/
│  ├─ SpotifyLyrics.py             # Media session + LRCLIB backend
│  └─ spotify_config.example.json  # Optional Genius token template
└─ Older API Version/
   ├─ SpotifyLyrics.ini            # Older API skin
   ├─ setup.bat
   ├─ README.md
   └─ @Resources/
      ├─ SpotifyLyrics.py          # Spotify Web API backend
      └─ spotify_config.example.json
```

## Privacy

Do not publish or commit `spotify_config.json`, lyric caches, or other runtime files. Credentials stay on your machine.

## Licence

Personal use. Credentials remain yours. Do not distribute them.
