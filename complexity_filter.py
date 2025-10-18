#!/usr/bin/env python3
"""
Document Complexity Filter for Assignment 5.2.2 Requirements

Filters Wikipedia articles to meet complexity requirements:
- 30%+ must have images/charts/diagrams
- 25%+ must have tables
- Complex formatting: headings, lists, equations, citations
"""

import wikipediaapi
import requests
import time
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)

class ComplexityAnalyzer:
    """Analyzes document complexity for 5.2.2 requirements using MediaWiki API"""

    def __init__(self):
        self.wiki = wikipediaapi.Wikipedia(
            language='en',
            extract_format=wikipediaapi.ExtractFormat.HTML,
            user_agent='ForensicsDetective/1.0'
        )
        self.api_url = "https://en.wikipedia.org/w/api.php"
        self.headers = {'User-Agent': 'ForensicsDetective/1.0 (Research Project)'}

    def _get_images_from_api(self, title: str) -> int:
        """Get image count using MediaWiki API"""
        try:
            params = {
                "action": "query",
                "format": "json",
                "titles": title,
                "prop": "images",
                "imlimit": "max"
            }
            response = requests.get(self.api_url, params=params, headers=self.headers, timeout=10)
            if response.status_code == 200:
                data = response.json()
                pages = data.get('query', {}).get('pages', {})
                page_data = list(pages.values())[0]
                images = page_data.get('images', [])
                return len(images)
            return 0
        except Exception as e:
            logger.warning(f"Error getting images for {title}: {e}")
            return 0

    def _get_parsed_html(self, title: str) -> str:
        """Get full parsed HTML using MediaWiki API"""
        try:
            params = {
                "action": "parse",
                "format": "json",
                "page": title,
                "prop": "text"
            }
            response = requests.get(self.api_url, params=params, headers=self.headers, timeout=10)
            if response.status_code == 200:
                data = response.json()
                return data.get('parse', {}).get('text', {}).get('*', '')
            return ''
        except Exception as e:
            logger.warning(f"Error getting HTML for {title}: {e}")
            return ''

    def analyze_complexity(self, page) -> Dict:
        """
        Analyze document complexity metrics using MediaWiki API

        Returns dict with:
        - has_images: bool
        - image_count: int
        - has_tables: bool
        - table_count: int
        - has_equations: bool
        - has_lists: bool
        - heading_levels: int
        - has_citations: bool
        - complexity_score: float (0-1)
        """
        try:
            title = page.title

            # Get accurate image count from API
            image_count = self._get_images_from_api(title)

            # Small delay to avoid rate limiting
            time.sleep(0.05)

            # Get full HTML for table/structure analysis
            html = self._get_parsed_html(title)

            # Small delay to avoid rate limiting
            time.sleep(0.05)

            metrics = {
                'has_images': image_count > 0,
                'image_count': image_count,
                'has_tables': False,
                'table_count': 0,
                'has_equations': False,
                'has_lists': False,
                'heading_levels': 0,
                'has_citations': False,
                'complexity_score': 0.0
            }

            # Count tables from parsed HTML
            metrics['table_count'] = html.count('<table')
            metrics['has_tables'] = metrics['table_count'] > 0

            # Check for equations (math tags or formulas)
            metrics['has_equations'] = ('<math' in html or
                                       'class="mwe-math' in html or
                                       'class="mwe-math-element' in html)

            # Check for lists
            metrics['has_lists'] = ('<ul>' in html or '<ol>' in html)

            # Count heading levels
            for i in range(1, 7):
                if f'<h{i}' in html:
                    metrics['heading_levels'] = max(metrics['heading_levels'], i)

            # Check for citations (references)
            metrics['has_citations'] = ('class="reference' in html or
                                       'id="cite' in html or
                                       '<sup' in html)

            # Calculate complexity score
            score = 0.0
            if metrics['has_images']:
                score += 0.25
            if metrics['has_tables']:
                score += 0.25
            if metrics['has_equations']:
                score += 0.15
            if metrics['has_lists']:
                score += 0.10
            if metrics['heading_levels'] >= 3:
                score += 0.15
            if metrics['has_citations']:
                score += 0.10

            metrics['complexity_score'] = score

            return metrics

        except Exception as e:
            logger.error(f"Error analyzing complexity for {page.title}: {e}")
            return None

    def meets_requirements(self, metrics: Dict,
                          require_images: bool = False,
                          require_tables: bool = False) -> bool:
        """
        Check if document meets complexity requirements

        Args:
            metrics: Complexity metrics dict
            require_images: Must have images (for 30% quota)
            require_tables: Must have tables (for 25% quota)
        """
        if not metrics:
            return False

        # Basic requirements (all documents)
        if metrics['complexity_score'] < 0.3:
            return False

        if metrics['heading_levels'] < 2:
            return False

        if not metrics['has_lists']:
            return False

        # Specific requirements
        if require_images and not metrics['has_images']:
            return False

        if require_tables and not metrics['has_tables']:
            return False

        return True

    def categorize_by_complexity(self, article_list: List[str]) -> Dict[str, List[str]]:
        """
        Categorize articles by complexity features

        Returns:
            {
                'with_images': [...],
                'with_tables': [...],
                'with_equations': [...],
                'high_complexity': [...]
            }
        """
        categories = {
            'with_images': [],
            'with_tables': [],
            'with_equations': [],
            'with_both': [],  # images AND tables
            'high_complexity': []
        }

        for title in article_list:
            try:
                page = self.wiki.page(title)
                if not page.exists():
                    continue

                metrics = self.analyze_complexity(page)
                if not metrics:
                    continue

                if metrics['has_images']:
                    categories['with_images'].append(title)

                if metrics['has_tables']:
                    categories['with_tables'].append(title)

                if metrics['has_equations']:
                    categories['with_equations'].append(title)

                if metrics['has_images'] and metrics['has_tables']:
                    categories['with_both'].append(title)

                if metrics['complexity_score'] >= 0.6:
                    categories['high_complexity'].append(title)

            except Exception as e:
                logger.error(f"Error processing {title}: {e}")
                continue

        return categories

def validate_complexity_distribution(documents: List[Dict]) -> Dict:
    """
    Validate that document set meets 5.2.2 requirements

    Requirements:
    - 30%+ with images
    - 25%+ with tables
    """
    total = len(documents)
    with_images = sum(1 for d in documents if d.get('has_images', False))
    with_tables = sum(1 for d in documents if d.get('has_tables', False))

    results = {
        'total_documents': total,
        'with_images': with_images,
        'with_tables': with_tables,
        'images_percentage': (with_images / total * 100) if total > 0 else 0,
        'tables_percentage': (with_tables / total * 100) if total > 0 else 0,
        'meets_image_requirement': (with_images / total) >= 0.30 if total > 0 else False,
        'meets_table_requirement': (with_tables / total) >= 0.25 if total > 0 else False
    }

    return results

def main():
    """Test complexity filtering"""
    print("="*60)
    print("Document Complexity Filter - Assignment 5.2.2")
    print("="*60)

    analyzer = ComplexityAnalyzer()

    # Test with known complex articles
    test_articles = [
        "Quantum_mechanics",  # Has equations
        "World_War_II",       # Has tables and images
        "DNA",                # Has diagrams
        "Python_(programming_language)",  # Has code and tables
        "Mathematics"         # Has equations and complex formatting
    ]

    print("\nTesting complexity analysis on sample articles:\n")

    for title in test_articles:
        page = analyzer.wiki.page(title)
        if page.exists():
            metrics = analyzer.analyze_complexity(page)
            print(f"{title}:")
            print(f"  Images: {metrics['image_count']}")
            print(f"  Tables: {metrics['table_count']}")
            print(f"  Equations: {metrics['has_equations']}")
            print(f"  Lists: {metrics['has_lists']}")
            print(f"  Heading Levels: {metrics['heading_levels']}")
            print(f"  Citations: {metrics['has_citations']}")
            print(f"  Complexity Score: {metrics['complexity_score']:.2f}")
            print(f"  Meets Requirements: {analyzer.meets_requirements(metrics)}")
            print()

    print("\nRequirements for 5.2.2:")
    print("- 30%+ documents with images (1,650+ of 5,500)")
    print("- 25%+ documents with tables (1,375+ of 5,500)")
    print("- All documents: Complex formatting (headings, lists, citations)")

if __name__ == "__main__":
    main()
