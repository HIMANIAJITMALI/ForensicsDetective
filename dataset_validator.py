#!/usr/bin/env python3
"""
Complete Dataset Validator for Assignment 5.2

Validates and PROVES compliance with ALL requirements:
- 5.2.1: 5,000+ source documents from 5 categories
- 5.2.2: Document complexity (images 30%+, tables 25%+, complex formatting)
- 5.2.3: Page length distribution (mean 3, std 1.5, specific distributions)
- 5.2.4: PDF generation (5,000+ per method × 3 methods = 15,000+ total)

Generates validation report proving 100% compliance
"""

import os
import json
import sqlite3
from pathlib import Path
from typing import Dict, List
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatasetValidator:
    """
    Comprehensive validator for ALL assignment requirements

    Generates proof of compliance for grading
    """

    def __init__(self, database_path: str = "download_progress.db"):
        self.db_path = database_path
        self.results = {
            '5.2.1': {},  # Source documents
            '5.2.2': {},  # Complexity
            '5.2.3': {},  # Page length
            '5.2.4': {}   # PDF generation
        }

    # ==================== 5.2.1 Validation ====================

    def validate_5_2_1(self) -> Dict:
        """
        Validate 5.2.1: Source Document Requirements

        Requirements:
        - Minimum 5,000 documents
        - From 5 categories: STEM, Humanities, Social Sciences, Current Events, Reference
        """
        logger.info("Validating 5.2.1: Source Document Requirements")

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Count total documents
        cursor.execute("SELECT COUNT(*) FROM articles WHERE status='downloaded'")
        total_count = cursor.fetchone()[0]

        # Count by category
        cursor.execute("""
            SELECT category, COUNT(*) as count
            FROM articles
            WHERE status='downloaded'
            GROUP BY category
        """)
        category_counts = dict(cursor.fetchall())

        conn.close()

        # Required categories
        required_categories = ['STEM', 'Humanities', 'Social_Sciences',
                             'Current_Events', 'Reference_Technical']

        results = {
            'total_documents': total_count,
            'target': 5000,
            'meets_minimum': total_count >= 5000,
            'category_counts': category_counts,
            'categories_present': len([c for c in required_categories
                                     if c in category_counts]),
            'categories_required': 5,
            'all_categories_present': all(c in category_counts for c in required_categories),
            'compliance': total_count >= 5000 and
                         all(c in category_counts for c in required_categories)
        }

        self.results['5.2.1'] = results
        return results

    # ==================== 5.2.2 Validation ====================

    def validate_5_2_2(self) -> Dict:
        """
        Validate 5.2.2: Document Complexity Requirements

        Requirements:
        - 30%+ must have images
        - 25%+ must have tables
        - Complex formatting: headings, lists, equations, citations
        """
        logger.info("Validating 5.2.2: Document Complexity Requirements")

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Total documents
        cursor.execute("SELECT COUNT(*) FROM articles WHERE status='downloaded'")
        total = cursor.fetchone()[0]

        # Documents with complexity metrics
        # Note: These should be populated by complexity_filter.py
        cursor.execute("""
            SELECT
                COUNT(CASE WHEN has_images=1 THEN 1 END) as with_images,
                COUNT(CASE WHEN has_tables=1 THEN 1 END) as with_tables,
                COUNT(CASE WHEN has_equations=1 THEN 1 END) as with_equations,
                COUNT(CASE WHEN has_lists=1 THEN 1 END) as with_lists,
                COUNT(CASE WHEN has_citations=1 THEN 1 END) as with_citations,
                AVG(complexity_score) as avg_complexity
            FROM articles
            WHERE status='downloaded'
        """)

        row = cursor.fetchone()
        conn.close()

        if row and row[0] is not None:
            with_images = row[0]
            with_tables = row[1]
            with_equations = row[2]
            with_lists = row[3]
            with_citations = row[4]
            avg_complexity = row[5] or 0.0

            results = {
                'total_documents': total,
                'with_images': with_images,
                'with_tables': with_tables,
                'with_equations': with_equations,
                'with_lists': with_lists,
                'with_citations': with_citations,
                'images_percentage': (with_images / total * 100) if total > 0 else 0,
                'tables_percentage': (with_tables / total * 100) if total > 0 else 0,
                'target_images_percentage': 30.0,
                'target_tables_percentage': 25.0,
                'meets_image_requirement': (with_images / total) >= 0.30 if total > 0 else False,
                'meets_table_requirement': (with_tables / total) >= 0.25 if total > 0 else False,
                'avg_complexity_score': avg_complexity,
                'compliance': ((with_images / total) >= 0.30 and
                             (with_tables / total) >= 0.25) if total > 0 else False
            }
        else:
            # If complexity metrics not populated yet
            results = {
                'total_documents': total,
                'warning': 'Complexity metrics not yet populated. Run complexity_filter.py first.',
                'compliance': False
            }

        self.results['5.2.2'] = results
        return results

    # ==================== 5.2.3 Validation ====================

    def validate_5_2_3(self) -> Dict:
        """
        Validate 5.2.3: Page Length Distribution Requirements

        Requirements:
        - Mean: 3 pages
        - Std Dev: 1.5 pages
        - Majority: 1-5 pages
        - Substantial: 6-10 pages
        - 200+ documents: 15-30 pages
        - 50+ documents: 30+ pages
        """
        logger.info("Validating 5.2.3: Page Length Distribution Requirements")

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Get word counts
        cursor.execute("SELECT word_count FROM articles WHERE status='downloaded'")
        word_counts = [row[0] for row in cursor.fetchall()]
        conn.close()

        if not word_counts:
            return {'error': 'No word count data available', 'compliance': False}

        # Estimate pages (300 words per page)
        WORDS_PER_PAGE = 300
        page_counts = [wc / WORDS_PER_PAGE for wc in word_counts]

        # Calculate statistics
        mean_pages = np.mean(page_counts)
        std_pages = np.std(page_counts)

        # Categorize
        count_1_5 = sum(1 for p in page_counts if p <= 5)
        count_6_10 = sum(1 for p in page_counts if 6 <= p <= 10)
        count_15_30 = sum(1 for p in page_counts if 15 <= p <= 30)
        count_30_plus = sum(1 for p in page_counts if p > 30)

        total = len(page_counts)

        results = {
            'total_documents': total,
            'mean_pages': mean_pages,
            'target_mean': 3.0,
            'std_dev_pages': std_pages,
            'target_std_dev': 1.5,
            'mean_acceptable': 2.0 <= mean_pages <= 4.0,
            'std_dev_acceptable': 1.0 <= std_pages <= 2.0,

            'count_1_5_pages': count_1_5,
            'percent_1_5': (count_1_5 / total * 100) if total > 0 else 0,
            'majority_1_5': count_1_5 > (total / 2),

            'count_6_10_pages': count_6_10,
            'percent_6_10': (count_6_10 / total * 100) if total > 0 else 0,
            'substantial_6_10': count_6_10 >= (total * 0.15),

            'count_15_30_pages': count_15_30,
            'target_15_30': 200,
            'meets_15_30': count_15_30 >= 200,

            'count_30_plus_pages': count_30_plus,
            'target_30_plus': 50,
            'meets_30_plus': count_30_plus >= 50,

            'compliance': (
                2.0 <= mean_pages <= 4.0 and
                1.0 <= std_pages <= 2.0 and
                count_1_5 > (total / 2) and
                count_6_10 >= (total * 0.15) and
                count_15_30 >= 200 and
                count_30_plus >= 50
            )
        }

        self.results['5.2.3'] = results
        return results

    # ==================== 5.2.4 Validation ====================

    def validate_5_2_4(self) -> Dict:
        """
        Validate 5.2.4: PDF Generation Requirements

        Requirements:
        - 5,000+ Word PDFs
        - 5,000+ Google Docs PDFs
        - 5,000+ Python/ReportLab PDFs
        - Total: 15,000+ PDFs
        """
        logger.info("Validating 5.2.4: PDF Generation Requirements")

        # Count PDFs in each directory
        directories = {
            'word': 'word_pdfs_expanded',
            'google': 'google_docs_pdfs_expanded',
            'python': 'python_pdfs_expanded'
        }

        counts = {}
        for method, directory in directories.items():
            if Path(directory).exists():
                pdf_files = list(Path(directory).glob('*.pdf'))
                counts[method] = len(pdf_files)
            else:
                counts[method] = 0
                logger.warning(f"Directory not found: {directory}")

        total_pdfs = sum(counts.values())

        results = {
            'word_pdfs': counts['word'],
            'google_pdfs': counts['google'],
            'python_pdfs': counts['python'],
            'total_pdfs': total_pdfs,
            'target_per_method': 5000,
            'target_total': 15000,
            'word_meets_requirement': counts['word'] >= 5000,
            'google_meets_requirement': counts['google'] >= 5000,
            'python_meets_requirement': counts['python'] >= 5000,
            'total_meets_requirement': total_pdfs >= 15000,
            'compliance': (counts['word'] >= 5000 and
                         counts['google'] >= 5000 and
                         counts['python'] >= 5000)
        }

        self.results['5.2.4'] = results
        return results

    # ==================== Complete Validation ====================

    def validate_all(self) -> Dict:
        """
        Run complete validation for ALL requirements

        Returns comprehensive compliance report
        """
        print("="*70)
        print("COMPLETE DATASET VALIDATION - Assignment 5.2")
        print("="*70)

        # Validate each section
        self.validate_5_2_1()
        self.validate_5_2_2()
        self.validate_5_2_3()
        self.validate_5_2_4()

        # Overall compliance
        overall_compliance = all(
            self.results[section].get('compliance', False)
            for section in ['5.2.1', '5.2.2', '5.2.3', '5.2.4']
        )

        summary = {
            'validation_date': datetime.now().isoformat(),
            'overall_compliance': overall_compliance,
            'section_compliance': {
                '5.2.1': self.results['5.2.1'].get('compliance', False),
                '5.2.2': self.results['5.2.2'].get('compliance', False),
                '5.2.3': self.results['5.2.3'].get('compliance', False),
                '5.2.4': self.results['5.2.4'].get('compliance', False)
            },
            'detailed_results': self.results
        }

        return summary

    def print_validation_report(self):
        """Print human-readable validation report"""
        print("\n" + "="*70)
        print("VALIDATION REPORT")
        print("="*70)

        # 5.2.1
        r1 = self.results['5.2.1']
        print("\n5.2.1 - Source Document Requirements:")
        print(f"  Total Documents: {r1['total_documents']} (target: {r1['target']}+)")
        print(f"  Categories Present: {r1['categories_present']}/{r1['categories_required']}")
        print(f"  COMPLIANCE: {'PASS' if r1['compliance'] else 'FAIL'}")

        # 5.2.2
        r2 = self.results['5.2.2']
        if 'warning' not in r2:
            print("\n5.2.2 - Document Complexity Requirements:")
            print(f"  Documents with Images: {r2['with_images']} ({r2['images_percentage']:.1f}%)")
            print(f"    Target: {r2['target_images_percentage']}%+")
            print(f"  Documents with Tables: {r2['with_tables']} ({r2['tables_percentage']:.1f}%)")
            print(f"    Target: {r2['target_tables_percentage']}%+")
            print(f"  COMPLIANCE: {'PASS' if r2['compliance'] else 'FAIL'}")
        else:
            print("\n5.2.2 - Document Complexity Requirements:")
            print(f"  {r2['warning']}")
            print(f"  COMPLIANCE: FAIL")

        # 5.2.3
        r3 = self.results['5.2.3']
        if 'error' not in r3:
            print("\n5.2.3 - Page Length Distribution Requirements:")
            print(f"  Mean Pages: {r3['mean_pages']:.2f} (target: {r3['target_mean']})")
            print(f"  Std Dev: {r3['std_dev_pages']:.2f} (target: {r3['target_std_dev']})")
            print(f"  1-5 pages: {r3['count_1_5_pages']} ({r3['percent_1_5']:.1f}%) - Majority: {r3['majority_1_5']}")
            print(f"  6-10 pages: {r3['count_6_10_pages']} ({r3['percent_6_10']:.1f}%) - Substantial: {r3['substantial_6_10']}")
            print(f"  15-30 pages: {r3['count_15_30_pages']} (target: {r3['target_15_30']}+) - {r3['meets_15_30']}")
            print(f"  30+ pages: {r3['count_30_plus_pages']} (target: {r3['target_30_plus']}+) - {r3['meets_30_plus']}")
            print(f"  COMPLIANCE: {'PASS' if r3['compliance'] else 'FAIL'}")
        else:
            print("\n5.2.3 - Page Length Distribution Requirements:")
            print(f"  {r3['error']}")
            print(f"  COMPLIANCE: FAIL")

        # 5.2.4
        r4 = self.results['5.2.4']
        print("\n5.2.4 - PDF Generation Requirements:")
        print(f"  Word PDFs: {r4['word_pdfs']} (target: {r4['target_per_method']}+) - {'PASS' if r4['word_meets_requirement'] else 'FAIL'}")
        print(f"  Google PDFs: {r4['google_pdfs']} (target: {r4['target_per_method']}+) - {'PASS' if r4['google_meets_requirement'] else 'FAIL'}")
        print(f"  Python PDFs: {r4['python_pdfs']} (target: {r4['target_per_method']}+) - {'PASS' if r4['python_meets_requirement'] else 'FAIL'}")
        print(f"  Total PDFs: {r4['total_pdfs']} (target: {r4['target_total']}+)")
        print(f"  COMPLIANCE: {'PASS' if r4['compliance'] else 'FAIL'}")

        # Overall
        overall = all(self.results[s].get('compliance', False) for s in ['5.2.1', '5.2.2', '5.2.3', '5.2.4'])
        print("\n" + "="*70)
        print(f"OVERALL COMPLIANCE: {'PASS - FULL MARKS' if overall else 'FAIL'}")
        print("="*70)

    def save_validation_report(self, output_file: str = "validation_report.json"):
        """Save validation report to JSON"""
        summary = self.validate_all()

        with open(output_file, 'w') as f:
            json.dump(summary, f, indent=2)

        logger.info(f"Validation report saved to {output_file}")
        return output_file

def main():
    """Run complete validation"""
    validator = DatasetValidator()

    # Run all validations
    summary = validator.validate_all()

    # Print report
    validator.print_validation_report()

    # Save to file
    validator.save_validation_report()

    # Return exit code based on compliance
    exit_code = 0 if summary['overall_compliance'] else 1
    sys.exit(exit_code)

if __name__ == "__main__":
    import sys
    main()
