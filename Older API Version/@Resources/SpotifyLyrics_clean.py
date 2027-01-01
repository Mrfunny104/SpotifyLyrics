#!/usr/bin/env python3
"""
Spotify Lyrics Widget - Backend Script
Fetches time-synced LRC lyrics or plain text lyrics for currently playing Spotify track
"""

import os
import sys
import json
import time
import base64
import re
from pathlib import Path

try:
    import requests
except ImportError:
    print("requests library not installed. Run: pip install requests")
    sys.exit(1)

CONFIG_FILE = Path(__file__).parent / "spotify_config.json"
CACHE_FILE = Path(__file__).parent / "lyrics_cache.json"

class SpotifyLyrics:
    def __init__(self):
        self.config = self.load_config()
        self.cache = self.load_cache()
        self.current_track_id = None
        
    def load_config(self):
        """Load Spotify API credentials"""
        if not CONFIG_FILE.exists():
            return {}
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    
    def load_cache(self):
        """Load cached lyrics"""
        if CACHE_FILE.exists():
            try:
                with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def save_cache(self):
        """Save lyrics cache"""
        try:
            with open(CACHE_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.cache, f, indent=2, ensure_ascii=False)
        except:
            pass
    
    def get_access_token(self):
        """Get Spotify access token using refresh token"""
        try:
            client_id = self.config.get('client_id', '')
            client_secret = self.config.get('client_secret', '')
            refresh_token = self.config.get('refresh_token', '')
            
            if not all([client_id, client_secret, refresh_token]):
                return None
            
            auth_str = f"{client_id}:{client_secret}"
            auth_bytes = auth_str.encode("utf-8")
            auth_base64 = str(base64.b64encode(auth_bytes), "utf-8")
            
            headers = {
                "Authorization": f"Basic {auth_base64}",
                "Content-Type": "application/x-www-form-urlencoded"
            }
            
            data = {
                "grant_type": "refresh_token",
                "refresh_token": refresh_token
            }
            
            response = requests.post("https://accounts.spotify.com/api/token", 
                                   headers=headers, data=data, timeout=5)
            
            if response.status_code == 200:
                return response.json()["access_token"]
            return None
        except:
            return None
    
    def get_current_track(self):
        """Get currently playing track info from Spotify"""
        try:
            token = self.get_access_token()
            if not token:
                return None
            
            headers = {"Authorization": f"Bearer {token}"}
            response = requests.get("https://api.spotify.com/v1/me/player/currently-playing",
                                  headers=headers, timeout=5)
            
            if response.status_code == 200 and response.content:
                data = response.json()
                if data and data.get('item'):
                    item = data['item']
                    return {
                        'id': item['id'],
                        'name': item['name'],
                        'artist': item['artists'][0]['name'],
                        'progress_ms': data.get('progress_ms', 0),
                        'is_playing': data.get('is_playing', False)
                    }
            return None
        except:
            return None
    
    def fetch_lyrics_synced(self, track_name, artist_name, track_id):
        """Fetch time-synced LRC lyrics using syncedlyrics"""
        cache_key = f"lrc_{track_id}"
        
        # Check cache first
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        try:
            import syncedlyrics
            
            # Search for synced lyrics - simple usage as per documentation
            search_term = f"{track_name} {artist_name}"
            lrc_text = syncedlyrics.search(search_term)
            
            if lrc_text:
                # Cache the result
                self.cache[cache_key] = lrc_text
                self.save_cache()
                return lrc_text
            
            return None
        except Exception as e:
            return None
    
    def fetch_lyrics_genius(self, track_name, artist_name, track_id):
        """Fetch plain text lyrics from Genius as fallback"""
        cache_key = f"genius_{track_id}"
        
        # Check cache
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        try:
            genius_token = self.config.get('genius_token')
            if not genius_token:
                return None
            
            # Search for song on Genius
            headers = {"Authorization": f"Bearer {genius_token}"}
            search_url = "https://api.genius.com/search"
            params = {"q": f"{track_name} {artist_name}"}
            
            response = requests.get(search_url, headers=headers, params=params, timeout=5)
            if response.status_code != 200:
                return None
            
            hits = response.json().get('response', {}).get('hits', [])
            if not hits:
                return None
            
            # Get lyrics from the first result
            song_url = hits[0]['result']['url']
            
            # Scrape lyrics page
            from lyricsgenius import Genius
            genius = Genius(genius_token)
            genius.verbose = False
            genius.remove_section_headers = True
            
            song = genius.search_song(track_name, artist_name)
            if song and song.lyrics:
                lyrics = song.lyrics.strip()
                self.cache[cache_key] = lyrics
                self.save_cache()
                return lyrics
            
            return None
        except:
            return None
    
    def parse_lrc(self, lrc_text):
        """Parse LRC format text into timestamped lines"""
        lines = []
        pattern = r'\[(\d+):(\d+)\.(\d+)\](.*)'
        
        for line in lrc_text.split('\n'):
            match = re.match(pattern, line)
            if match:
                minutes = int(match.group(1))
                seconds = int(match.group(2))
                centiseconds = int(match.group(3))
                text = match.group(4).strip()
                
                # Convert to milliseconds
                timestamp_ms = (minutes * 60 * 1000) + (seconds * 1000) + (centiseconds * 10)
                
                if text:  # Only add non-empty lines
                    lines.append({'time': timestamp_ms, 'text': text})
        
        return sorted(lines, key=lambda x: x['time'])
    
    def get_current_line_index(self, lrc_lines, progress_ms):
        """Get the index of the current line based on playback position"""
        if not lrc_lines:
            return -1
        
        # Find the last line whose timestamp has passed
        current_idx = -1
        for i, line in enumerate(lrc_lines):
            if line['time'] <= progress_ms:
                current_idx = i
            else:
                break
        
        return current_idx
    
    def format_lyrics_display(self, lrc_lines, current_idx):
        """Format lyrics as 3-line carousel (previous, current, next)"""
        if not lrc_lines or current_idx < 0:
            return "♪ No lyrics available\n\n"
        
        lines = []
        
        # Previous line (or empty)
        if current_idx > 0:
            lines.append(lrc_lines[current_idx - 1]['text'])
        else:
            lines.append("")
        
        # Current line
        lines.append(lrc_lines[current_idx]['text'])
        
        # Next line (or empty)
        if current_idx < len(lrc_lines) - 1:
            lines.append(lrc_lines[current_idx + 1]['text'])
        else:
            lines.append("")
        
        return '\n'.join(lines)
    
    def run(self):
        """Main execution loop"""
        track = self.get_current_track()
        
        if not track:
            # No track playing
            with open(Path(__file__).parent / "lyrics.txt", 'w', encoding='utf-8-sig') as f:
                f.write("♪ No track playing\n\n")
            return
        
        track_id = track['id']
        track_name = track['name']
        artist_name = track['artist']
        progress_ms = track['progress_ms']
        
        # Try to get LRC lyrics first
        lrc_text = self.fetch_lyrics_synced(track_name, artist_name, track_id)
        
        if lrc_text:
            # Parse LRC and sync to current position
            lrc_lines = self.parse_lrc(lrc_text)
            
            if lrc_lines:
                current_idx = self.get_current_line_index(lrc_lines, progress_ms)
                display_text = self.format_lyrics_display(lrc_lines, current_idx)
                
                with open(Path(__file__).parent / "lyrics.txt", 'w', encoding='utf-8-sig') as f:
                    f.write(display_text)
                return
        
        # Fallback to plain Genius lyrics
        plain_lyrics = self.fetch_lyrics_genius(track_name, artist_name, track_id)
        
        if plain_lyrics:
            # Show first 3 lines of plain lyrics
            lines = plain_lyrics.split('\n')[:3]
            while len(lines) < 3:
                lines.append("")
            
            with open(Path(__file__).parent / "lyrics.txt", 'w', encoding='utf-8-sig') as f:
                f.write('\n'.join(lines))
        else:
            # No lyrics found
            with open(Path(__file__).parent / "lyrics.txt", 'w', encoding='utf-8-sig') as f:
                f.write(f"♪ No lyrics found\n{track_name}\n{artist_name}")

if __name__ == "__main__":
    try:
        lyrics = SpotifyLyrics()
        lyrics.run()
    except Exception as e:
        with open(Path(__file__).parent / "lyrics.txt", 'w', encoding='utf-8-sig') as f:
            f.write(f"Error: {str(e)}\n\n")
