#!/usr/bin/env python3
"""Quick test script for LRC Spotify Lyrics widget"""

import sys
import json
from pathlib import Path

# Test 1: Check if syncedlyrics is available
print("=" * 50)
print("LRC SPOTIFY LYRICS WIDGET - SYSTEM TEST")
print("=" * 50)

try:
    import syncedlyrics
    print("✓ syncedlyrics library loaded")
except Exception as e:
    print(f"✗ syncedlyrics not available: {e}")
    sys.exit(1)

# Test 2: Check config file
config_file = Path('spotify_config.json')
if config_file.exists():
    try:
        with open(config_file) as f:
            config = json.load(f)
            required = ['client_id', 'refresh_token', 'genius_token']
            if all(k in config for k in required):
                print("✓ Config file valid with all credentials")
                print(f"  - Client ID: {config['client_id'][:10]}...")
                print(f"  - Refresh Token: {config['refresh_token'][:10]}...")
            else:
                missing = [k for k in required if k not in config]
                print(f"⚠ Config file missing: {', '.join(missing)}")
    except json.JSONDecodeError:
        print("⚠ Config file exists but invalid JSON")
else:
    print("⚠ Config file not found at spotify_config.json")

# Test 3: Run the main script
try:
    print("\n" + "=" * 50)
    print("RUNNING LYRICS FETCHER...")
    print("=" * 50)
    
    from SpotifyLyrics import SpotifyLyrics
    lyrics_fetcher = SpotifyLyrics()
    result = lyrics_fetcher.run()
    
    print("✓ Script executed successfully")
    print(f"  Previous:  {result.get('previous', 'N/A')[:40]}...")
    print(f"  Current:   {result.get('current', 'N/A')[:40]}...")
    print(f"  Next:      {result.get('next', 'N/A')[:40]}...")
    print(f"  Duration:  {result.get('song_duration', 'N/A')}")
    
    # Check if LRC was used
    if lyrics_fetcher.is_synced:
        print("\n✓ LRC TIME-SYNCED MODE ACTIVE")
    else:
        print("\n⊘ Fallback mode active (no LRC found - using Genius)")
        
    print("\n" + "=" * 50)
    print("ALL SYSTEMS OPERATIONAL!")
    print("=" * 50)
    
except Exception as e:
    print(f"✗ Error running script: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
