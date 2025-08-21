#!/usr/bin/env python3
"""
HTML to Hindi Translation Script

This script extracts all text content from HTML files, translates it from
English to Hindi, and replaces the original text with the translated version.

Requirements:
- Python 3.6+
- googletrans library
- BeautifulSoup4 library

Install dependencies:
pip install googletrans==4.0.0rc1 beautifulsoup4 lxml

Usage:
python translate_html_to_hindi.py [directory_path]

Features:
- Recursively finds all HTML files in the specified directory
- Extracts text content while preserving HTML structure
- Translates English text to Hindi
- Handles various HTML elements (p, div, span, h1-h6, title, meta, etc.)
- Preserves HTML attributes and structure
- Creates backup of original files
- Progress tracking and error handling
"""

import os
import sys
import re
import time
import shutil
from pathlib import Path
from typing import List
import argparse

try:
    from googletrans import Translator
    from bs4 import BeautifulSoup
except ImportError as e:
    print(f"Error: Missing required library. {e}")
    print("Please install required libraries:")
    print("pip install googletrans==4.0.0rc1 beautifulsoup4 lxml")
    sys.exit(1)


class HTMLHindiTranslator:
    def __init__(self, source_lang="en", target_lang="hi"):
        """
        Initialize the translator

        Args:
            source_lang (str): Source language code (default: 'en' for English)
            target_lang (str): Target language code (default: 'hi' for Hindi)
        """
        self.translator = Translator()
        self.source_lang = source_lang
        self.target_lang = target_lang

        # Elements that typically contain translatable text
        self.text_elements = {
            "p",
            "div",
            "span",
            "h1",
            "h2",
            "h3",
            "h4",
            "h5",
            "h6",
            "title",
            "meta",
            "a",
            "li",
            "td",
            "th",
            "label",
            "button",
            "input",
            "textarea",
            "option",
            "figcaption",
            "caption",
            "blockquote",
            "cite",
            "abbr",
            "acronym",
            "strong",
            "em",
            "b",
            "i",
            "u",
            "small",
            "big",
            "sub",
            "sup",
        }

        # Attributes that might contain translatable text
        self.text_attributes = {
            "title",
            "alt",
            "placeholder",
            "aria-label",
            "aria-description",
            "data-tooltip",
            "data-title",
        }

        # Elements to skip (scripts, styles, etc.)
        self.skip_elements = {"script", "style", "code", "pre", "noscript"}

        # Track translation statistics
        self.stats = {
            "files_processed": 0,
            "files_translated": 0,
            "files_skipped": 0,
            "total_text_blocks": 0,
            "total_translations": 0,
            "errors": [],
        }

    def find_html_files(self, directory: str) -> List[Path]:
        """Find all HTML files in the given directory recursively"""
        html_files = []
        directory_path = Path(directory)

        if not directory_path.exists():
            print(f"Error: Directory '{directory}' does not exist")
            return html_files

        for file_path in directory_path.rglob("*.html"):
            html_files.append(file_path)

        return html_files

    def is_translatable_text(self, text: str) -> bool:
        """Check if text contains translatable content"""
        if not text or not text.strip():
            return False

        # Remove HTML tags and whitespace
        clean_text = re.sub(r"<[^>]+>", "", text).strip()

        # Check if text contains English characters
        if re.search(r"[a-zA-Z]", clean_text):
            # Skip if it's mostly numbers, URLs, or technical content
            if re.match(r"^[\d\s\-_\.\/\\]+$", clean_text):
                return False
            if re.match(r"^https?://", clean_text):
                return False
            if re.match(r"^[A-Z_]+$", clean_text):  # Likely constants/enums
                return False
            return True

        return False

    def translate_text(self, text: str, max_retries: int = 3) -> str:
        """Translate text from English to Hindi with retry logic"""
        if not text or not text.strip():
            return text

        for attempt in range(max_retries):
            try:
                # Add delay to avoid rate limiting
                if attempt > 0:
                    time.sleep(2**attempt)

                result = self.translator.translate(
                    text, src=self.source_lang, dest=self.target_lang
                )

                if result and result.text:
                    return result.text

            except Exception as e:
                if attempt == max_retries - 1:
                    self.stats["errors"].append(
                        f"Translation failed for '{text[:50]}...': {str(e)}"
                    )
                    return text
                continue

        return text

    def translate_element_text(self, element, soup) -> None:
        """Translate text content of an HTML element"""
        if element.name in self.skip_elements:
            return

        # Handle text nodes
        for content in element.contents:
            if isinstance(content, str):
                if self.is_translatable_text(content):
                    translated = self.translate_text(content)
                    if translated != content:
                        content.replace_with(translated)
                        self.stats["total_translations"] += 1

        # Handle text attributes
        for attr_name in self.text_attributes:
            if element.has_attr(attr_name):
                attr_value = element[attr_name]
                if self.is_translatable_text(attr_value):
                    translated = self.translate_text(attr_value)
                    if translated != attr_value:
                        element[attr_name] = translated
                        self.stats["total_translations"] += 1

    def translate_html_file(self, file_path: Path) -> bool:
        """Translate a single HTML file"""
        try:
            print(f"Processing: {file_path}")

            # Read the HTML file
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()

            # Parse HTML
            soup = BeautifulSoup(html_content, "html.parser")

            # Track if any translations were made
            original_content = str(soup)
            text_blocks_found = 0

            # Translate text elements
            for element in soup.find_all(self.text_elements):
                self.translate_element_text(element, soup)
                text_blocks_found += 1

            # Translate title tag
            title_tag = soup.find("title")
            if title_tag and title_tag.string:
                if self.is_translatable_text(title_tag.string):
                    translated_title = self.translate_text(title_tag.string)
                    if translated_title != title_tag.string:
                        title_tag.string = translated_title
                        self.stats["total_translations"] += 1

            # Translate meta description
            meta_desc = soup.find("meta", attrs={"name": "description"})
            if meta_desc and meta_desc.get("content"):
                if self.is_translatable_text(meta_desc["content"]):
                    translated_desc = self.translate_text(meta_desc["content"])
                    if translated_desc != meta_desc["content"]:
                        meta_desc["content"] = translated_desc
                        self.stats["total_translations"] += 1

            # Check if any changes were made
            new_content = str(soup)
            if new_content != original_content:
                # Create backup
                backup_path = file_path.with_suffix(".html.backup")
                shutil.copy2(file_path, backup_path)

                # Write translated content
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(new_content)

                print(f"  ✓ Translated {self.stats['total_translations']} text blocks")
                self.stats["files_translated"] += 1
                return True
            else:
                print(f"  - No translatable content found")
                self.stats["files_skipped"] += 1
                return False

        except Exception as e:
            error_msg = f"Error processing {file_path}: {str(e)}"
            print(f"  ✗ {error_msg}")
            self.stats["errors"].append(error_msg)
            return False

    def translate_directory(self, directory: str) -> None:
        """Translate all HTML files in the given directory"""
        print(f"Starting HTML to Hindi translation...")
        print(f"Source directory: {directory}")
        print(f"Source language: {self.source_lang}")
        print(f"Target language: {self.target_lang}")
        print("-" * 60)

        # Find HTML files
        html_files = self.find_html_files(directory)

        if not html_files:
            print("No HTML files found in the specified directory.")
            return

        print(f"Found {len(html_files)} HTML files")
        print()

        # Process each file
        for i, file_path in enumerate(html_files, 1):
            print(f"[{i}/{len(html_files)}] ", end="")
            self.translate_html_file(file_path)
            self.stats["files_processed"] += 1

            # Add delay between files to avoid rate limiting
            if i < len(html_files):
                time.sleep(1)

        # Print summary
        self.print_summary()

    def print_summary(self) -> None:
        """Print translation summary"""
        print("\n" + "=" * 60)
        print("TRANSLATION SUMMARY")
        print("=" * 60)
        print(f"Files processed: {self.stats['files_processed']}")
        print(f"Files translated: {self.stats['files_translated']}")
        print(f"Files skipped: {self.stats['files_skipped']}")
        print(f"Total text blocks processed: {self.stats['total_text_blocks']}")
        print(f"Total translations made: {self.stats['total_translations']}")

        if self.stats["errors"]:
            print(f"\nErrors encountered: {len(self.stats['errors'])}")
            for error in self.stats["errors"][:5]:  # Show first 5 errors
                print(f"  - {error}")
            if len(self.stats["errors"]) > 5:
                print(f"  ... and {len(self.stats['errors']) - 5} more errors")

        print(f"\nBackup files created with .backup extension")
        print("=" * 60)


def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description="Translate HTML files from English to Hindi",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python translate_html_to_hindi.py .
  python translate_html_to_hindi.py /path/to/html/files
  python translate_html_to_hindi.py --source-lang en --target-lang hi .
        """,
    )

    parser.add_argument(
        "directory",
        nargs="?",
        default=".",
        help="Directory containing HTML files (default: current directory)",
    )

    parser.add_argument(
        "--source-lang", default="en", help="Source language code (default: en)"
    )

    parser.add_argument(
        "--target-lang",
        default="hi",
        help="Target language code (default: hi for Hindi)",
    )

    args = parser.parse_args()

    # Validate directory
    if not os.path.exists(args.directory):
        print(f"Error: Directory '{args.directory}' does not exist")
        sys.exit(1)

    if not os.path.isdir(args.directory):
        print(f"Error: '{args.directory}' is not a directory")
        sys.exit(1)

    # Create translator and start translation
    try:
        translator = HTMLHindiTranslator(
            source_lang=args.source_lang, target_lang=args.target_lang
        )
        translator.translate_directory(args.directory)

    except KeyboardInterrupt:
        print("\n\nTranslation interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nFatal error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
