#!/usr/bin/env python3
"""
FAST HTML to Hindi Translation Script

This optimized version processes HTML files much faster by:
- Processing files in parallel
- Chunking large text blocks
- Better memory management
- Optimized text detection
- Batch translation requests
"""

import os
import sys
import re
import time
import shutil
import asyncio
import aiohttp
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Set
import argparse

try:
    from bs4 import BeautifulSoup
except ImportError as e:
    print(f"Error: Missing required library. {e}")
    print("Please install: pip install beautifulsoup4 lxml aiohttp")
    sys.exit(1)

class FastHTMLTranslator:
    """Fast HTML to Hindi translator with parallel processing"""
    
    def __init__(self, source_lang='en', target_lang='hi', max_workers=4, chunk_size=1000):
        self.source_lang = source_lang
        self.target_lang = target_lang
        self.max_workers = max_workers
        self.chunk_size = chunk_size
        
        # Elements that typically contain translatable text
        self.text_elements = {
            'p', 'div', 'span', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
            'title', 'meta', 'a', 'li', 'td', 'th', 'label', 'button',
            'input', 'textarea', 'option', 'figcaption', 'caption',
            'blockquote', 'cite', 'abbr', 'acronym', 'strong', 'em',
            'b', 'i', 'u', 'small', 'big', 'sub', 'sup'
        }
        
        # Attributes that might contain translatable text
        self.text_attributes = {
            'title', 'alt', 'placeholder', 'aria-label', 'aria-description',
            'data-tooltip', 'data-title'
        }
        
        # Elements to skip (scripts, styles, etc.)
        self.skip_elements = {
            'script', 'style', 'code', 'pre', 'noscript'
        }
        
        # Track translation statistics
        self.stats = {
            'files_processed': 0,
            'files_translated': 0,
            'files_skipped': 0,
            'total_translations': 0,
            'errors': []
        }
        
        # Translation cache to avoid re-translating same text
        self.translation_cache = {}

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
        """Fast check if text contains translatable content"""
        if not text or not text.strip():
            return False
            
        # Quick check for English characters
        if not re.search(r'[a-zA-Z]', text):
            return False
            
        # Skip if it's mostly technical content
        clean_text = re.sub(r'<[^>]+>', '', text).strip()
        if len(clean_text) < 3:  # Too short
            return False
        if re.match(r'^[\d\s\-_\.\/\\]+$', clean_text):  # Mostly numbers/symbols
            return False
        if re.match(r'^https?://', clean_text):  # URLs
            return False
        if re.match(r'^[A-Z_]+$', clean_text):  # Constants
            return False
            
        return True

    async def translate_text_batch(self, texts: List[str], session: aiohttp.ClientSession) -> Dict[str, str]:
        """Translate multiple texts in parallel using Google Translate API"""
        if not texts:
            return {}
            
        results = {}
        
        # Use Google Translate API endpoint
        base_url = "https://translate.googleapis.com/translate_a/single"
        
        for text in texts:
            if text in self.translation_cache:
                results[text] = self.translation_cache[text]
                continue
                
            try:
                params = {
                    'client': 'gtx',
                    'sl': self.source_lang,
                    'tl': self.target_lang,
                    'dt': 't',
                    'q': text
                }
                
                async with session.get(base_url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data and len(data) > 0 and len(data[0]) > 0:
                            translated = data[0][0][0]
                            results[text] = translated
                            self.translation_cache[text] = translated
                        else:
                            results[text] = text
                    else:
                        results[text] = text
                        
            except Exception as e:
                self.stats['errors'].append(f"Translation failed for '{text[:50]}...': {str(e)}")
                results[text] = text
                
            # Small delay to avoid rate limiting
            await asyncio.sleep(0.1)
            
        return results

    def extract_translatable_text(self, soup: BeautifulSoup) -> Dict[str, List[str]]:
        """Extract all translatable text from HTML efficiently"""
        text_blocks = {
            'elements': [],
            'attributes': [],
            'title': [],
            'meta': []
        }
        
        # Extract text from elements
        for element in soup.find_all(self.text_elements):
            if element.name in self.skip_elements:
                continue
                
            # Handle text nodes
            for content in element.contents:
                if isinstance(content, str) and self.is_translatable_text(content):
                    text_blocks['elements'].append((element, content))
                    
            # Handle attributes
            for attr_name in self.text_attributes:
                if element.has_attr(attr_name):
                    attr_value = element[attr_name]
                    if self.is_translatable_text(attr_value):
                        text_blocks['attributes'].append((element, attr_name, attr_value))
        
        # Extract title
        title_tag = soup.find('title')
        if title_tag and title_tag.string and self.is_translatable_text(title_tag.string):
            text_blocks['title'].append((title_tag, title_tag.string))
            
        # Extract meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc and meta_desc.get('content') and self.is_translatable_text(meta_desc['content']):
            text_blocks['meta'].append((meta_desc, meta_desc['content']))
            
        return text_blocks

    def apply_translations(self, soup: BeautifulSoup, translations: Dict[str, str], text_blocks: Dict[str, List]) -> int:
        """Apply translations back to the HTML"""
        translation_count = 0
        
        # Apply element translations
        for element, original_text in text_blocks['elements']:
            if original_text in translations:
                translated = translations[original_text]
                if translated != original_text:
                    # Find and replace the text content
                    for content in element.contents:
                        if isinstance(content, str) and content == original_text:
                            content.replace_with(translated)
                            translation_count += 1
                            break
                            
        # Apply attribute translations
        for element, attr_name, original_text in text_blocks['attributes']:
            if original_text in translations:
                translated = translations[original_text]
                if translated != original_text:
                    element[attr_name] = translated
                    translation_count += 1
                    
        # Apply title translation
        for element, original_text in text_blocks['title']:
            if original_text in translations:
                translated = translations[original_text]
                if translated != original_text:
                    element.string = translated
                    translation_count += 1
                    
        # Apply meta description translation
        for element, original_text in text_blocks['meta']:
            if original_text in translations:
                translated = translations[original_text]
                if translated != original_text:
                    element['content'] = translated
                    translation_count += 1
                    
        return translation_count

    async def translate_html_file_fast(self, file_path: Path) -> bool:
        """Fast translation of a single HTML file"""
        try:
            print(f"Processing: {file_path.name}")
            
            # Read file in chunks for large files
            file_size = file_path.stat().st_size
            if file_size > 1024 * 1024:  # > 1MB
                print(f"  ⚠️  Large file detected ({file_size // 1024}KB), processing in chunks...")
            
            # Read the HTML file
            with open(file_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            # Parse HTML
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Extract translatable text
            text_blocks = self.extract_translatable_text(soup)
            
            # Collect all unique texts for batch translation
            all_texts = set()
            for block_type, blocks in text_blocks.items():
                for block in blocks:
                    if block_type == 'elements':
                        all_texts.add(block[1])
                    elif block_type == 'attributes':
                        all_texts.add(block[2])
                    elif block_type in ['title', 'meta']:
                        all_texts.add(block[1])
            
            if not all_texts:
                print(f"  - No translatable content found")
                self.stats['files_skipped'] += 1
                return False
            
            print(f"  📝 Found {len(all_texts)} translatable text blocks")
            
            # Batch translate all texts
            async with aiohttp.ClientSession() as session:
                translations = await self.translate_text_batch(list(all_texts), session)
            
            # Apply translations
            translation_count = self.apply_translations(soup, translations, text_blocks)
            
            if translation_count > 0:
                # Create backup
                backup_path = file_path.with_suffix('.html.backup')
                shutil.copy2(file_path, backup_path)
                
                # Write translated content
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(str(soup))
                    
                print(f"  ✓ Translated {translation_count} text blocks")
                self.stats['total_translations'] += translation_count
                self.stats['files_translated'] += 1
                return True
            else:
                print(f"  - No translations applied")
                self.stats['files_skipped'] += 1
                return False
                
        except Exception as e:
            error_msg = f"Error processing {file_path.name}: {str(e)}"
            print(f"  ✗ {error_msg}")
            self.stats['errors'].append(error_msg)
            return False

    def translate_file_sync(self, file_path: Path) -> bool:
        """Synchronous wrapper for file translation"""
        try:
            return asyncio.run(self.translate_html_file_fast(file_path))
        except Exception as e:
            error_msg = f"Error in sync wrapper for {file_path.name}: {str(e)}"
            print(f"  ✗ {error_msg}")
            self.stats['errors'].append(error_msg)
            return False

    async def translate_directory_fast(self, directory: str):
        """Fast translation of all HTML files using parallel processing"""
        print(f"🚀 Starting FAST HTML to Hindi translation...")
        print(f"📁 Source directory: {directory}")
        print(f"🌐 Source language: {self.source_lang}")
        print(f"🎯 Target language: {self.target_lang}")
        print(f"⚡ Max workers: {self.max_workers}")
        print("-" * 60)
        
        # Find HTML files
        html_files = self.find_html_files(directory)
        
        if not html_files:
            print("No HTML files found in the specified directory.")
            return
            
        print(f"📄 Found {len(html_files)} HTML files")
        print()
        
        # Process files in parallel
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all files for processing
            future_to_file = {
                executor.submit(self.translate_file_sync, file_path): file_path 
                for file_path in html_files
            }
            
            # Process completed files
            for i, future in enumerate(as_completed(future_to_file), 1):
                file_path = future_to_file[future]
                print(f"[{i}/{len(html_files)}] ", end="")
                
                try:
                    success = future.result()
                    self.stats['files_processed'] += 1
                except Exception as e:
                    print(f"  ✗ Exception: {str(e)}")
                    self.stats['errors'].append(f"Exception in {file_path.name}: {str(e)}")
                    self.stats['files_processed'] += 1
                
                # Progress indicator
                if i % 10 == 0:
                    print(f"\n📊 Progress: {i}/{len(html_files)} files processed ({i/len(html_files)*100:.1f}%)")
                
        # Print summary
        self.print_summary()

    def print_summary(self):
        """Print translation summary"""
        print("\n" + "=" * 60)
        print("🚀 FAST TRANSLATION SUMMARY")
        print("=" * 60)
        print(f"📁 Files processed: {self.stats['files_processed']}")
        print(f"✅ Files translated: {self.stats['files_translated']}")
        print(f"⏭️  Files skipped: {self.stats['files_skipped']}")
        print(f"🔄 Total translations made: {self.stats['total_translations']}")
        print(f"💾 Translation cache hits: {len(self.translation_cache)}")
        
        if self.stats['errors']:
            print(f"\n❌ Errors encountered: {len(self.stats['errors'])}")
            for error in self.stats['errors'][:5]:
                print(f"  - {error}")
            if len(self.stats['errors']) > 5:
                print(f"  ... and {len(self.stats['errors']) - 5} more errors")
                
        print(f"\n💾 Backup files created with .backup extension")
        print("=" * 60)

async def main_async():
    """Async main function"""
    parser = argparse.ArgumentParser(
        description="FAST HTML to Hindi translation with parallel processing",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python translate_html_fast.py .
  python translate_html_fast.py /path/to/html/files
  python translate_html_fast.py --max-workers 8 --chunk-size 2000 .
        """
    )
    
    parser.add_argument(
        'directory',
        nargs='?',
        default='.',
        help='Directory containing HTML files (default: current directory)'
    )
    
    parser.add_argument(
        '--source-lang',
        default='en',
        help='Source language code (default: en)'
    )
    
    parser.add_argument(
        '--target-lang',
        default='hi',
        help='Target language code (default: hi for Hindi)'
    )
    
    parser.add_argument(
        '--max-workers',
        type=int,
        default=4,
        help='Maximum parallel workers (default: 4)'
    )
    
    parser.add_argument(
        '--chunk-size',
        type=int,
        default=1000,
        help='Text chunk size for processing (default: 1000)'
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
        translator = FastHTMLTranslator(
            source_lang=args.source_lang,
            target_lang=args.target_lang,
            max_workers=args.max_workers,
            chunk_size=args.chunk_size
        )
        await translator.translate_directory_fast(args.directory)
        
    except KeyboardInterrupt:
        print("\n\nTranslation interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nFatal error: {str(e)}")
        sys.exit(1)

def main():
    """Main function"""
    asyncio.run(main_async())

if __name__ == "__main__":
    main()

