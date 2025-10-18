#!/usr/bin/env python3
"""
Page Length Validator for Assignment 5.2.3 Requirements

Ensures documents meet page length distribution:
- Mean: 3 pages
- Std Dev: 1.5 pages
- Majority: 1-5 pages
- Substantial: 6-10 pages
- 200+ documents: 15-30 pages
- 50+ documents: 30+ pages
"""

import numpy as np
from typing import List, Dict, Tuple
import matplotlib.pyplot as plt
from scipy import stats
import logging

logger = logging.getLogger(__name__)

class PageLengthValidator:
    """Validates page length distribution for 5.2.3 requirements"""

    # Estimation: ~300 words per page (typical academic document)
    WORDS_PER_PAGE = 300

    def __init__(self):
        pass

    def estimate_pages(self, word_count: int) -> float:
        """
        Estimate page count from word count

        Assumes ~300 words per page
        """
        return word_count / self.WORDS_PER_PAGE

    def categorize_by_length(self, documents: List[Dict]) -> Dict:
        """
        Categorize documents by page length

        Args:
            documents: List of dicts with 'word_count' field

        Returns:
            Dict with categories and counts
        """
        categories = {
            '1-5_pages': [],
            '6-10_pages': [],
            '11-14_pages': [],
            '15-30_pages': [],
            '30+_pages': []
        }

        for doc in documents:
            word_count = doc.get('word_count', 0)
            pages = self.estimate_pages(word_count)

            if pages <= 5:
                categories['1-5_pages'].append(doc)
            elif pages <= 10:
                categories['6-10_pages'].append(doc)
            elif pages <= 14:
                categories['11-14_pages'].append(doc)
            elif pages <= 30:
                categories['15-30_pages'].append(doc)
            else:
                categories['30+_pages'].append(doc)

        return categories

    def calculate_statistics(self, documents: List[Dict]) -> Dict:
        """
        Calculate page length statistics

        Returns distribution metrics
        """
        page_counts = [self.estimate_pages(d.get('word_count', 0))
                      for d in documents]

        return {
            'mean': np.mean(page_counts),
            'median': np.median(page_counts),
            'std_dev': np.std(page_counts),
            'min': np.min(page_counts),
            'max': np.max(page_counts),
            'total_documents': len(page_counts),
            'page_counts': page_counts
        }

    def validate_requirements(self, documents: List[Dict]) -> Dict:
        """
        Validate against 5.2.3 requirements

        Requirements:
        - Mean: 3 pages (target)
        - Std Dev: 1.5 pages (target)
        - Majority: 1-5 pages
        - Substantial: 6-10 pages
        - 200+ documents: 15-30 pages
        - 50+ documents: 30+ pages
        """
        categories = self.categorize_by_length(documents)
        stats_dict = self.calculate_statistics(documents)

        total = len(documents)
        count_1_5 = len(categories['1-5_pages'])
        count_6_10 = len(categories['6-10_pages'])
        count_15_30 = len(categories['15-30_pages'])
        count_30_plus = len(categories['30+_pages'])

        # Check requirements
        results = {
            'total_documents': total,

            # Mean requirement
            'mean_pages': stats_dict['mean'],
            'target_mean': 3.0,
            'mean_acceptable': 2.0 <= stats_dict['mean'] <= 4.0,

            # Std Dev requirement
            'std_dev': stats_dict['std_dev'],
            'target_std_dev': 1.5,
            'std_dev_acceptable': 1.0 <= stats_dict['std_dev'] <= 2.0,

            # Distribution requirements
            'count_1_5_pages': count_1_5,
            'percent_1_5_pages': (count_1_5 / total * 100) if total > 0 else 0,
            'majority_1_5': count_1_5 > (total / 2),

            'count_6_10_pages': count_6_10,
            'percent_6_10_pages': (count_6_10 / total * 100) if total > 0 else 0,
            'substantial_6_10': count_6_10 >= (total * 0.15),  # At least 15%

            'count_15_30_pages': count_15_30,
            'meets_15_30_requirement': count_15_30 >= 200,

            'count_30_plus_pages': count_30_plus,
            'meets_30_plus_requirement': count_30_plus >= 50,

            # Overall compliance
            'all_requirements_met': False
        }

        # Check if all requirements met
        results['all_requirements_met'] = (
            results['mean_acceptable'] and
            results['std_dev_acceptable'] and
            results['majority_1_5'] and
            results['substantial_6_10'] and
            results['meets_15_30_requirement'] and
            results['meets_30_plus_requirement']
        )

        return results

    def suggest_target_distribution(self, total_documents: int = 5500) -> Dict:
        """
        Suggest target distribution to meet 5.2.3 requirements

        Returns recommended counts for each category
        """
        # Target: Mean 3 pages, Std Dev 1.5
        # This can be achieved with a roughly normal distribution

        # Calculate target counts
        target = {
            '1-5_pages': int(total_documents * 0.60),      # 60% - majority
            '6-10_pages': int(total_documents * 0.20),     # 20% - substantial
            '11-14_pages': int(total_documents * 0.10),    # 10%
            '15-30_pages': max(200, int(total_documents * 0.08)),  # 8% but min 200
            '30+_pages': max(50, int(total_documents * 0.02))      # 2% but min 50
        }

        # Adjust to sum to exact total
        current_sum = sum(target.values())
        diff = total_documents - current_sum
        target['1-5_pages'] += diff  # Add difference to largest category

        return target

    def filter_by_page_length(self, documents: List[Dict],
                              min_pages: float = None,
                              max_pages: float = None) -> List[Dict]:
        """
        Filter documents by page length range

        Args:
            documents: List of document dicts
            min_pages: Minimum page count (inclusive)
            max_pages: Maximum page count (inclusive)
        """
        filtered = []

        for doc in documents:
            pages = self.estimate_pages(doc.get('word_count', 0))

            if min_pages is not None and pages < min_pages:
                continue
            if max_pages is not None and pages > max_pages:
                continue

            filtered.append(doc)

        return filtered

    def visualize_distribution(self, documents: List[Dict],
                              output_file: str = 'page_length_distribution.png'):
        """
        Create visualization of page length distribution
        """
        page_counts = [self.estimate_pages(d.get('word_count', 0))
                      for d in documents]

        fig, axes = plt.subplots(2, 2, figsize=(15, 10))

        # Histogram
        axes[0, 0].hist(page_counts, bins=50, edgecolor='black', alpha=0.7)
        axes[0, 0].axvline(3, color='red', linestyle='--', label='Target Mean (3 pages)')
        axes[0, 0].set_xlabel('Pages')
        axes[0, 0].set_ylabel('Frequency')
        axes[0, 0].set_title('Page Length Distribution')
        axes[0, 0].legend()

        # Box plot
        axes[0, 1].boxplot(page_counts, vert=True)
        axes[0, 1].set_ylabel('Pages')
        axes[0, 1].set_title('Page Length Box Plot')

        # Cumulative distribution
        sorted_pages = np.sort(page_counts)
        cumulative = np.arange(1, len(sorted_pages) + 1) / len(sorted_pages)
        axes[1, 0].plot(sorted_pages, cumulative)
        axes[1, 0].set_xlabel('Pages')
        axes[1, 0].set_ylabel('Cumulative Probability')
        axes[1, 0].set_title('Cumulative Distribution')
        axes[1, 0].grid(True)

        # Category breakdown
        categories = self.categorize_by_length(documents)
        cat_names = ['1-5\npages', '6-10\npages', '11-14\npages',
                     '15-30\npages', '30+\npages']
        cat_counts = [len(categories[k]) for k in categories.keys()]

        axes[1, 1].bar(cat_names, cat_counts, edgecolor='black')
        axes[1, 1].set_ylabel('Count')
        axes[1, 1].set_title('Documents by Category')
        axes[1, 1].axhline(200, color='red', linestyle='--', label='15-30 requirement')
        axes[1, 1].axhline(50, color='orange', linestyle='--', label='30+ requirement')
        axes[1, 1].legend()

        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        logger.info(f"Distribution plot saved to {output_file}")

        return output_file

def main():
    """Test page length validation"""
    print("="*60)
    print("Page Length Validator - Assignment 5.2.3")
    print("="*60)

    validator = PageLengthValidator()

    # Generate sample data matching requirements
    np.random.seed(42)

    # Create distribution: mean=3, std=1.5
    sample_sizes = {
        '1-5_pages': 3300,      # 60%
        '6-10_pages': 1100,     # 20%
        '11-14_pages': 550,     # 10%
        '15-30_pages': 440,     # 8%
        '30+_pages': 110        # 2%
    }

    documents = []

    # Generate sample documents
    for category, count in sample_sizes.items():
        if category == '1-5_pages':
            word_counts = np.random.randint(300, 1500, count)  # 1-5 pages
        elif category == '6-10_pages':
            word_counts = np.random.randint(1500, 3000, count)  # 5-10 pages
        elif category == '11-14_pages':
            word_counts = np.random.randint(3000, 4200, count)  # 10-14 pages
        elif category == '15-30_pages':
            word_counts = np.random.randint(4200, 9000, count)  # 14-30 pages
        else:  # 30+ pages
            word_counts = np.random.randint(9000, 15000, count)  # 30-50 pages

        for wc in word_counts:
            documents.append({'word_count': wc})

    # Validate
    results = validator.validate_requirements(documents)

    print("\n5.2.3 Requirements Validation:\n")
    print(f"Total Documents: {results['total_documents']}")
    print(f"\nPage Length Statistics:")
    print(f"  Mean: {results['mean_pages']:.2f} pages (target: 3.0)")
    print(f"  Std Dev: {results['std_dev']:.2f} pages (target: 1.5)")
    print(f"  Mean Acceptable: {results['mean_acceptable']}")
    print(f"  Std Dev Acceptable: {results['std_dev_acceptable']}")

    print(f"\nDistribution Requirements:")
    print(f"  1-5 pages: {results['count_1_5_pages']} ({results['percent_1_5_pages']:.1f}%)")
    print(f"    Majority requirement: {results['majority_1_5']}")

    print(f"\n  6-10 pages: {results['count_6_10_pages']} ({results['percent_6_10_pages']:.1f}%)")
    print(f"    Substantial requirement: {results['substantial_6_10']}")

    print(f"\n  15-30 pages: {results['count_15_30_pages']}")
    print(f"    Requirement (200+): {results['meets_15_30_requirement']}")

    print(f"\n  30+ pages: {results['count_30_plus_pages']}")
    print(f"    Requirement (50+): {results['meets_30_plus_requirement']}")

    print(f"\nALL REQUIREMENTS MET: {results['all_requirements_met']}")

    # Show target distribution
    print("\n\nRecommended Distribution for 5,500 Documents:")
    targets = validator.suggest_target_distribution(5500)
    for category, count in targets.items():
        print(f"  {category}: {count}")

if __name__ == "__main__":
    main()
