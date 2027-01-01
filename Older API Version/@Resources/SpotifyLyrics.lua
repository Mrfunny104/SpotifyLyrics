-- Spotify Lyrics Widget - Lua Script for Rainmeter
-- This script handles real-time lyric display with smooth animations

local lyrics = {}
local currentTrack = {}
local lyricsLines = {}
local currentLineIndex = 0
local lastUpdateTime = 0

function Initialize()
    lyrics.config = LoadConfig()
    lyrics.cache = LoadCache()
    lyrics.previousLine = ""
    lyrics.currentLine = "Connecting to Spotify..."
    lyrics.nextLine = ""
    lyrics.songInfo = "Not Connected"
end

function LoadConfig()
    -- Load configuration from JSON file
    local configPath = SKIN:GetVariable("@") .. "spotify_config.json"
    local configFile = io.open(configPath, "r")
    
    if configFile then
        local content = configFile:read("*a")
        configFile:close()
        
        -- Simple JSON parsing (in production, use a proper JSON library)
        return {
            clientId = GetJsonValue(content, "client_id"),
            clientSecret = GetJsonValue(content, "client_secret"),
            refreshToken = GetJsonValue(content, "refresh_token"),
            geniusToken = GetJsonValue(content, "genius_token")
        }
    end
    
    return {
        clientId = "",
        clientSecret = "",
        refreshToken = "",
        geniusToken = ""
    }
end

function LoadCache()
    local cachePath = SKIN:GetVariable("@") .. "lyrics_cache.json"
    local cacheFile = io.open(cachePath, "r")
    
    if cacheFile then
        local content = cacheFile:read("*a")
        cacheFile:close()
        return content
    end
    
    return "{}"
end

function GetJsonValue(json, key)
    -- Simple JSON value extraction
    local pattern = '"' .. key .. '"%s*:%s*"([^"]*)"'
    local match = string.match(json, pattern)
    return match or ""
end

function Update()
    -- Update is called frequently by Rainmeter
    -- Fetch current track and update lyrics display
    
    local currentTime = os.time()
    
    -- Update every 500ms to smooth animation
    if (currentTime - lastUpdateTime) >= 0.5 then
        UpdateLyrics()
        lastUpdateTime = currentTime
    end
end

function UpdateLyrics()
    -- This function updates the current lyrics being displayed
    -- In a real implementation, this would:
    -- 1. Connect to Spotify API
    -- 2. Get current playing track
    -- 3. Fetch lyrics from Genius API
    -- 4. Calculate which line to show based on playback progress
    -- 5. Smoothly animate the carousel
    
    -- For now, this is a placeholder that will be filled with actual API calls
    SKIN:Bang('!SetOption', 'MeterPreviousLine', 'Text', lyrics.previousLine)
    SKIN:Bang('!SetOption', 'MeterCurrentLine', 'Text', lyrics.currentLine)
    SKIN:Bang('!SetOption', 'MeterNextLine', 'Text', lyrics.nextLine)
    SKIN:Bang('!SetOption', 'MeterSongInfo', 'Text', lyrics.songInfo)
    SKIN:Bang('!Redraw')
end

function AnimateCarousel()
    -- Smooth carousel animation for line transitions
    -- This creates the scrolling effect as lines progress
end

return lyrics
