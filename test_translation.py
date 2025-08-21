#!/usr/bin/env python3
"""
Test script for HTML to Hindi translation

This script creates a sample HTML file and demonstrates the translation process.
"""

import os
from pathlib import Path


def create_test_html():
    """Create a sample HTML file for testing"""
    test_html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sample HTML Page for Translation Testing</title>
    <meta name="description" content="This is a sample HTML page to test the translation script functionality">
</head>
<body>
    <header>
        <h1>Welcome to Our Website</h1>
        <nav>
            <ul>
                <li><a href="#home" title="Go to home page">Home</a></li>
                <li><a href="#about" title="Learn about us">About</a></li>
                <li><a href="#contact" title="Contact information">Contact</a></li>
            </ul>
        </nav>
    </header>
    
    <main>
        <section id="home">
            <h2>Home Section</h2>
            <p>This is the main content area of our website. Here you can find information about our services and products.</p>
            <div class="feature-box">
                <h3>Key Features</h3>
                <p>Our platform offers several key features that make it stand out from the competition.</p>
                <ul>
                    <li>Easy to use interface</li>
                    <li>Fast performance</li>
                    <li>Secure data handling</li>
                    <li>24/7 customer support</li>
                </ul>
            </div>
        </section>
        
        <section id="about">
            <h2>About Us</h2>
            <p>We are a dedicated team of professionals committed to providing the best possible service to our customers.</p>
            <blockquote>
                <p>Quality is not an act, it is a habit.</p>
                <cite>- Aristotle</cite>
            </blockquote>
        </section>
        
        <section id="contact">
            <h2>Contact Information</h2>
            <form>
                <label for="name">Full Name:</label>
                <input type="text" id="name" name="name" placeholder="Enter your full name" required>
                
                <label for="email">Email Address:</label>
                <input type="email" id="email" name="email" placeholder="Enter your email address" required>
                
                <label for="message">Message:</label>
                <textarea id="message" name="message" placeholder="Type your message here" rows="4"></textarea>
                
                <button type="submit">Send Message</button>
            </form>
        </section>
    </main>
    
    <footer>
        <p>&copy; 2024 Sample Website. All rights reserved.</p>
        <p>This is a test page for demonstrating HTML translation capabilities.</p>
    </footer>
</body>
</html>"""

    # Create test directory if it doesn't exist
    test_dir = Path("test_files")
    test_dir.mkdir(exist_ok=True)

    # Write test HTML file
    test_file = test_dir / "sample.html"
    with open(test_file, "w", encoding="utf-8") as f:
        f.write(test_html)

    print(f"Created test HTML file: {test_file}")
    return test_file


def run_test_translation():
    """Run a test translation on the sample file"""
    try:
        from translate_html_to_hindi_simple import HTMLHindiTranslator

        print("Testing HTML to Hindi translation...")
        print("=" * 50)

        # Create test file
        test_file = create_test_html()

        # Create translator
        translator = HTMLHindiTranslator()

        # Translate the test file
        print(f"\nTranslating: {test_file}")
        success = translator.translate_html_file(test_file)

        if success:
            print(f"\n✓ Translation completed successfully!")
            print(f"Total translations made: {translator.stats['total_translations']}")

            # Show some translated content
            with open(test_file, "r", encoding="utf-8") as f:
                content = f.read()

            # Find title tag
            from bs4 import BeautifulSoup

            soup = BeautifulSoup(content, "html.parser")
            title = soup.find("title")
            if title:
                print(f"\nTranslated title: {title.string}")

            # Find first paragraph
            first_p = soup.find("p")
            if first_p:
                print(f"First paragraph: {first_p.get_text()[:100]}...")

        else:
            print("\n✗ Translation failed or no translatable content found")

        # Show backup file
        backup_file = test_file.with_suffix(".html.backup")
        if backup_file.exists():
            print(f"\nBackup file created: {backup_file}")

    except ImportError as e:
        print(f"Error: Could not import translation module. {e}")
        print("Make sure you have installed the required dependencies:")
        print("pip install -r requirements.txt")
    except Exception as e:
        print(f"Error during test: {e}")


if __name__ == "__main__":
    run_test_translation()
