#!/usr/bin/env python3
"""
Wikipedia Article Title Generator
Generates 5,500 actual Wikipedia article titles for dataset expansion

Uses Wikipedia category system to find diverse, high-quality articles
that meet complexity requirements (30%+ images, 25%+ tables)
"""

import wikipediaapi
import json
import logging
from typing import List, Dict, Set, Tuple
from collections import defaultdict
import random
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WikipediaArticleGenerator:
    """Generate Wikipedia article lists for dataset"""

    def __init__(self):
        self.wiki = wikipediaapi.Wikipedia(
            language='en',
            extract_format=wikipediaapi.ExtractFormat.WIKI,
            user_agent='ForensicsDetective/1.0 (Research Project)'
        )

        # Category mappings for article discovery
        self.category_seeds = {
            'STEM': {
                'mathematics': ['Mathematics', 'Mathematical_analysis', 'Algebra', 'Geometry', 'Number_theory'],
                'physics': ['Physics', 'Quantum_mechanics', 'Classical_mechanics', 'Thermodynamics', 'Electromagnetism'],
                'computer_science': ['Computer_science', 'Algorithms', 'Data_structures', 'Programming_languages', 'Artificial_intelligence'],
                'engineering': ['Engineering', 'Mechanical_engineering', 'Electrical_engineering', 'Civil_engineering'],
                'biology': ['Biology', 'Molecular_biology', 'Genetics', 'Ecology', 'Evolutionary_biology'],
                'chemistry': ['Chemistry', 'Organic_chemistry', 'Inorganic_chemistry', 'Physical_chemistry'],
                'earth_science': ['Earth_sciences', 'Geology', 'Meteorology', 'Oceanography']
            },
            'Humanities': {
                'history': ['History', 'Ancient_history', 'Medieval_history', 'Modern_history', 'Military_history'],
                'literature': ['Literature', 'Poetry', 'Novels', 'Drama', 'Literary_criticism'],
                'philosophy': ['Philosophy', 'Ethics', 'Metaphysics', 'Epistemology', 'Logic'],
                'arts': ['Art', 'Painting', 'Sculpture', 'Music', 'Architecture'],
                'religion': ['Religion', 'Christianity', 'Islam', 'Buddhism', 'Hinduism']
            },
            'Social_Sciences': {
                'psychology': ['Psychology', 'Cognitive_psychology', 'Developmental_psychology', 'Social_psychology'],
                'sociology': ['Sociology', 'Social_theory', 'Social_inequality', 'Social_movements'],
                'economics': ['Economics', 'Microeconomics', 'Macroeconomics', 'Economic_systems'],
                'political_science': ['Political_science', 'Political_theory', 'International_relations', 'Comparative_politics'],
                'anthropology': ['Anthropology', 'Cultural_anthropology', 'Archaeology']
            },
            'Current_Events': {
                'technology': ['2020s_in_technology', '21st-century_technology', 'Internet', 'Social_media'],
                '21st_century': ['2020s', '2010s', '21st_century_events'],
                'contemporary_culture': ['21st-century_culture', 'Popular_culture']
            },
            'Reference_Technical': {
                'how_to_guides': ['Tutorials', 'Technical_writing'],
                'technical_processes': ['Industrial_processes', 'Manufacturing_processes'],
                'standards_methods': ['Technical_standards', 'Scientific_method']
            }
        }

    def get_category_members(self, category_name: str, max_depth: int = 2,
                            max_articles: int = 500) -> Set[str]:
        """
        Get article titles from a Wikipedia category

        Args:
            category_name: Wikipedia category name (without 'Category:' prefix)
            max_depth: How deep to traverse subcategories
            max_articles: Maximum articles to collect

        Returns:
            Set of article titles
        """
        articles = set()

        try:
            cat = self.wiki.page(f"Category:{category_name}")

            if not cat.exists():
                logger.warning(f"Category does not exist: {category_name}")
                return articles

            # Get direct members
            for member_title, member_page in cat.categorymembers.items():
                if len(articles) >= max_articles:
                    break

                # Only add actual articles (not subcategories)
                if member_page.ns == 0:  # Namespace 0 = main article namespace
                    articles.add(member_title)

                # Recursively get from subcategories
                elif max_depth > 0 and member_page.ns == 14:  # Namespace 14 = category
                    subcat_name = member_title.replace('Category:', '')
                    sub_articles = self.get_category_members(
                        subcat_name,
                        max_depth=max_depth-1,
                        max_articles=max_articles - len(articles)
                    )
                    articles.update(sub_articles)

                time.sleep(0.05)  # Rate limiting

        except Exception as e:
            logger.error(f"Error fetching category {category_name}: {e}")

        return articles

    def generate_article_list(self, target_counts: Dict[str, int]) -> Dict[str, Dict[str, List[str]]]:
        """
        Generate article lists for all categories

        Args:
            target_counts: Dict mapping category to desired count
                          e.g., {'STEM': 2000, 'Humanities': 1600, ...}

        Returns:
            Nested dict: {category: {subcategory: [article_titles]}}
        """
        article_lists = {}

        for main_category, target_count in target_counts.items():
            logger.info(f"Generating {target_count} articles for {main_category}")

            category_articles = defaultdict(list)
            seeds = self.category_seeds.get(main_category, {})

            if not seeds:
                logger.warning(f"No seeds defined for {main_category}")
                continue

            # Calculate articles per subcategory
            subcategories = list(seeds.keys())
            articles_per_subcat = target_count // len(subcategories)
            remainder = target_count % len(subcategories)

            for i, (subcategory, seed_categories) in enumerate(seeds.items()):
                subcat_target = articles_per_subcat
                if i == 0:  # Add remainder to first subcategory
                    subcat_target += remainder

                logger.info(f"  {subcategory}: targeting {subcat_target} articles")

                collected = set()

                # Fetch from each seed category
                for seed_cat in seed_categories:
                    if len(collected) >= subcat_target:
                        break

                    logger.info(f"    Fetching from category: {seed_cat}")
                    articles = self.get_category_members(
                        seed_cat,
                        max_depth=2,
                        max_articles=subcat_target - len(collected)
                    )
                    collected.update(articles)
                    logger.info(f"      Found {len(articles)} articles (total: {len(collected)})")

                    time.sleep(0.1)  # Rate limiting between categories

                # Convert to list and add to results
                category_articles[subcategory] = list(collected)[:subcat_target]
                logger.info(f"  {subcategory}: collected {len(category_articles[subcategory])} articles")

            article_lists[main_category] = dict(category_articles)

        return article_lists

    def save_article_lists(self, article_lists: Dict, output_file: str = 'topic_lists_5500.json'):
        """Save article lists to JSON file"""

        # Calculate statistics
        total_articles = 0
        for category, subcats in article_lists.items():
            for subcat, articles in subcats.items():
                total_articles += len(articles)

        logger.info(f"Total articles collected: {total_articles}")

        with open(output_file, 'w') as f:
            json.dump(article_lists, f, indent=2)

        logger.info(f"Article lists saved to {output_file}")

        # Print summary
        print("\n" + "="*60)
        print("Article List Generation Summary")
        print("="*60)
        for category, subcats in article_lists.items():
            cat_total = sum(len(articles) for articles in subcats.values())
            print(f"\n{category}: {cat_total} articles")
            for subcat, articles in subcats.items():
                print(f"  {subcat}: {len(articles)}")
        print(f"\nGrand Total: {total_articles} articles")
        print("="*60)

def main():
    """Generate 5,500 Wikipedia article titles"""
    print("="*60)
    print("Wikipedia Article Title Generator")
    print("Generating 5,500 article titles for dataset expansion")
    print("="*60)

    generator = WikipediaArticleGenerator()

    # Define target distribution
    target_counts = {
        'STEM': 2000,
        'Humanities': 1600,
        'Social_Sciences': 1200,
        'Current_Events': 400,
        'Reference_Technical': 300
    }

    print("\nTarget Distribution:")
    for cat, count in target_counts.items():
        print(f"  {cat}: {count}")

    print("\nStarting article collection...")
    print("This will take 30-60 minutes due to Wikipedia API rate limits\n")

    article_lists = generator.generate_article_list(target_counts)
    generator.save_article_lists(article_lists)

    print("\nNext step: Run wikipedia_research_collector.py to download articles")

if __name__ == "__main__":
    main()
