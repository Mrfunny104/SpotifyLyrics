"""
Simple manual method to get Spotify refresh token
No local server needed - uses Spotify's recommended approach
"""

client_id = "73015e3fdd5e4160bcf32bf4333500a2"
client_secret = "e47dad97a7fc4c8493b37a6179392913"

print("="*60)
print("SPOTIFY REFRESH TOKEN GENERATOR")
print("="*60)
print()
print("Step 1: Add this redirect URI to your Spotify app:")
print("https://example.com/callback")
print()
print("Go to: https://developer.spotify.com/dashboard")
print("Click your app → Settings → Redirect URIs")
print("Add: https://example.com/callback")
print("Click Save")
print()
input("Press Enter when you've added the redirect URI...")
print()

# Generate authorization URL
redirect_uri = "https://example.com/callback"
auth_url = f"https://accounts.spotify.com/authorize?client_id={client_id}&response_type=code&redirect_uri={redirect_uri}&scope=user-read-currently-playing"

print("Step 2: Click this link or copy it to your browser:")
print()
print(auth_url)
print()

import webbrowser
try:
    webbrowser.open(auth_url)
    print("(Browser opened automatically)")
except:
    pass

print()
print("Step 3: After authorizing, you'll be redirected to example.com")
print("The page will show an error, but look at the URL in your browser.")
print("It will look like: https://example.com/callback?code=XXXXXX")
print()
print("Copy JUST the code part (after 'code=' and before any '&')")
print()

code = input("Paste the authorization code here: ").strip()

if not code:
    print("No code provided. Exiting.")
    input("Press Enter to exit...")
    exit()

# Exchange code for tokens
print()
print("Exchanging code for refresh token...")

import requests
import base64
import json
from pathlib import Path

auth_str = f"{client_id}:{client_secret}"
auth_bytes = auth_str.encode("utf-8")
auth_base64 = str(base64.b64encode(auth_bytes), "utf-8")

headers = {
    "Authorization": f"Basic {auth_base64}",
    "Content-Type": "application/x-www-form-urlencoded"
}

data = {
    "grant_type": "authorization_code",
    "code": code,
    "redirect_uri": redirect_uri
}

try:
    response = requests.post("https://accounts.spotify.com/api/token", headers=headers, data=data)
    
    if response.status_code == 200:
        result = response.json()
        refresh_token = result.get("refresh_token")
        
        print()
        print("="*60)
        print("✓ SUCCESS!")
        print("="*60)
        print()
        print("Your refresh token:")
        print(refresh_token)
        print()
        
        # Update config file
        config_file = Path(__file__).parent / "spotify_config.json"
        with open(config_file, 'r') as f:
            config = json.load(f)
        
        config['refresh_token'] = refresh_token
        config['redirect_uri'] = redirect_uri
        
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        
        print("✓ Config file updated automatically!")
        print()
    else:
        print(f"✗ Error: {response.status_code}")
        print(response.text)
        
except Exception as e:
    print(f"✗ Error: {e}")

print()
input("Press Enter to exit...")
