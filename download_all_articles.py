#!/usr/bin/env python3
"""
Download All Wikipedia Articles
Downloads all articles from topic_lists_5500.json with complexity analysis
"""

import json
import logging
from wikipedia_research_collector import WikipediaCollector
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    print("="*70)
    print("WIKIPEDIA ARTICLE DOWNLOADER")
    print("="*70)

    # Load article lists
    with open('topic_lists_5500.json', 'r') as f:
        article_lists = json.load(f)

    # Count total articles
    total_articles = 0
    article_queue = []

    for main_category, subcategories in article_lists.items():
        for subcategory, articles in subcategories.items():
            total_articles += len(articles)
            for article_title in articles:
                article_queue.append((article_title, main_category, subcategory))

    print(f"\nTotal articles to download: {total_articles:,}")
    print(f"\nEstimated time:")
    print(f"  At 0.5 seconds per article: {total_articles * 0.5 / 3600:.1f} hours")
    print(f"  At 1.0 seconds per article: {total_articles * 1.0 / 3600:.1f} hours")

    # Initialize collector
    collector = WikipediaCollector(db_path="download_progress.db")

    # Check how many already downloaded
    existing = collector.get_download_statistics()
    print(f"\nAlready downloaded: {existing['downloaded']} articles")
    print(f"Remaining: {total_articles - existing['downloaded']} articles\n")

    # Download in batches of 100 for progress tracking
    batch_size = 100
    downloaded_count = 0

    print("Starting download...")
    print("-" * 70)

    for i in range(0, len(article_queue), batch_size):
        batch = article_queue[i:i+batch_size]
        batch_num = (i // batch_size) + 1
        total_batches = (len(article_queue) + batch_size - 1) // batch_size

        print(f"\nBatch {batch_num}/{total_batches} ({len(batch)} articles)")

        stats = collector.download_batch(batch, max_workers=3)

        downloaded_count += stats['downloaded']

        print(f"Batch complete: {stats['downloaded']} downloaded, "
              f"{stats['failed']} failed, {stats['skipped']} skipped")

        overall = collector.get_download_statistics()
        print(f"Overall progress: {overall['downloaded']}/{total_articles} "
              f"({overall['downloaded']/total_articles*100:.1f}%)")

    # Final statistics
    print("\n" + "="*70)
    print("DOWNLOAD COMPLETE")
    print("="*70)

    final_stats = collector.get_download_statistics()
    print(f"\nFinal Statistics:")
    print(f"  Total articles in database: {final_stats['total']}")
    print(f"  Successfully downloaded: {final_stats['downloaded']}")
    print(f"  Average quality score: {final_stats['avg_quality']:.2f}")
    print(f"  Total words: {final_stats['total_words']:,}")
    print("\nNext step: Run dataset_validator.py to verify 5.2.1-5.2.4 compliance")

if __name__ == "__main__":
    main()
