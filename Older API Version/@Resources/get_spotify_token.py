import webbrowser
import base64

client_id = "73015e3fdd5e4160bcf32bf4333500a2"
client_secret = "e47dad97a7fc4c8493b37a6179392913"
redirect_uri = "http://127.0.0.1:8888/callback"

# Step 1: Open authorization URL
auth_url = f"https://accounts.spotify.com/authorize?client_id={client_id}&response_type=code&redirect_uri={redirect_uri}&scope=user-read-currently-playing"

print("Opening browser for Spotify authorization...")
print("\nIf it doesn't open automatically, copy this URL:")
print(auth_url)
print()

webbrowser.open(auth_url)

print("After you authorize, Spotify will redirect you to a URL that looks like:")
print("http://localhost:8888/callback?code=XXXXXXXX")
print()
full_url = input("Paste the FULL redirect URL here: ")

# Extract code
if "code=" in full_url:
    code = full_url.split("code=")[1].split("&")[0]
    print(f"\nExtracted code: {code[:20]}...")
    
    # Step 2: Exchange for refresh token
    import requests
    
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
    
    response = requests.post("https://accounts.spotify.com/api/token", headers=headers, data=data)
    
    if response.status_code == 200:
        result = response.json()
        refresh_token = result.get("refresh_token")
        print(f"\n✓ SUCCESS! Your refresh token is:")
        print(f"\n{refresh_token}\n")
        
        # Update config file
        import json
        from pathlib import Path
        
        config_file = Path(__file__).parent / "spotify_config.json"
        with open(config_file, 'r') as f:
            config = json.load(f)
        
        config['refresh_token'] = refresh_token
        
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        
        print("✓ Config file updated automatically!")
    else:
        print(f"\n✗ Error: {response.status_code}")
        print(response.text)
else:
    print("Could not find 'code=' in the URL. Please try again.")

input("\nPress Enter to exit...")
