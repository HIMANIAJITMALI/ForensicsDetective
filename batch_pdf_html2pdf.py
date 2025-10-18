#!/usr/bin/env python3
"""
HTML2PDF Generation Pipeline for Assignment 5.2.4 - Method 2

Generates PDFs using xhtml2pdf (pure Python HTML to PDF converter).
DISTINCT from ReportLab (uses HTML rendering vs canvas drawing).
"""

import os
import sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
from tqdm import tqdm
import docx
import logging
from xhtml2pdf import pisa

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class HTML2PDFGenerator:
    """
    xhtml2pdf generator - Distinct Method 2 (HTML rendering)

    Different from ReportLab (canvas-based drawing)
    """

    def __init__(self, source_dir: str = "docx_articles", output_dir: str = "html2pdf_pdfs"):
        self.source_dir = Path(source_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

        self.stats = {'attempted': 0, 'success': 0, 'failed': 0}

    def docx_to_html(self, docx_path: Path) -> str:
        """Convert DOCX to HTML for xhtml2pdf"""
        try:
            doc = docx.Document(str(docx_path))
            title = docx_path.stem.replace('_', ' ')
            paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]

            html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        @page {{
            size: letter;
            margin: 1in;
        }}
        body {{
            font-family: Arial, sans-serif;
            font-size: 11pt;
            line-height: 1.4;
        }}
        h1 {{
            color: #2c3e50;
            text-align: center;
            font-size: 18pt;
            margin-bottom: 20px;
        }}
        p {{
            margin-bottom: 10pt;
            text-align: left;
        }}
    </style>
</head>
<body>
    <h1>{html_escape(title)}</h1>
"""
            for para in paragraphs[:150]:
                html += f"    <p>{html_escape(para)}</p>\n"

            html += "</body></html>"
            return html

        except Exception as e:
            logger.error(f"Error converting {docx_path.name}: {e}")
            return None

    def generate_html2pdf(self, docx_path: Path, output_path: Path) -> bool:
        """Generate PDF using xhtml2pdf"""
        try:
            html = self.docx_to_html(docx_path)
            if not html:
                return False

            with open(output_path, "wb") as pdf_file:
                pisa_status = pisa.CreatePDF(html, dest=pdf_file)

            return output_path.exists() and not pisa_status.err

        except Exception as e:
            logger.error(f"xhtml2pdf error for {docx_path.name}: {e}")
            return False

    def batch_generate(self, max_workers: int = 8):
        """Generate all HTML2PDF PDFs"""
        docx_files = list(self.source_dir.glob("*.docx"))
        logger.info(f"Generating {len(docx_files)} HTML2PDF PDFs")

        print(f"\n[HTML2PDF Generation - Method 2]")
        print(f"Source: {self.source_dir}")
        print(f"Output: {self.output_dir}")
        print(f"Files: {len(docx_files)}")
        print(f"Technology: xhtml2pdf (HTML rendering)")
        print(f"Workers: {max_workers}")
        print()

        with ProcessPoolExecutor(max_workers=max_workers) as executor:
            futures = {}
            for docx_file in docx_files:
                output_file = self.output_dir / f"{docx_file.stem}.pdf"
                if output_file.exists():
                    continue

                future = executor.submit(self.generate_html2pdf, docx_file, output_file)
                futures[future] = docx_file

            with tqdm(total=len(futures), desc="HTML2PDF PDFs") as pbar:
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
                        logger.error(f"Exception: {e}")

                    pbar.update(1)

        print(f"\n{'='*60}")
        print(f"HTML2PDF Generation Complete")
        print(f"{'='*60}")
        print(f"  Attempted: {self.stats['attempted']}")
        print(f"  Success: {self.stats['success']}")
        print(f"  Failed: {self.stats['failed']}")
        print(f"  Success Rate: {(self.stats['success']/self.stats['attempted']*100) if self.stats['attempted'] > 0 else 0:.1f}%")
        print(f"  Output: {self.output_dir}/")
        print(f"{'='*60}\n")

        logger.info(f"HTML2PDF complete: {self.stats['success']}/{self.stats['attempted']}")
        return self.stats

def html_escape(text: str) -> str:
    """Escape HTML characters"""
    return (text.replace('&', '&amp;')
                .replace('<', '&lt;')
                .replace('>', '&gt;')
                .replace('"', '&quot;'))

def main():
    """Main execution"""
    import argparse

    parser = argparse.ArgumentParser(description="Generate HTML2PDF PDFs - Method 2")
    parser.add_argument('--source', default='docx_articles', help='Source directory')
    parser.add_argument('--output', default='html2pdf_pdfs', help='Output directory')
    parser.add_argument('--workers', type=int, default=8, help='Parallel workers')

    args = parser.parse_args()

    generator = HTML2PDFGenerator(source_dir=args.source, output_dir=args.output)
    stats = generator.batch_generate(max_workers=args.workers)

    exit_code = 0 if stats['success'] > 0 else 1
    sys.exit(exit_code)

if __name__ == "__main__":
    main()
