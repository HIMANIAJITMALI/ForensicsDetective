#!/usr/bin/env python3
"""Test Wikipedia API format to debug complexity detection"""

import wikipediaapi

# Test with HTML format (what we're using)
wiki_html = wikipediaapi.Wikipedia(
    language='en',
    extract_format=wikipediaapi.ExtractFormat.HTML,
    user_agent='ForensicsDetective/1.0'
)

# Test with a known article that has images and tables
page = wiki_html.page('Albert_Einstein')

if page.exists():
    text = page.text

    # Check first 2000 characters
    print("="*60)
    print("Wikipedia API HTML Format Test")
    print("Article: Albert_Einstein")
    print("="*60)
    print("\nFirst 2000 characters of page.text:")
    print(text[:2000])
    print("\n" + "="*60)
    print("Checking for expected tags:")
    print(f"  Contains '<img': {text.count('<img')}")
    print(f"  Contains '<table': {text.count('<table')}")
    print(f"  Contains '<ul>': {text.count('<ul>')}")
    print(f"  Contains '<ol>': {text.count('<ol>')}")
    print(f"  Contains '<h1': {text.count('<h1')}")
    print(f"  Contains '<h2': {text.count('<h2')}")
    print(f"  Contains '<ref': {text.count('<ref')}")
    print("="*60)
