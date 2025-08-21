#!/usr/bin/env python3
"""
Speed Comparison Script

This script compares the performance of the original vs fast translation scripts.
"""

import time
import subprocess
import sys
from pathlib import Path

def run_translation_script(script_name, test_file):
    """Run a translation script and measure time"""
    print(f"\n🔄 Testing {script_name}...")
    
    start_time = time.time()
    
    try:
        # Run the script on a single test file
        result = subprocess.run([
            sys.executable, script_name, 
            str(test_file.parent)
        ], capture_output=True, text=True, timeout=300)  # 5 minute timeout
        
        end_time = time.time()
        duration = end_time - start_time
        
        if result.returncode == 0:
            print(f"  ✅ Completed in {duration:.2f} seconds")
            return duration
        else:
            print(f"  ❌ Failed: {result.stderr}")
            return None
            
    except subprocess.TimeoutExpired:
        print(f"  ⏰ Timed out after 5 minutes")
        return None
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return None

def create_test_file():
    """Create a test HTML file for speed testing"""
    test_html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Speed Test HTML File</title>
    <meta name="description" content="This is a test file for measuring translation speed">
</head>
<body>
    <h1>Speed Test Page</h1>
    <p>This page contains multiple paragraphs to test translation speed.</p>
    <p>Each paragraph will be processed and translated to Hindi.</p>
    <div class="content">
        <h2>Content Section</h2>
        <p>This is a content section with more text to translate.</p>
        <ul>
            <li>First list item for translation</li>
            <li>Second list item for translation</li>
            <li>Third list item for translation</li>
        </ul>
    </div>
    <footer>
        <p>Footer text that needs translation</p>
    </footer>
</body>
</html>"""
    
    test_dir = Path("speed_test")
    test_dir.mkdir(exist_ok=True)
    
    test_file = test_dir / "speed_test.html"
    with open(test_file, 'w', encoding='utf-8') as f:
        f.write(test_html)
    
    return test_file

def main():
    """Main comparison function"""
    print("🚀 HTML Translation Speed Comparison")
    print("=" * 50)
    
    # Create test file
    test_file = create_test_file()
    print(f"📁 Created test file: {test_file}")
    
    # Check if scripts exist
    original_script = "translate_html_to_hindi_simple.py"
    fast_script = "translate_html_fast.py"
    
    if not Path(original_script).exists():
        print(f"❌ {original_script} not found")
        return
        
    if not Path(fast_script).exists():
        print(f"❌ {fast_script} not found")
        return
    
    # Run speed tests
    print(f"\n🏁 Starting speed comparison...")
    
    # Test original script
    original_time = run_translation_script(original_script, test_file)
    
    # Test fast script
    fast_time = run_translation_script(fast_script, test_file)
    
    # Compare results
    print(f"\n📊 SPEED COMPARISON RESULTS")
    print("=" * 50)
    
    if original_time and fast_time:
        speedup = original_time / fast_time
        print(f"🐌 Original script: {original_time:.2f} seconds")
        print(f"⚡ Fast script: {fast_time:.2f} seconds")
        print(f"🚀 Speed improvement: {speedup:.1f}x faster")
        
        if speedup > 2:
            print(f"🎉 The fast script is significantly faster!")
        elif speedup > 1.5:
            print(f"👍 The fast script shows good improvement")
        else:
            print(f"📈 The fast script shows some improvement")
            
    elif original_time:
        print(f"🐌 Original script: {original_time:.2f} seconds")
        print(f"❌ Fast script: Failed to complete")
        
    elif fast_time:
        print(f"❌ Original script: Failed to complete")
        print(f"⚡ Fast script: {fast_time:.2f} seconds")
        
    else:
        print(f"❌ Both scripts failed to complete")
    
    print(f"\n💡 Tip: For large files, use the fast script with --max-workers 8")
    print(f"💡 Example: python {fast_script} --max-workers 8 .")

if __name__ == "__main__":
    main()

