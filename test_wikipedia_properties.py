#!/usr/bin/env python3
"""Test Wikipedia API page object properties"""

import wikipediaapi
import json

wiki = wikipediaapi.Wikipedia(
    language='en',
    extract_format=wikipediaapi.ExtractFormat.HTML,
    user_agent='ForensicsDetective/1.0'
)

# Test with article known to have images and tables
page = wiki.page('Albert_Einstein')

if page.exists():
    print("="*60)
    print("Wikipedia Page Object Properties")
    print("Article: Albert_Einstein")
    print("="*60)

    # List all available attributes
    attrs = [attr for attr in dir(page) if not attr.startswith('_')]
    print("\nAvailable attributes:")
    for attr in attrs:
        print(f"  - {attr}")

    print("\n" + "="*60)
    print("Checking useful properties:")
    print(f"  title: {page.title}")
    print(f"  pageid: {page.pageid}")
    print(f"  sections count: {len(page.sections)}")
    print(f"  links count: {len(page.links)}")

    # Check if there are image-related properties
    if hasattr(page, 'images'):
        print(f"  images: {len(page.images)} images found!")
        if len(page.images) > 0:
            print("    First 5 images:")
            for img in list(page.images.keys())[:5]:
                print(f"      - {img}")

    if hasattr(page, 'files'):
        print(f"  files: {len(page.files)}")

    if hasattr(page, 'categories'):
        print(f"  categories: {len(page.categories)}")

    print("="*60)
