# Older API Version

This folder holds the original SpotifyLyrics skin. It is the older version. It uses the Spotify Web API and Genius, and it needs Spotify Premium plus developer credentials.

The current version of this project is Broke Boi, at the repository root. Broke Boi does not need Spotify Premium or API credentials.

# Spotify Lyrics for Rainmeter

Floating, line-by-line lyrics for the current Spotify track, with smooth vertical animation and UTF-8 support (including CJK). Three lines are always in view: previous, current, next.

## Features

- Real-time Spotify track detection and Genius lyric fetch
- Smooth scrolling between previous/current/next lines
- UTF-8 rendering with MS Gothic fallback for CJK
- Compact floating layout with subtle blur/shadow for readability
- Manual refresh hotspot (click-to-refresh)

## Requirements

- **Rainmeter** 4.3 or later: [Download](https://www.rainmeter.net/)
- **Python** 3.7+ (system `py` launcher available on Windows): [Download](https://www.python.org/)
- **Python packages**: `requests`, `beautifulsoup4`
- **Spotify Web API** app (Client ID/Secret + Refresh Token)
- **Genius API access token**

## Setup

1) Install Python deps (PowerShell):

```powershell
py -m pip install --upgrade requests beautifulsoup4
```

2) Create Spotify app and refresh token:
- Create an app at <https://developer.spotify.com/dashboard>
- Add redirect URI: `https://example.com/callback` (or `http://127.0.0.1:8888/callback` if using local server method)
- Run `@Resources\get_token_simple.py` to generate refresh token (uses `https://example.com/callback`)
- Alternatively, use `@Resources\get_spotify_token.py` if you prefer the `127.0.0.1:8888` method

3) Create Genius token:
- <https://genius.com/api-clients>, create a client, then copy the access token

4) Configure credentials:
Copy `@Resources\spotify_config.example.json` to `@Resources\spotify_config.json` and edit it:

```json
{
  "client_id": "YOUR_SPOTIFY_CLIENT_ID",
  "client_secret": "YOUR_SPOTIFY_CLIENT_SECRET",
  "refresh_token": "YOUR_SPOTIFY_REFRESH_TOKEN",
  "genius_token": "YOUR_GENIUS_TOKEN"
}
```

## Load the skin

1) Copy this `Older API Version` folder into Rainmeter Skins, or load it from the cloned repository.
2) In Rainmeter: `Manage`, then `Refresh all`.
3) Select the older skin folder, then `Load`.
4) On load, the backend runs via `py` each second to update `lyrics.txt`; meters animate between lines.
5) You can manually refresh via the invisible hotspot at the bottom (`MeterRefreshButton`).

## Customization (key variables in `SpotifyLyrics.ini`)

- `WidgetWidth`, `WidgetHeight`: overall canvas size (default width 783)
- `LyricFontSize`, `FontFace` (MS Gothic for CJK-friendly text)
- Colors: `LyricFontColor`, `ShadowColor`
- Animation: `AnimationFrames`, `AnimationWait`, target Y positions

## File layout

```
Older API Version/
├─ SpotifyLyrics.ini               # Rainmeter skin
└─ @Resources/
   ├─ SpotifyLyrics.py             # Python backend (uses py launcher)
   ├─ spotify_config.json          # Credentials (keep private)
   └─ lyrics.txt                   # Current 3-line window (UTF-8)
```

## Troubleshooting

- Lyrics not updating: ensure `py` works in PowerShell and Rainmeter log shows no RunCommand errors.
- Question marks/garbled text: view `lyrics.txt` with UTF-8 (`Get-Content -Encoding utf8 lyrics.txt`); keep `CodePage=65001` in the skin and use a CJK-capable font.
- No lyrics for a track: some songs are missing on Genius; try another track.
- API auth issues: re-check Spotify Client Secret/Refresh Token and Genius token values.

## Privacy

Keep `spotify_config.json` private. Do not publish or commit your Client Secret or tokens.

## Licence

Personal use. Credentials remain yours. Do not distribute them.
