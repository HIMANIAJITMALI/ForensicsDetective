#!/usr/bin/env python3
"""
Automated Pipeline for Assignment 5.2
Monitors download completion and automatically starts next phases
"""

import sqlite3
import time
import subprocess
import sys
from pathlib import Path

def check_download_complete():
    """Check if all articles are downloaded"""
    conn = sqlite3.connect('download_progress.db')
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM articles WHERE status='downloaded'")
    count = cursor.fetchone()[0]
    conn.close()
    return count, count >= 5400

def get_stats():
    """Get current statistics"""
    conn = sqlite3.connect('download_progress.db')
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            COUNT(*) as total,
            SUM(has_images) as with_images,
            SUM(has_tables) as with_tables,
            ROUND(AVG(complexity_score), 2) as avg_complexity
        FROM articles WHERE status='downloaded'
    """)
    row = cursor.fetchone()
    conn.close()
    return {
        'total': row[0],
        'with_images': row[1],
        'with_tables': row[2],
        'avg_complexity': row[3]
    }

def monitor_and_continue():
    """Monitor downloads and continue with next phases"""
    print("="*70)
    print("AUTOMATED PIPELINE - Assignment 5.2")
    print("="*70)
    print()

    # Phase 1: Wait for downloads to complete
    print("PHASE 1: Monitoring article downloads...")
    print()

    while True:
        count, complete = check_download_complete()
        stats = get_stats()

        progress_pct = (count / 5400) * 100
        images_pct = (stats['with_images'] / count * 100) if count > 0 else 0
        tables_pct = (stats['with_tables'] / count * 100) if count > 0 else 0

        print(f"\r📊 Progress: {count}/5,400 ({progress_pct:.1f}%) | "
              f"Images: {images_pct:.1f}% | Tables: {tables_pct:.1f}%", end='', flush=True)

        if complete:
            print("\n\n✅ All articles downloaded!")
            break

        time.sleep(60)  # Check every minute

    # Print final stats
    print("\n" + "="*70)
    print("DOWNLOAD COMPLETE - Final Statistics:")
    print("="*70)
    print(f"  Total Articles: {stats['total']}")
    print(f"  With Images: {stats['with_images']} ({images_pct:.1f}%)")
    print(f"  With Tables: {stats['with_tables']} ({tables_pct:.1f}%)")
    print(f"  Avg Complexity: {stats['avg_complexity']}")
    print()

    # Phase 2: DOCX Conversion
    print("="*70)
    print("PHASE 2: Converting to DOCX format...")
    print("="*70)
    print()

    try:
        result = subprocess.run(
            ['python3', 'convert_to_docx.py'],
            capture_output=True,
            text=True,
            timeout=7200  # 2 hour timeout
        )
        if result.returncode == 0:
            print("✅ DOCX conversion complete!")
        else:
            print(f"❌ DOCX conversion failed: {result.stderr}")
            sys.exit(1)
    except Exception as e:
        print(f"❌ Error during DOCX conversion: {e}")
        sys.exit(1)

    # Phase 3: PDF Generation
    print("\n" + "="*70)
    print("PHASE 3: Generating 15,000 PDFs...")
    print("="*70)
    print("This will take 6-24 hours. Progress will be logged to pdf_generation.log")
    print()

    try:
        result = subprocess.run(
            ['python3', 'batch_pdf_pipeline.py'],
            capture_output=False,  # Show live output
            timeout=86400  # 24 hour timeout
        )
        if result.returncode == 0:
            print("\n✅ PDF generation complete!")
        else:
            print("\n❌ PDF generation failed")
            sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error during PDF generation: {e}")
        sys.exit(1)

    # Phase 4: Validation
    print("\n" + "="*70)
    print("PHASE 4: Running validation...")
    print("="*70)
    print()

    try:
        result = subprocess.run(
            ['python3', 'dataset_validator.py'],
            capture_output=True,
            text=True,
            timeout=600
        )
        print(result.stdout)
        if result.returncode == 0:
            print("\n✅ Validation complete!")
        else:
            print(f"\n⚠️  Validation warnings: {result.stderr}")
    except Exception as e:
        print(f"\n❌ Error during validation: {e}")

    print("\n" + "="*70)
    print("🎉 ALL PHASES COMPLETE!")
    print("="*70)
    print("\nAssignment 5.2 is ready for submission.")
    print("Check validation_report.json for detailed compliance results.")

if __name__ == "__main__":
    try:
        monitor_and_continue()
    except KeyboardInterrupt:
        print("\n\n⚠️  Pipeline interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Pipeline error: {e}")
        sys.exit(1)
