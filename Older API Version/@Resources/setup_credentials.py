#!/usr/bin/env python3
"""
Spotify Lyrics Widget - Token Generator
Helper script to easily generate and update your Spotify credentials
"""

import os
import json
import requests
import base64
import webbrowser
from pathlib import Path

def get_spotify_token():
    """Get Spotify refresh token"""
    print("\n" + "="*60)
    print("SPOTIFY TOKEN GENERATOR")
    print("="*60)
    print("\nPlease enter your Spotify API credentials:")
    print("(Get these from: https://developer.spotify.com/dashboard)\n")
    
    client_id = input("Enter your Spotify Client ID: ").strip()
    client_secret = input("Enter your Spotify Client Secret: ").strip()
    redirect_uri = "http://localhost:8888/callback"
    
    if not client_id or not client_secret:
        print("❌ Error: Client ID and Secret are required")
        return None
    
    print("\n✓ Opening browser for authorization...")
    print("(If browser doesn't open, copy this URL and paste in your browser:)\n")
    
    auth_url = f"https://accounts.spotify.com/authorize?client_id={client_id}&response_type=code&redirect_uri={redirect_uri}&scope=user-read-currently-playing"
    print(auth_url + "\n")
    
    try:
        webbrowser.open(auth_url)
    except:
        print("Could not open browser automatically.")
    
    auth_code = input("Paste the full redirect URL you were sent to: ").strip()
    
    # Extract code from URL
    if "code=" in auth_code:
        auth_code = auth_code.split("code=")[1].split("&")[0]
    
    if not auth_code:
        print("❌ Error: No authorization code provided")
        return None
    
    print("\n⏳ Getting refresh token...")
    
    # Get access token
    auth_str = f"{client_id}:{client_secret}"
    auth_bytes = auth_str.encode("utf-8")
    auth_base64 = str(base64.b64encode(auth_bytes), "utf-8")
    
    headers = {
        "Authorization": f"Basic {auth_base64}",
        "Content-Type": "application/x-www-form-urlencoded"
    }
    
    data = {
        "grant_type": "authorization_code",
        "code": auth_code,
        "redirect_uri": redirect_uri
    }
    
    try:
        response = requests.post("https://accounts.spotify.com/api/token", 
                               headers=headers, data=data, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            refresh_token = result.get("refresh_token")
            
            if refresh_token:
                print(f"\n✓ Success! Your Refresh Token:")
                print(f"\n{refresh_token}\n")
                return {
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "refresh_token": refresh_token
                }
            else:
                print("❌ Error: No refresh token in response")
                print(response.text)
                return None
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.text)
            return None
    
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def get_genius_token():
    """Get Genius API token"""
    print("\n" + "="*60)
    print("GENIUS API TOKEN")
    print("="*60)
    print("\nTo get your Genius API Token:")
    print("1. Go to: https://genius.com/api-clients")
    print("2. Create a new API Client")
    print("3. Generate an Access Token")
    print("4. Copy the token below\n")
    
    genius_token = input("Enter your Genius API Token: ").strip()
    
    if not genius_token:
        print("⚠ Warning: No Genius token provided. Lyrics won't be available.")
        return None
    
    return genius_token

def save_config(spotify_creds, genius_token):
    """Save configuration to JSON file"""
    config = {
        "client_id": spotify_creds.get("client_id", ""),
        "client_secret": spotify_creds.get("client_secret", ""),
        "redirect_uri": "http://localhost:8888/callback",
        "refresh_token": spotify_creds.get("refresh_token", ""),
        "genius_token": genius_token or ""
    }
    
    # Find the config file in @Resources
    script_dir = Path(__file__).parent
    config_file = script_dir / "spotify_config.json"
    
    if not script_dir.exists():
        print(f"❌ Error: Cannot find {script_dir}")
        return False
    
    try:
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        
        print(f"\n✓ Configuration saved to: {config_file}")
        return True
    except Exception as e:
        print(f"❌ Error saving config: {e}")
        return False

def main():
    """Main function"""
    print("\n" + "="*60)
    print("SPOTIFY LYRICS WIDGET - SETUP")
    print("="*60)
    print("\nThis will help you set up your API credentials\n")
    
    # Get Spotify credentials
    spotify_creds = get_spotify_token()
    if not spotify_creds:
        print("\n❌ Setup failed. Please try again.")
        return False
    
    # Get Genius token
    genius_token = get_genius_token()
    
    # Save configuration
    if save_config(spotify_creds, genius_token):
        print("\n" + "="*60)
        print("✓ SETUP COMPLETE!")
        print("="*60)
        print("\nNext steps:")
        print("1. Open Rainmeter")
        print("2. Click 'Manage'")
        print("3. Find 'SpotifyLyrics' in the list")
        print("4. Click 'Load'")
        print("\n5. Start playing music on Spotify!")
        print("\nFor more help, see: README.md\n")
        return True
    else:
        print("\n❌ Failed to save configuration")
        return False

if __name__ == "__main__":
    success = main()
    input("Press Enter to exit...")
    exit(0 if success else 1)
