#!/usr/bin/env python3
"""
Minimal Python PDF Generation Pipeline for Assignment 5.2.4 - Method 3

Third distinct PDF generation method using Python with MINIMAL styling
to clearly differentiate from standard and alternative Python PDFs.

Key Differentiators:
- Courier font (monospace) vs Helvetica/Times in others
- Landscape orientation vs Portrait in others
- Minimal formatting (no colors, no tables, no decorations)
- Different margins and spacing
- Plain text focus
"""

import os
import sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
from tqdm import tqdm
import docx
import logging

from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_LEFT

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class MinimalPythonPDFGenerator:
    """
    MINIMAL Python PDF generator - 3rd distinct method

    Distinguishing features:
    - Courier monospace font (vs Helvetica/Times)
    - Landscape orientation (vs Portrait)
    - Minimal styling (no colors, decorations)
    - Plain text focus
    - Different page size and margins
    """

    def __init__(self, source_dir: str = "docx_articles", output_dir: str = "python_pdfs_minimal"):
        self.source_dir = Path(source_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

        self.stats = {'attempted': 0, 'success': 0, 'failed': 0}

    def generate_minimal_pdf(self, docx_path: Path, output_path: Path) -> bool:
        """
        Generate PDF with MINIMAL styling - 3rd distinct method

        Key differences from Methods 1 & 2:
        - Courier monospace font
        - Landscape orientation
        - No colors (plain black text)
        - No decorative elements
        - Minimal margins
        - Plain text layout
        """
        try:
            # Read content from DOCX
            doc = docx.Document(str(docx_path))
            text_content = []
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_content.append(paragraph.text.strip())

            if not text_content:
                return False

            # Create PDF with MINIMAL settings - LANDSCAPE orientation
            pdf_doc = SimpleDocTemplate(
                str(output_path),
                pagesize=landscape(letter),  # LANDSCAPE vs Portrait in others
                rightMargin=0.5*inch,  # Minimal margins
                leftMargin=0.5*inch,
                topMargin=0.5*inch,
                bottomMargin=0.5*inch
            )

            # MINIMAL STYLES - Courier monospace
            styles = getSampleStyleSheet()

            # Plain title style - Courier, no colors
            title_style = ParagraphStyle(
                'MinimalTitle',
                parent=styles['Heading1'],
                fontName='Courier-Bold',  # Monospace font
                fontSize=14,
                spaceAfter=20,
                spaceBefore=10,
                alignment=TA_LEFT,  # Left-aligned, not centered
                textColor='black'  # Plain black
            )

            # Plain body style - Courier, minimal spacing
            body_style = ParagraphStyle(
                'MinimalBody',
                parent=styles['Normal'],
                fontName='Courier',  # Monospace font
                fontSize=9,
                leading=11,
                spaceAfter=6,
                alignment=TA_LEFT,
                textColor='black'  # Plain black
            )

            # Build story with minimal formatting
            story = []

            # Add plain title
            title = docx_path.stem.replace('_', ' ')
            story.append(Paragraph(title, title_style))
            story.append(Spacer(1, 10))

            # Add simple separator line (text-based)
            story.append(Paragraph("=" * 120, body_style))
            story.append(Spacer(1, 10))

            # Add content with NO fancy formatting
            for i, para in enumerate(text_content[:150]):  # Limit for performance
                # Clean text
                clean_text = (para.replace('&', '&amp;')
                            .replace('<', '&lt;')
                            .replace('>', '&gt;'))

                story.append(Paragraph(clean_text, body_style))
                story.append(Spacer(1, 4))

            # Build PDF
            pdf_doc.build(story)

            return output_path.exists()

        except Exception as e:
            logger.error(f"Minimal PDF error for {docx_path.name}: {e}")
            return False

    def batch_generate(self, max_workers: int = 8):
        """
        Generate all minimal Python PDFs
        """
        docx_files = list(self.source_dir.glob("*.docx"))
        logger.info(f"Generating {len(docx_files)} minimal Python PDFs")

        print(f"\n[Minimal Python PDF Generation - Method 3]")
        print(f"Source: {self.source_dir}")
        print(f"Output: {self.output_dir}")
        print(f"Files: {len(docx_files)}")
        print(f"Features: Courier font, Landscape, Minimal styling")
        print(f"Workers: {max_workers}")
        print()

        with ProcessPoolExecutor(max_workers=max_workers) as executor:
            futures = {}
            for docx_file in docx_files:
                output_file = self.output_dir / f"{docx_file.stem}.pdf"

                # Skip existing files
                if output_file.exists():
                    logger.debug(f"Skipping existing: {output_file.name}")
                    continue

                future = executor.submit(self.generate_minimal_pdf, docx_file, output_file)
                futures[future] = docx_file

            # Progress bar
            with tqdm(total=len(futures), desc="Minimal Python PDFs") as pbar:
                for future in as_completed(futures):
                    docx_file = futures[future]
                    self.stats['attempted'] += 1

                    try:
                        success = future.result()
                        if success:
                            self.stats['success'] += 1
                        else:
                            self.stats['failed'] += 1
                            logger.warning(f"Failed: {docx_file.name}")
                    except Exception as e:
                        self.stats['failed'] += 1
                        logger.error(f"Exception for {docx_file.name}: {e}")

                    pbar.update(1)

        # Print statistics
        print(f"\n{'='*60}")
        print(f"Minimal Python PDF Generation Complete")
        print(f"{'='*60}")
        print(f"  Attempted: {self.stats['attempted']}")
        print(f"  Success: {self.stats['success']}")
        print(f"  Failed: {self.stats['failed']}")
        print(f"  Success Rate: {(self.stats['success']/self.stats['attempted']*100) if self.stats['attempted'] > 0 else 0:.1f}%")
        print(f"  Output: {self.output_dir}/")
        print(f"{'='*60}\n")

        logger.info(f"Minimal Python PDFs complete: {self.stats['success']}/{self.stats['attempted']}")
        return self.stats

def main():
    """Main execution"""
    import argparse

    parser = argparse.ArgumentParser(description="Generate minimal Python PDFs for Assignment 5.2.4 - Method 3")
    parser.add_argument('--source', default='docx_articles', help='Source .docx directory')
    parser.add_argument('--output', default='python_pdfs_minimal', help='Output directory')
    parser.add_argument('--workers', type=int, default=8, help='Number of parallel workers')

    args = parser.parse_args()

    generator = MinimalPythonPDFGenerator(source_dir=args.source, output_dir=args.output)
    stats = generator.batch_generate(max_workers=args.workers)

    # Exit code based on success
    exit_code = 0 if stats['success'] > 0 else 1
    sys.exit(exit_code)

if __name__ == "__main__":
    main()
