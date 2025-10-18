#!/usr/bin/env python3
"""
Article List Expander - Quickly expand to 5,500+ articles
Uses Wikipedia "List of" pages to supplement curated articles
"""

import json
import wikipediaapi
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ArticleExpander:
    """Expand article lists using Wikipedia List pages"""

    def __init__(self):
        self.wiki = wikipediaapi.Wikipedia(
            language='en',
            extract_format=wikipediaapi.ExtractFormat.WIKI,
            user_agent='ForensicsDetective/1.0'
        )

        # "List of" pages that contain many article links
        self.list_pages = {
            'STEM': {
                'mathematics': [
                    'List_of_mathematicians',
                    'List_of_mathematics_articles',
                    'List_of_mathematical_shapes',
                    'List_of_theorems'
                ],
                'physics': [
                    'List_of_physicists',
                    'List_of_physics_concepts',
                    'List_of_particles',
                    'List_of_physics_journals'
                ],
                'computer_science': [
                    'List_of_computer_scientists',
                    'List_of_programming_languages',
                    'List_of_algorithms',
                    'List_of_data_structures'
                ],
                'engineering': [
                    'List_of_engineers',
                    'List_of_engineering_branches',
                    'List_of_inventions'
                ],
                'biology': [
                    'List_of_biologists',
                    'List_of_life_sciences',
                    'List_of_animals',
                    'List_of_plants'
                ],
                'chemistry': [
                    'List_of_chemists',
                    'List_of_chemical_elements',
                    'List_of_organic_compounds'
                ],
                'earth_science': [
                    'List_of_geologists',
                    'List_of_minerals',
                    'List_of_mountains'
                ]
            },
            'Humanities': {
                'history': [
                    'List_of_historians',
                    'List_of_wars',
                    'List_of_battles',
                    'List_of_empires'
                ],
                'literature': [
                    'List_of_writers',
                    'List_of_poets',
                    'List_of_novelists',
                    'List_of_books'
                ],
                'philosophy': [
                    'List_of_philosophers',
                    'List_of_philosophies',
                    'List_of_philosophical_concepts'
                ],
                'arts': [
                    'List_of_painters',
                    'List_of_composers',
                    'List_of_musicians',
                    'List_of_architects'
                ],
                'religion': [
                    'List_of_religions_and_spiritual_traditions',
                    'List_of_religious_leaders',
                    'List_of_religious_texts'
                ]
            },
            'Social_Sciences': {
                'psychology': [
                    'List_of_psychologists',
                    'List_of_psychological_schools',
                    'List_of_cognitive_biases'
                ],
                'sociology': [
                    'List_of_sociologists',
                    'List_of_social_movements'
                ],
                'economics': [
                    'List_of_economists',
                    'List_of_economic_systems'
                ],
                'political_science': [
                    'List_of_political_scientists',
                    'List_of_political_ideologies',
                    'List_of_countries'
                ],
                'anthropology': [
                    'List_of_anthropologists',
                    'List_of_archaeological_sites'
                ]
            },
            'Current_Events': {
                'technology': [
                    'List_of_companies',
                    'List_of_social_networking_services',
                    'List_of_tech_companies'
                ],
                '21st_century': [
                    'List_of_21st-century_events',
                    'List_of_political_leaders'
                ],
                'contemporary_culture': [
                    'List_of_films',
                    'List_of_television_series',
                    'List_of_video_games'
                ]
            },
            'Reference_Technical': {
                'how_to_guides': [
                    'List_of_academic_databases_and_search_engines',
                    'List_of_style_guides'
                ],
                'technical_processes': [
                    'List_of_software_development_philosophies',
                    'List_of_software_engineering_topics'
                ],
                'standards_methods': [
                    'List_of_ISO_standards',
                    'List_of_network_protocols'
                ]
            }
        }

    def get_links_from_list_page(self, list_page_title: str, max_links: int = 200) -> list:
        """Extract article links from a Wikipedia list page"""
        try:
            page = self.wiki.page(list_page_title)

            if not page.exists():
                logger.warning(f"List page does not exist: {list_page_title}")
                return []

            # Get all links from the page
            links = list(page.links.keys())

            # Filter out meta pages and keep only article namespace
            filtered_links = []
            for link in links:
                # Skip Wikipedia meta pages
                if link.startswith('Wikipedia:') or link.startswith('Help:') or \
                   link.startswith('Category:') or link.startswith('Template:') or \
                   link.startswith('Portal:') or link.startswith('File:'):
                    continue
                # Skip list pages themselves
                if link.startswith('List of'):
                    continue

                filtered_links.append(link)

            logger.info(f"Got {len(filtered_links)} articles from {list_page_title}")
            return filtered_links[:max_links]

        except Exception as e:
            logger.error(f"Error getting links from {list_page_title}: {e}")
            return []

    def expand_article_lists(self, existing_lists: dict, targets: dict) -> dict:
        """
        Expand existing article lists to meet target counts

        Args:
            existing_lists: Current article lists by category
            targets: Target counts for each main category

        Returns:
            Expanded article lists
        """
        expanded = existing_lists.copy()

        for main_cat, target_count in targets.items():
            logger.info(f"\nExpanding {main_cat} to {target_count} articles")

            # Calculate current count
            current_count = sum(len(articles) for articles in expanded[main_cat].values())
            needed = target_count - current_count

            if needed <= 0:
                logger.info(f"  Already have enough articles ({current_count})")
                continue

            logger.info(f"  Current: {current_count}, Need: {needed} more")

            # Get subcategories
            subcats = list(expanded[main_cat].keys())
            articles_per_subcat = needed // len(subcats) + 1

            # Expand each subcategory
            for subcat in subcats:
                if subcat not in self.list_pages.get(main_cat, {}):
                    continue

                list_pages = self.list_pages[main_cat][subcat]
                new_articles = set(expanded[main_cat][subcat])

                for list_page in list_pages:
                    if len(new_articles) >= (len(expanded[main_cat][subcat]) + articles_per_subcat):
                        break

                    links = self.get_links_from_list_page(list_page, max_links=300)
                    new_articles.update(links)
                    time.sleep(0.2)  # Rate limiting

                expanded[main_cat][subcat] = list(new_articles)
                logger.info(f"    {subcat}: {len(expanded[main_cat][subcat])} articles")

        return expanded

def main():
    print("="*60)
    print("Article List Expander")
    print("Expanding to 5,500+ articles")
    print("="*60)

    # Load existing curated lists
    with open('topic_lists_5500.json', 'r') as f:
        existing_lists = json.load(f)

    # Print current status
    print("\nCurrent article counts:")
    total = 0
    for category, subcats in existing_lists.items():
        cat_total = sum(len(articles) for articles in subcats.values())
        total += cat_total
        print(f"  {category}: {cat_total}")
    print(f"Total: {total}")

    # Target distribution
    targets = {
        'STEM': 2000,
        'Humanities': 1600,
        'Social_Sciences': 1200,
        'Current_Events': 400,
        'Reference_Technical': 300
    }

    print(f"\nTarget: {sum(targets.values())} articles")
    print(f"Need: {sum(targets.values()) - total} more articles\n")

    # Expand lists
    expander = ArticleExpander()
    expanded_lists = expander.expand_article_lists(existing_lists, targets)

    # Save expanded lists
    with open('topic_lists_5500.json', 'w') as f:
        json.dump(expanded_lists, f, indent=2)

    # Print final status
    print("\n" + "="*60)
    print("Final article counts:")
    final_total = 0
    for category, subcats in expanded_lists.items():
        cat_total = sum(len(articles) for articles in subcats.values())
        final_total += cat_total
        print(f"  {category}: {cat_total}")
    print(f"\nFinal Total: {final_total} articles")
    print("="*60)

    print("\nNext step: Run wikipedia_research_collector.py to download articles")

if __name__ == "__main__":
    main()
