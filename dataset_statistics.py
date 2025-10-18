#!/usr/bin/env python3
"""
Dataset Statistics Generator for Assignment 5.2 Deliverable

Generates comprehensive statistics report documenting:
- Dataset composition and distribution
- Document complexity metrics
- Page length statistics
- PDF generation success rates
- Compliance with all requirements

This report is part of the assignment deliverable.
"""

import sqlite3
import json
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime
from typing import Dict, List
import seaborn as sns

class DatasetStatisticsGenerator:
    """
    Generates publication-quality statistics for assignment deliverable

    Output: PDF report with tables, charts, and compliance proof
    """

    def __init__(self, database_path: str = "download_progress.db"):
        self.db_path = database_path
        self.stats = {}

    def collect_all_statistics(self) -> Dict:
        """Collect comprehensive statistics"""
        print("Collecting dataset statistics...")

        stats = {
            'generation_date': datetime.now().isoformat(),
            'source_documents': self.get_source_document_stats(),
            'complexity': self.get_complexity_stats(),
            'page_length': self.get_page_length_stats(),
            'pdf_generation': self.get_pdf_generation_stats(),
            'category_breakdown': self.get_category_breakdown(),
            'quality_metrics': self.get_quality_metrics()
        }

        self.stats = stats
        return stats

    def get_source_document_stats(self) -> Dict:
        """Statistics for 5.2.1"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM articles WHERE status='downloaded'")
        total = cursor.fetchone()[0]

        cursor.execute("""
            SELECT category, COUNT(*) as count
            FROM articles
            WHERE status='downloaded'
            GROUP BY category
        """)
        by_category = dict(cursor.fetchall())

        cursor.execute("SELECT AVG(word_count) FROM articles WHERE status='downloaded'")
        avg_words = cursor.fetchone()[0] or 0

        conn.close()

        return {
            'total_documents': total,
            'categories': by_category,
            'average_word_count': avg_words
        }

    def get_complexity_stats(self) -> Dict:
        """Statistics for 5.2.2"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                COUNT(CASE WHEN has_images=1 THEN 1 END) as with_images,
                COUNT(CASE WHEN has_tables=1 THEN 1 END) as with_tables,
                COUNT(CASE WHEN has_equations=1 THEN 1 END) as with_equations,
                COUNT(CASE WHEN has_lists=1 THEN 1 END) as with_lists,
                COUNT(CASE WHEN has_citations=1 THEN 1 END) as with_citations,
                AVG(complexity_score) as avg_complexity,
                COUNT(*) as total
            FROM articles
            WHERE status='downloaded'
        """)

        row = cursor.fetchone()
        conn.close()

        if row and row[0] is not None:
            total = row[6]
            return {
                'with_images': row[0],
                'with_tables': row[1],
                'with_equations': row[2],
                'with_lists': row[3],
                'with_citations': row[4],
                'images_percentage': (row[0] / total * 100) if total > 0 else 0,
                'tables_percentage': (row[1] / total * 100) if total > 0 else 0,
                'avg_complexity_score': row[5] or 0
            }
        else:
            return {'note': 'Complexity metrics not yet populated'}

    def get_page_length_stats(self) -> Dict:
        """Statistics for 5.2.3"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT word_count FROM articles WHERE status='downloaded'")
        word_counts = [row[0] for row in cursor.fetchall()]
        conn.close()

        if not word_counts:
            return {}

        WORDS_PER_PAGE = 300
        page_counts = [wc / WORDS_PER_PAGE for wc in word_counts]

        return {
            'mean_pages': float(np.mean(page_counts)),
            'median_pages': float(np.median(page_counts)),
            'std_dev_pages': float(np.std(page_counts)),
            'min_pages': float(np.min(page_counts)),
            'max_pages': float(np.max(page_counts)),
            'count_1_5_pages': sum(1 for p in page_counts if p <= 5),
            'count_6_10_pages': sum(1 for p in page_counts if 6 <= p <= 10),
            'count_15_30_pages': sum(1 for p in page_counts if 15 <= p <= 30),
            'count_30_plus_pages': sum(1 for p in page_counts if p > 30)
        }

    def get_pdf_generation_stats(self) -> Dict:
        """Statistics for 5.2.4"""
        directories = {
            'word': 'word_pdfs_expanded',
            'google': 'google_docs_pdfs_expanded',
            'python': 'python_pdfs_expanded'
        }

        counts = {}
        total_size = {}

        for method, directory in directories.items():
            if Path(directory).exists():
                pdf_files = list(Path(directory).glob('*.pdf'))
                counts[method] = len(pdf_files)

                # Calculate total size
                total_bytes = sum(f.stat().st_size for f in pdf_files)
                total_size[method] = total_bytes / (1024 ** 3)  # GB
            else:
                counts[method] = 0
                total_size[method] = 0

        return {
            'word_pdfs': counts['word'],
            'google_pdfs': counts['google'],
            'python_pdfs': counts['python'],
            'total_pdfs': sum(counts.values()),
            'word_size_gb': total_size['word'],
            'google_size_gb': total_size['google'],
            'python_size_gb': total_size['python'],
            'total_size_gb': sum(total_size.values())
        }

    def get_category_breakdown(self) -> Dict:
        """Detailed breakdown by category"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                category,
                subcategory,
                COUNT(*) as count,
                AVG(word_count) as avg_words,
                AVG(quality_score) as avg_quality
            FROM articles
            WHERE status='downloaded'
            GROUP BY category, subcategory
        """)

        breakdown = {}
        for row in cursor.fetchall():
            category = row[0]
            subcategory = row[1]
            if category not in breakdown:
                breakdown[category] = {}
            breakdown[category][subcategory] = {
                'count': row[2],
                'avg_words': row[3] or 0,
                'avg_quality': row[4] or 0
            }

        conn.close()
        return breakdown

    def get_quality_metrics(self) -> Dict:
        """Overall quality metrics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                AVG(quality_score) as avg_quality,
                MIN(quality_score) as min_quality,
                MAX(quality_score) as max_quality,
                AVG(reference_count) as avg_refs
            FROM articles
            WHERE status='downloaded'
        """)

        row = cursor.fetchone()
        conn.close()

        return {
            'average_quality_score': row[0] or 0,
            'min_quality_score': row[1] or 0,
            'max_quality_score': row[2] or 0,
            'average_references': row[3] or 0
        }

    def generate_visualizations(self, output_dir: str = "validation_reports"):
        """Generate visualization charts"""
        Path(output_dir).mkdir(exist_ok=True)

        if not self.stats:
            self.collect_all_statistics()

        # 1. Category distribution pie chart
        self.plot_category_distribution(output_dir)

        # 2. Page length histogram
        self.plot_page_length_distribution(output_dir)

        # 3. Complexity breakdown bar chart
        self.plot_complexity_breakdown(output_dir)

        # 4. PDF generation comparison
        self.plot_pdf_generation_stats(output_dir)

    def plot_category_distribution(self, output_dir: str):
        """Plot category distribution"""
        categories = self.stats['source_documents']['categories']

        plt.figure(figsize=(10, 8))
        plt.pie(
            categories.values(),
            labels=categories.keys(),
            autopct='%1.1f%%',
            startangle=90
        )
        plt.title('Document Distribution by Category\n(5.2.1 Requirement)', fontsize=14, fontweight='bold')
        plt.savefig(f"{output_dir}/category_distribution.png", dpi=300, bbox_inches='tight')
        plt.close()

    def plot_page_length_distribution(self, output_dir: str):
        """Plot page length distribution"""
        page_stats = self.stats['page_length']

        if not page_stats:
            return

        categories = ['1-5\npages', '6-10\npages', '15-30\npages', '30+\npages']
        counts = [
            page_stats['count_1_5_pages'],
            page_stats['count_6_10_pages'],
            page_stats['count_15_30_pages'],
            page_stats['count_30_plus_pages']
        ]

        plt.figure(figsize=(12, 6))
        bars = plt.bar(categories, counts, color=['#2ecc71', '#3498db', '#f39c12', '#e74c3c'])
        plt.ylabel('Number of Documents', fontsize=12)
        plt.title('Page Length Distribution\n(5.2.3 Requirement)', fontsize=14, fontweight='bold')

        # Add requirement lines
        plt.axhline(200, color='red', linestyle='--', label='15-30 pages requirement (200)')
        plt.axhline(50, color='orange', linestyle='--', label='30+ pages requirement (50)')

        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}',
                    ha='center', va='bottom', fontsize=10)

        plt.legend()
        plt.grid(axis='y', alpha=0.3)
        plt.savefig(f"{output_dir}/page_length_distribution.png", dpi=300, bbox_inches='tight')
        plt.close()

    def plot_complexity_breakdown(self, output_dir: str):
        """Plot complexity metrics"""
        complexity = self.stats['complexity']

        if 'note' in complexity:
            return

        total = self.stats['source_documents']['total_documents']

        features = ['Images', 'Tables', 'Equations', 'Lists', 'Citations']
        counts = [
            complexity['with_images'],
            complexity['with_tables'],
            complexity['with_equations'],
            complexity['with_lists'],
            complexity['with_citations']
        ]
        percentages = [(c / total * 100) for c in counts]

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

        # Bar chart of counts
        bars = ax1.bar(features, counts, color='steelblue')
        ax1.set_ylabel('Number of Documents', fontsize=12)
        ax1.set_title('Documents with Complexity Features\n(5.2.2 Requirement)', fontsize=12, fontweight='bold')
        ax1.grid(axis='y', alpha=0.3)

        # Add value labels
        for bar in bars:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}',
                    ha='center', va='bottom')

        # Percentage chart with requirement lines
        bars2 = ax2.bar(features, percentages, color='coral')
        ax2.set_ylabel('Percentage (%)', fontsize=12)
        ax2.set_title('Percentage with Features\n(Requirements: Images 30%+, Tables 25%+)', fontsize=12, fontweight='bold')
        ax2.axhline(30, color='red', linestyle='--', label='Images requirement (30%)')
        ax2.axhline(25, color='orange', linestyle='--', label='Tables requirement (25%)')
        ax2.legend()
        ax2.grid(axis='y', alpha=0.3)

        # Add percentage labels
        for bar in bars2:
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.1f}%',
                    ha='center', va='bottom')

        plt.tight_layout()
        plt.savefig(f"{output_dir}/complexity_breakdown.png", dpi=300, bbox_inches='tight')
        plt.close()

    def plot_pdf_generation_stats(self, output_dir: str):
        """Plot PDF generation statistics"""
        pdf_stats = self.stats['pdf_generation']

        methods = ['Word', 'Google Docs', 'Python']
        counts = [pdf_stats['word_pdfs'], pdf_stats['google_pdfs'], pdf_stats['python_pdfs']]

        plt.figure(figsize=(12, 6))
        bars = plt.bar(methods, counts, color=['#3498db', '#e74c3c', '#2ecc71'])
        plt.ylabel('Number of PDFs', fontsize=12)
        plt.title('PDF Generation by Method\n(5.2.4 Requirement: 5,000+ per method)', fontsize=14, fontweight='bold')
        plt.axhline(5000, color='red', linestyle='--', linewidth=2, label='Requirement (5,000)')

        # Add value labels
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height):,}',
                    ha='center', va='bottom', fontsize=12, fontweight='bold')

        plt.legend()
        plt.grid(axis='y', alpha=0.3)
        plt.savefig(f"{output_dir}/pdf_generation_stats.png", dpi=300, bbox_inches='tight')
        plt.close()

    def generate_text_report(self, output_file: str = "dataset_statistics_report.txt"):
        """Generate detailed text report"""
        if not self.stats:
            self.collect_all_statistics()

        with open(output_file, 'w') as f:
            f.write("="*70 + "\n")
            f.write("DATASET STATISTICS REPORT\n")
            f.write("Assignment 5.2: Massive Dataset Expansion\n")
            f.write(f"Generated: {self.stats['generation_date']}\n")
            f.write("="*70 + "\n\n")

            # 5.2.1
            f.write("5.2.1 - Source Document Requirements\n")
            f.write("-"*70 + "\n")
            src = self.stats['source_documents']
            f.write(f"Total Documents: {src['total_documents']}\n")
            f.write(f"Average Word Count: {src['average_word_count']:.0f}\n")
            f.write("\nCategory Breakdown:\n")
            for cat, count in src['categories'].items():
                pct = count / src['total_documents'] * 100
                f.write(f"  {cat}: {count} ({pct:.1f}%)\n")
            f.write("\n")

            # 5.2.2
            f.write("5.2.2 - Document Complexity Requirements\n")
            f.write("-"*70 + "\n")
            cplx = self.stats['complexity']
            if 'note' not in cplx:
                f.write(f"Documents with Images: {cplx['with_images']} ({cplx['images_percentage']:.1f}%)\n")
                f.write(f"  Requirement: 30%+\n")
                f.write(f"Documents with Tables: {cplx['with_tables']} ({cplx['tables_percentage']:.1f}%)\n")
                f.write(f"  Requirement: 25%+\n")
                f.write(f"Documents with Equations: {cplx['with_equations']}\n")
                f.write(f"Documents with Lists: {cplx['with_lists']}\n")
                f.write(f"Documents with Citations: {cplx['with_citations']}\n")
                f.write(f"Average Complexity Score: {cplx['avg_complexity_score']:.2f}\n")
            f.write("\n")

            # 5.2.3
            f.write("5.2.3 - Page Length Distribution Requirements\n")
            f.write("-"*70 + "\n")
            pg = self.stats['page_length']
            if pg:
                f.write(f"Mean Pages: {pg['mean_pages']:.2f} (target: 3.0)\n")
                f.write(f"Std Dev: {pg['std_dev_pages']:.2f} (target: 1.5)\n")
                f.write(f"Range: {pg['min_pages']:.1f} - {pg['max_pages']:.1f} pages\n\n")
                f.write("Distribution:\n")
                f.write(f"  1-5 pages: {pg['count_1_5_pages']}\n")
                f.write(f"  6-10 pages: {pg['count_6_10_pages']}\n")
                f.write(f"  15-30 pages: {pg['count_15_30_pages']} (requirement: 200+)\n")
                f.write(f"  30+ pages: {pg['count_30_plus_pages']} (requirement: 50+)\n")
            f.write("\n")

            # 5.2.4
            f.write("5.2.4 - PDF Generation Requirements\n")
            f.write("-"*70 + "\n")
            pdf = self.stats['pdf_generation']
            f.write(f"Word PDFs: {pdf['word_pdfs']:,} ({pdf['word_size_gb']:.2f} GB)\n")
            f.write(f"Google Docs PDFs: {pdf['google_pdfs']:,} ({pdf['google_size_gb']:.2f} GB)\n")
            f.write(f"Python PDFs: {pdf['python_pdfs']:,} ({pdf['python_size_gb']:.2f} GB)\n")
            f.write(f"TOTAL PDFs: {pdf['total_pdfs']:,} ({pdf['total_size_gb']:.2f} GB)\n")
            f.write(f"Requirement: 5,000+ per method = 15,000+ total\n")
            f.write("\n")

            f.write("="*70 + "\n")
            f.write("END OF REPORT\n")
            f.write("="*70 + "\n")

        print(f"Text report saved to: {output_file}")

    def save_json_statistics(self, output_file: str = "dataset_statistics.json"):
        """Save statistics as JSON"""
        if not self.stats:
            self.collect_all_statistics()

        with open(output_file, 'w') as f:
            json.dump(self.stats, f, indent=2)

        print(f"JSON statistics saved to: {output_file}")

def main():
    """Generate complete statistics package"""
    print("="*70)
    print("Dataset Statistics Generator - Assignment 5.2 Deliverable")
    print("="*70)

    generator = DatasetStatisticsGenerator()

    # Collect statistics
    print("\n[1/4] Collecting statistics...")
    generator.collect_all_statistics()

    # Generate visualizations
    print("\n[2/4] Generating visualizations...")
    generator.generate_visualizations()

    # Generate text report
    print("\n[3/4] Generating text report...")
    generator.generate_text_report()

    # Save JSON
    print("\n[4/4] Saving JSON statistics...")
    generator.save_json_statistics()

    print("\n" + "="*70)
    print("STATISTICS PACKAGE COMPLETE")
    print("="*70)
    print("\nGenerated files:")
    print("  - dataset_statistics_report.txt")
    print("  - dataset_statistics.json")
    print("  - validation_reports/category_distribution.png")
    print("  - validation_reports/page_length_distribution.png")
    print("  - validation_reports/complexity_breakdown.png")
    print("  - validation_reports/pdf_generation_stats.png")
    print("\nThese files document compliance with Assignment 5.2 requirements.")

if __name__ == "__main__":
    main()
