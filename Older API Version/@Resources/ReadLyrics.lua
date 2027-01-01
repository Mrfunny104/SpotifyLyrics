-- ReadLyrics.lua - Read lyrics with proper UTF-8 encoding
-- This script reads the lyrics.txt file and provides each line to Rainmeter

local lines = {}

function Initialize()
    ReadLyricsFile()
end

function Update()
    ReadLyricsFile()
end

function ReadLyricsFile()
    local filePath = SKIN:GetVariable('@') .. 'lyrics.txt'
    
    -- Clear existing lines
    lines = {}
    
    -- Open file with UTF-8 encoding
    local file = io.open(filePath, 'r')
    if file then
        -- Read all lines
        for line in file:lines() do
            table.insert(lines, line)
        end
        file:close()
    else
        -- If file doesn't exist, use defaults
        lines = {'', 'Connecting...', ''}
    end
    
    -- Ensure we have at least 3 lines
    while #lines < 3 do
        table.insert(lines, '')
    end
end

function GetLine(lineNumber)
    if lines[lineNumber] then
        return lines[lineNumber]
    else
        return ''
    end
end
