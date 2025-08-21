# HTML to Hindi Translation Script

This script automatically extracts all text content from HTML files, translates it from English to Hindi using Google Translate, and replaces the original text with the translated version while preserving the HTML structure.

## Features

- **Recursive Processing**: Finds all HTML files in the specified directory and subdirectories
- **Smart Text Detection**: Identifies translatable text while skipping code, URLs, and technical content
- **HTML Structure Preservation**: Maintains all HTML tags, attributes, and formatting
- **Comprehensive Coverage**: Translates text in various HTML elements including:
  - Paragraphs, headings, links, lists
  - Title tags and meta descriptions
  - Form labels and placeholders
  - Alt text and tooltips
- **Backup Creation**: Automatically creates backup files before making changes
- **Progress Tracking**: Shows real-time progress and translation statistics
- **Error Handling**: Gracefully handles translation errors and continues processing

## Requirements

- Python 3.6 or higher
- Internet connection (for Google Translate API)

## Installation

1. **Clone or download** the script files to your local machine

2. **Install required dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

   Or install manually:

   ```bash
   pip install googletrans==4.0.0rc1 beautifulsoup4 lxml
   ```

## Usage

### Basic Usage

Translate all HTML files in the current directory:

```bash
python translate_html_to_hindi_simple.py
```

### Specify Directory

Translate HTML files in a specific directory:

```bash
python translate_html_to_hindi_simple.py /path/to/html/files
```

### Custom Language Settings

Translate from English to a different language:

```bash
python translate_html_to_hindi_simple.py --source-lang en --target-lang fr
```

### Command Line Options

- `directory`: Path to directory containing HTML files (default: current directory)
- `--source-lang`: Source language code (default: 'en' for English)
- `--target-lang`: Target language code (default: 'hi' for Hindi)

## Language Codes

Common language codes:

- `en` - English
- `hi` - Hindi
- `fr` - French
- `es` - Spanish
- `de` - German
- `ja` - Japanese
- `ko` - Korean
- `zh` - Chinese

## How It Works

1. **File Discovery**: Recursively searches for `.html` files in the specified directory
2. **HTML Parsing**: Uses BeautifulSoup to parse HTML and identify text elements
3. **Text Extraction**: Extracts text content from various HTML elements and attributes
4. **Translation**: Sends text to Google Translate API for translation
5. **Content Replacement**: Replaces original text with translated versions
6. **Backup Creation**: Creates backup files with `.backup` extension
7. **File Saving**: Writes translated content back to the original files

## What Gets Translated

### HTML Elements

- `<p>`, `<div>`, `<span>`, `<h1>` through `<h6>`
- `<title>`, `<meta>`, `<a>`, `<li>`, `<td>`, `<th>`
- `<label>`, `<button>`, `<input>`, `<textarea>`
- `<figcaption>`, `<caption>`, `<blockquote>`
- `<strong>`, `<em>`, `<b>`, `<i>`, `<u>`

### Attributes

- `title`, `alt`, `placeholder`
- `aria-label`, `aria-description`
- `data-tooltip`, `data-title`

### What's Skipped

- `<script>`, `<style>`, `<code>`, `<pre>` content
- URLs and file paths
- Technical constants and enum values
- Numbers and mathematical expressions

## Output

The script provides:

- Real-time progress updates
- Translation statistics
- Error reporting
- Backup file creation

### Example Output

```
Starting HTML to Hindi translation...
Source directory: /path/to/html/files
Source language: en
Target language: hi
------------------------------------------------------------
Found 15 HTML files

[1/15] Processing: /path/to/html/files/index.html
  ✓ Translated 45 text blocks
[2/15] Processing: /path/to/html/files/about.html
  ✓ Translated 32 text blocks
...

============================================================
TRANSLATION SUMMARY
============================================================
Files processed: 15
Files translated: 15
Files skipped: 0
Total translations made: 523
============================================================
```

## Backup Files

Original files are automatically backed up with `.backup` extension before translation. You can restore the original content by renaming backup files if needed.

## Error Handling

The script handles various error scenarios:

- Network connectivity issues
- Translation API rate limits
- File permission problems
- Malformed HTML content

Errors are logged and displayed in the summary, but processing continues with other files.

## Rate Limiting

The script includes built-in delays between API calls to avoid hitting Google Translate rate limits. This may make the process slower but ensures reliable translation.

## Limitations

- **Internet Required**: Requires active internet connection for Google Translate API
- **API Limits**: Subject to Google Translate API usage limits
- **Translation Quality**: Depends on Google Translate accuracy
- **Large Files**: Very large HTML files may take longer to process

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed correctly
2. **Network Errors**: Check internet connectivity
3. **Permission Errors**: Ensure write permissions for the target directory
4. **Rate Limiting**: The script automatically handles this, but may slow down

### Getting Help

If you encounter issues:

1. Check that all dependencies are installed
2. Verify internet connectivity
3. Check file permissions
4. Review error messages in the output

## License

This script is provided as-is for educational and practical use. Please respect Google Translate's terms of service when using this tool.

## Contributing

Feel free to modify and improve the script according to your needs. Consider contributing improvements back to the community.
