#!/usr/bin/env python3
"""
WeasyPrint PDF Generation Pipeline for Assignment 5.2.4 - Method 2

Generates PDFs using WeasyPrint (HTML/CSS to PDF) - a DISTINCT method from:
- ReportLab (canvas-based programmatic generation)
- LibreOffice (DOCX conversion)

WeasyPrint uses web standards (HTML+CSS) with a completely different rendering engine.
"""

import os
import sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
from tqdm import tqdm
import docx
import logging
from weasyprint import HTML, CSS
from weasyprint.text.fonts import FontConfiguration

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class WeasyPrintPDFGenerator:
    """
    WeasyPrint PDF generator - Distinct Method 2

    Key differences from other methods:
    - Uses HTML/CSS web standards
    - Different rendering engine (WebKit-based)
    - Different font rendering
    - Different page layout algorithms
    - Creates forensically distinct PDFs
    """

    def __init__(self, source_dir: str = "docx_articles", output_dir: str = "weasyprint_pdfs"):
        self.source_dir = Path(source_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

        self.stats = {'attempted': 0, 'success': 0, 'failed': 0}

    def docx_to_html(self, docx_path: Path) -> str:
        """
        Convert DOCX content to HTML with CSS styling

        Returns HTML string with inline CSS for WeasyPrint rendering
        """
        try:
            doc = docx.Document(str(docx_path))

            # Extract content
            title = docx_path.stem.replace('_', ' ')
            paragraphs = []

            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text.strip())

            # Build HTML with CSS styling (web standards)
            html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <style>
        @page {{
            size: A4;
            margin: 2.5cm;
        }}

        body {{
            font-family: 'Georgia', 'Times New Roman', serif;
            font-size: 11pt;
            line-height: 1.6;
            color: #222;
            text-align: justify;
        }}

        h1 {{
            font-family: 'Arial', 'Helvetica', sans-serif;
            font-size: 20pt;
            color: #0066cc;
            text-align: center;
            margin-bottom: 30px;
            padding-bottom: 10px;
            border-bottom: 2px solid #0066cc;
        }}

        p {{
            margin-bottom: 12pt;
            text-indent: 0;
        }}

        .metadata {{
            font-size: 9pt;
            color: #666;
            text-align: center;
            margin-bottom: 20px;
            font-style: italic;
        }}
    </style>
</head>
<body>
    <h1>{html_escape(title)}</h1>
    <div class="metadata">Generated using WeasyPrint HTML/CSS Rendering</div>
"""

            for para in paragraphs[:200]:  # Limit for performance
                html += f"    <p>{html_escape(para)}</p>\n"

            html += """
</body>
</html>
"""
            return html

        except Exception as e:
            logger.error(f"Error converting {docx_path.name} to HTML: {e}")
            return None

    def generate_weasyprint_pdf(self, docx_path: Path, output_path: Path) -> bool:
        """
        Generate PDF using WeasyPrint HTML/CSS rendering

        Key differentiators:
        - HTML/CSS web standards
        - Different font rendering (browser-style)
        - Different page breaking algorithm
        - Different PDF structure and metadata
        """
        try:
            # Convert DOCX to HTML
            html_content = self.docx_to_html(docx_path)

            if not html_content:
                return False

            # Create PDF using WeasyPrint with font configuration
            font_config = FontConfiguration()

            HTML(string=html_content).write_pdf(
                str(output_path),
                font_config=font_config
            )

            return output_path.exists()

        except Exception as e:
            logger.error(f"WeasyPrint error for {docx_path.name}: {e}")
            return False

    def batch_generate(self, max_workers: int = 8):
        """
        Generate all WeasyPrint PDFs
        """
        docx_files = list(self.source_dir.glob("*.docx"))
        logger.info(f"Generating {len(docx_files)} WeasyPrint PDFs")

        print(f"\n[WeasyPrint PDF Generation - Method 2]")
        print(f"Source: {self.source_dir}")
        print(f"Output: {self.output_dir}")
        print(f"Files: {len(docx_files)}")
        print(f"Technology: HTML/CSS web standards rendering")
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

                future = executor.submit(self.generate_weasyprint_pdf, docx_file, output_file)
                futures[future] = docx_file

            # Progress bar
            with tqdm(total=len(futures), desc="WeasyPrint PDFs") as pbar:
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
        print(f"WeasyPrint PDF Generation Complete")
        print(f"{'='*60}")
        print(f"  Attempted: {self.stats['attempted']}")
        print(f"  Success: {self.stats['success']}")
        print(f"  Failed: {self.stats['failed']}")
        print(f"  Success Rate: {(self.stats['success']/self.stats['attempted']*100) if self.stats['attempted'] > 0 else 0:.1f}%")
        print(f"  Output: {self.output_dir}/")
        print(f"{'='*60}\n")

        logger.info(f"WeasyPrint PDFs complete: {self.stats['success']}/{self.stats['attempted']}")
        return self.stats

def html_escape(text: str) -> str:
    """Escape HTML special characters"""
    return (text.replace('&', '&amp;')
                .replace('<', '&lt;')
                .replace('>', '&gt;')
                .replace('"', '&quot;')
                .replace("'", '&#39;'))

def main():
    """Main execution"""
    import argparse

    parser = argparse.ArgumentParser(description="Generate WeasyPrint PDFs for Assignment 5.2.4 - Method 2")
    parser.add_argument('--source', default='docx_articles', help='Source .docx directory')
    parser.add_argument('--output', default='weasyprint_pdfs', help='Output directory')
    parser.add_argument('--workers', type=int, default=8, help='Number of parallel workers')

    args = parser.parse_args()

    generator = WeasyPrintPDFGenerator(source_dir=args.source, output_dir=args.output)
    stats = generator.batch_generate(max_workers=args.workers)

    # Exit code based on success
    exit_code = 0 if stats['success'] > 0 else 1
    sys.exit(exit_code)

if __name__ == "__main__":
    main()
