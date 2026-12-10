#!/usr/bin/env python3
"""
translate_srt.py - Version 3
Fixed: Replace remaining Hebrew words in Arabic text after translation
"""

import sys
import os
import csv
import re
from pathlib import Path
from openai import OpenAI

# ─── API Key ─────────────────────────────────────────────────────
API_KEY = os.environ.get("OPENAI_API_KEY", "")
# ─────────────────────────────────────────────────────────────────

MODEL = "gpt-4o"

# ─── RTL/LTR Control Characters ───────────────────────────────
RLE = '\u202A'
LRE = '\u202B'
PDF = '\u202C'
RLM = '\u200F'
LRM = '\u200E'

RTL_LTR_CHARS = {RLE, LRE, PDF, RLM, LRM}

# ─── Common Hebrew words that might be missed ──────────────────
HEBREW_WORDS_TO_REPLACE = {
    'הקלט': 'المدخل',
    'קלט': 'مدخل',
    'של': 'من',
    'ה-': '',  # Remove "ה-" prefix
    'את': 'الـ',
    'את ': 'الـ ',
    'הפרויקט': 'المشروع',
    'פרויקט': 'مشروع',
    'הקובץ': 'الملف',
    'קובץ': 'ملف',
    'השיטה': 'الطريقة',
    'שיטה': 'طريقة',
    'התרגיל': 'التمرين',
    'תרגיל': 'تمرين',
    'בו': 'فيه',
    'בה': 'فيها',
    'בהם': 'فيهم',
    'בהן': 'فيهن',
}


def load_glossary_csv(csv_path: str) -> dict:
    """Load glossary from CSV file."""
    glossary = {}
    
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            if reader.fieldnames is None or 'hebrew' not in reader.fieldnames or 'arabic' not in reader.fieldnames:
                print(f"Error: CSV must have 'hebrew' and 'arabic' columns")
                return glossary
            
            for row in reader:
                hebrew = row.get('hebrew', '').strip()
                arabic = row.get('arabic', '').strip()
                
                if hebrew and arabic:
                    glossary[hebrew] = arabic
        
        print(f"✓ Loaded {len(glossary)} terms from glossary")
        return glossary
    
    except FileNotFoundError:
        print(f"Error: Glossary file not found: {csv_path}")
        sys.exit(1)
    except Exception as e:
        print(f"Error reading glossary: {e}")
        sys.exit(1)


def is_hebrew(char: str) -> bool:
    """Check if character is Hebrew."""
    return '\u0590' <= char <= '\u05FF'


def extract_hebrew_words(text: str) -> list:
    """Extract all Hebrew words from text."""
    hebrew_words = []
    current_word = ""
    
    for char in text:
        if is_hebrew(char):
            current_word += char
        else:
            if current_word:
                hebrew_words.append(current_word)
                current_word = ""
    
    if current_word:
        hebrew_words.append(current_word)
    
    return hebrew_words


def clean_text_for_translation(text: str) -> tuple:
    """Remove RTL/LTR marks before translation."""
    cleaned = ''.join(c for c in text if c not in RTL_LTR_CHARS)
    has_rtl = any(c in text for c in RTL_LTR_CHARS) or '<rtl>' in text or '<ltr>' in text
    
    return cleaned, has_rtl


def detect_language(text: str) -> str:
    """Detect if text contains Hebrew."""
    hebrew_chars = sum(1 for c in text if is_hebrew(c))
    
    if hebrew_chars > 0:
        return "hebrew"
    else:
        return "english"


def format_glossary_for_prompt(glossary: dict) -> str:
    """Format glossary for inclusion in the prompt."""
    if not glossary:
        return ""
    
    lines = ["Glossary (Hebrew → Arabic):"]
    for hebrew, arabic in list(glossary.items())[:20]:
        lines.append(f"  {hebrew} → {arabic}")
    
    if len(glossary) > 20:
        lines.append(f"  ... and {len(glossary) - 20} more terms")
    
    return "\n".join(lines)


def replace_remaining_hebrew(text: str, glossary: dict = None) -> str:
    """
    Replace any remaining Hebrew words in the translated text.
    This handles cases where API missed some Hebrew words.
    """
    result = text
    
    # First use glossary if provided
    if glossary:
        for hebrew, arabic in glossary.items():
            # Case-insensitive replacement for Hebrew words
            result = re.sub(r'\b' + re.escape(hebrew) + r'\b', arabic, result, flags=re.UNICODE)
    
    # Then use built-in replacements
    for hebrew, arabic in HEBREW_WORDS_TO_REPLACE.items():
        result = re.sub(r'\b' + re.escape(hebrew) + r'\b', arabic, result, flags=re.UNICODE)
    
    return result


def translate_subtitle_text(client, text: str, glossary: dict = None) -> str:
    """Translate a subtitle line."""
    
    # Clean RTL/LTR marks before translation
    cleaned_text, has_rtl = clean_text_for_translation(text)
    
    # Detect language on cleaned text
    lang = detect_language(cleaned_text)
    
    # If it's pure English, return original
    if lang == "english":
        return text
    
    # Build glossary section
    glossary_text = ""
    if glossary:
        glossary_text = f"\n\nUSE THIS GLOSSARY FOR CONSISTENT TRANSLATION:\n{format_glossary_for_prompt(glossary)}"
    
    # Build prompt
    prompt = f"""You are a professional translator from Hebrew to Arabic,
specializing in educational content about programming.

CRITICAL RULES:
1. Translate ALL Hebrew text to Arabic
2. Keep English words and numbers EXACTLY as they are
3. Return ONLY the translated text{glossary_text}

TEXT TO TRANSLATE:
{cleaned_text}

IMPORTANT:
- Translate EVERY Hebrew word to Arabic
- Do NOT leave any Hebrew untranslated
- Keep ALL English technical terms unchanged
- Make sure the Arabic text is natural and correct"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
    )

    translated = response.choices[0].message.content.strip()
    
    # IMPORTANT: Replace any remaining Hebrew words
    translated = replace_remaining_hebrew(translated, glossary)
    
    # Add RTL mark at the beginning if original had RTL
    if has_rtl and translated and not translated.startswith(RLM):
        translated = RLM + translated
    
    return translated


def parse_srt_file(file_path: str) -> list:
    """Parse SRT file."""
    with open(file_path, 'r', encoding='utf-8-sig', newline='') as f:
        content = f.read()
    
    content = content.replace('\r\n', '\n').replace('\r', '\n')
    blocks = content.split('\n\n')
    
    subtitles = []
    for block in blocks:
        if not block.strip():
            continue
        
        lines = block.strip().split('\n')
        if len(lines) < 3:
            continue
        
        try:
            index = int(lines[0])
            timecode = lines[1]
            text_lines = lines[2:]
            
            subtitles.append({
                'index': index,
                'timecode': timecode,
                'text': '\n'.join(text_lines)
            })
        except (ValueError, IndexError):
            continue
    
    return subtitles


def save_srt_file(file_path: str, subtitles: list):
    """Save SRT file."""
    output_lines = []
    
    for sub in subtitles:
        output_lines.append(str(sub['index']))
        output_lines.append(sub['timecode'])
        output_lines.append(sub['text'])
        output_lines.append('')
    
    content = '\n'.join(output_lines)
    
    with open(file_path, 'w', encoding='utf-8-sig', newline='') as f:
        content = content.replace('\n', '\r\n')
        f.write(content)


def translate_srt(input_path: str, glossary_path: str = None, client: OpenAI = None) -> str:
    """Main translation function."""
    
    input_file = Path(input_path)
    if not input_file.exists():
        print(f"Error: file '{input_path}' not found.")
        sys.exit(1)
    
    glossary = {}
    if glossary_path:
        glossary = load_glossary_csv(glossary_path)
    
    print(f"Loading SRT file: {input_file.name}")
    subtitles = parse_srt_file(input_path)
    
    if not subtitles:
        print("Error: no subtitles found in file.")
        sys.exit(1)
    
    print(f"Found {len(subtitles)} subtitles")
    
    translated_subtitles = []
    
    for i, sub in enumerate(subtitles, 1):
        print(f"Translating subtitle {i}/{len(subtitles)}...", end=" ", flush=True)
        try:
            translated_text = translate_subtitle_text(client, sub['text'], glossary)
            
            translated_subtitles.append({
                'index': sub['index'],
                'timecode': sub['timecode'],
                'text': translated_text
            })
            print("✓")
        except Exception as e:
            print(f"✗ Error: {e}")
            sys.exit(1)
    
    output_path = input_file.parent / f"{input_file.stem}_ar.srt"
    
    print(f"\nSaving Arabic subtitles...")
    save_srt_file(str(output_path), translated_subtitles)
    
    print(f"✓ Done!")
    print(f"  Input:  {input_file}")
    if glossary_path:
        print(f"  Glossary: {glossary_path}")
    print(f"  Output: {output_path}")
    
    return str(output_path)


def print_help():
    print("""
translate_srt.py — Hebrew to Arabic SRT Translator (v3)
========================================================

USAGE:
    python3 translate_srt.py <srt_file> [--glossary <glossary.csv>]

FEATURES (v3):
    ✓ Removes RTL/LTR marks before translation
    ✓ Replaces remaining Hebrew words after translation
    ✓ Uses glossary for consistent terminology
    ✓ Handles mixed Hebrew-Arabic text
    ✓ UTF-8 with BOM + CRLF

OPTIONS:
    -h, --help, -?      Show this help message
""")


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "-?"):
        print_help()
        sys.exit(0)
    
    if not API_KEY:
        print("Error: OPENAI_API_KEY is not set.")
        print("Run: export OPENAI_API_KEY='sk-...'")
        sys.exit(1)
    
    input_file = sys.argv[1]
    glossary_file = None
    
    if len(sys.argv) >= 4 and sys.argv[2] in ("--glossary", "-g"):
        glossary_file = sys.argv[3]
    
    client = OpenAI(api_key=API_KEY)
    translate_srt(input_file, glossary_file, client)


if __name__ == "__main__":
    main()
