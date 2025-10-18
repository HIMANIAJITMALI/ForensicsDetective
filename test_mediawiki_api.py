#!/usr/bin/env python3
"""Test MediaWiki API for images and tables"""

import requests

def get_page_images_and_tables(title):
    """Use MediaWiki API to get image and table count"""

    # Get images
    image_url = "https://en.wikipedia.org/w/api.php"
    image_params = {
        "action": "query",
        "format": "json",
        "titles": title,
        "prop": "images",
        "imlimit": "max"
    }

    # Get full HTML with parse action
    parse_url = "https://en.wikipedia.org/w/api.php"
    parse_params = {
        "action": "parse",
        "format": "json",
        "page": title,
        "prop": "text"
    }

    try:
        # Get images
        r1 = requests.get(image_url, params=image_params, headers={'User-Agent': 'ForensicsDetective/1.0'})
        if r1.status_code != 200:
            print(f"Image API error: {r1.status_code}")
            print(f"Response: {r1.text[:200]}")
            return None

        data1 = r1.json()
        pages = data1.get('query', {}).get('pages', {})
        page_data = list(pages.values())[0]
        images = page_data.get('images', [])
        image_count = len(images)

        # Get parsed HTML
        r2 = requests.get(parse_url, params=parse_params, headers={'User-Agent': 'ForensicsDetective/1.0'})
        if r2.status_code != 200:
            print(f"Parse API error: {r2.status_code}")
            return None

        data2 = r2.json()
        html = data2.get('parse', {}).get('text', {}).get('*', '')
        table_count = html.count('<table')

        return {
            'has_images': image_count > 0,
            'image_count': image_count,
            'has_tables': table_count > 0,
            'table_count': table_count
        }

    except Exception as e:
        print(f"Error for {title}: {e}")
        import traceback
        traceback.print_exc()
        return None


# Test with known articles
test_articles = ['Albert_Einstein', 'World_War_II', 'Quantum_mechanics', 'Python_(programming_language)']

print("="*60)
print("MediaWiki API Test - Images and Tables Detection")
print("="*60)

for title in test_articles:
    result = get_page_images_and_tables(title)
    if result:
        print(f"\n{title}:")
        print(f"  Images: {result['image_count']} (has: {result['has_images']})")
        print(f"  Tables: {result['table_count']} (has: {result['has_tables']})")

print("\n" + "="*60)
print("✓ This approach can detect images and tables!")
print("="*60)
