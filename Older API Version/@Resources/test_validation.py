#!/usr/bin/env python3
"""Test text validation for gibberish detection"""

from pathlib import Path
import sys

# Add resources path
sys.path.insert(0, str(Path(__file__).parent))

from SpotifyLyrics import SpotifyLyrics

sp = SpotifyLyrics()

# Test cases
test_cases = [
    ("Valid English", "The quick brown fox", True),
    ("Valid Japanese", "不器用な君にも期待しちゃうよ", True),
    ("Valid Mixed", "Flap up, フラップアップ", True),
    ("Gibberish mojibake", "â€œQuoteâ€ï¿½", False),
    ("Unicode replacement chars", "Test\ufffdText", False),
    ("HTML entities", "Song &lt;title&gt;", False),
    ("Excessive control chars", "Test\x00\x01\x02\x03Text", False),
    ("Empty string", "", False),
    ("Spaces only", "   ", False),
]

print("=" * 60)
print("TEXT VALIDATION TESTS")
print("=" * 60)

all_pass = True
for name, text, expected in test_cases:
    result = sp.is_valid_text(text)
    status = "✓ PASS" if result == expected else "✗ FAIL"
    if result != expected:
        all_pass = False
    print(f"{status} | {name:30} | Got: {result}, Expected: {expected}")

print("=" * 60)
if all_pass:
    print("✅ ALL VALIDATION TESTS PASSED")
else:
    print("⚠️  SOME TESTS FAILED - CHECK VALIDATION LOGIC")
print("=" * 60)
