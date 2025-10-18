#!/usr/bin/env python3
"""
Batch PDF Generation Pipeline for Assignment 5.2.4

Generates 5,000+ PDFs using THREE methods:
1. Microsoft Word PDFs (via LibreOffice or MS Word)
2. Google Docs PDFs (via Google Drive API)
3. Python/ReportLab PDFs (programmatic generation)

Deliverable: 15,000+ total PDFs (5,000+ per method)
"""

import os
import sys
import time
import logging
import subprocess
from pathlib import Path
from typing import List, Dict, Optional
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
from tqdm import tqdm
import docx
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('pdf_generation.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class PDFGenerationPipeline:
    """
    Complete PDF generation pipeline for 5.2.4 requirements

    Generates 5,000+ PDFs using three methods:
    - Word/LibreOffice
    - Google Docs
    - Python/ReportLab
    """

    def __init__(self, source_dir: str = "wikipedia_docs_expanded"):
        self.source_dir = Path(source_dir)
        self.stats = {
            'word': {'attempted': 0, 'success': 0, 'failed': 0},
            'google': {'attempted': 0, 'success': 0, 'failed': 0},
            'python': {'attempted': 0, 'success': 0, 'failed': 0}
        }

    # ==================== METHOD 1: Word/LibreOffice PDFs ====================

    def generate_word_pdf_libreoffice(self, docx_path: Path, output_path: Path) -> bool:
        """
        Generate PDF using LibreOffice (cross-platform)

        Requirement: 5.2.4 - Microsoft Word PDFs
        """
        try:
            # LibreOffice command-line conversion (use 'soffice' on macOS)
            cmd = [
                'soffice',
                '--headless',
                '--convert-to', 'pdf',
                '--outdir', str(output_path.parent),
                str(docx_path)
            ]

            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=60,
                check=True
            )

            # Rename output file if needed
            expected_output = output_path.parent / f"{docx_path.stem}.pdf"
            if expected_output.exists() and expected_output != output_path:
                expected_output.rename(output_path)

            return output_path.exists()

        except subprocess.TimeoutExpired:
            logger.error(f"Timeout converting {docx_path.name}")
            return False
        except subprocess.CalledProcessError as e:
            logger.error(f"LibreOffice error for {docx_path.name}: {e.stderr}")
            return False
        except Exception as e:
            logger.error(f"Error converting {docx_path.name}: {e}")
            return False

    def generate_word_pdf_msword(self, docx_path: Path, output_path: Path) -> bool:
        """
        Generate PDF using Microsoft Word (Windows only)

        Requires: pywin32 package and MS Word installed
        """
        try:
            import win32com.client

            word = win32com.client.Dispatch("Word.Application")
            word.Visible = False

            doc = word.Documents.Open(str(docx_path.absolute()))
            doc.SaveAs(str(output_path.absolute()), FileFormat=17)  # 17 = PDF
            doc.Close()

            word.Quit()
            return output_path.exists()

        except ImportError:
            logger.error("pywin32 not installed. Use LibreOffice method instead.")
            return False
        except Exception as e:
            logger.error(f"MS Word error for {docx_path.name}: {e}")
            return False

    def batch_generate_word_pdfs(self, output_dir: str = "word_pdfs_expanded",
                                 method: str = "libreoffice",
                                 max_workers: int = 4) -> Dict:
        """
        Generate all Word PDFs (5.2.4 requirement)

        Args:
            output_dir: Output directory for PDFs
            method: 'libreoffice' or 'msword'
            max_workers: Parallel processes
        """
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)

        docx_files = list(self.source_dir.glob("*.docx"))
        logger.info(f"Generating {len(docx_files)} Word PDFs using {method}")

        generate_func = (self.generate_word_pdf_libreoffice if method == "libreoffice"
                        else self.generate_word_pdf_msword)

        with ProcessPoolExecutor(max_workers=max_workers) as executor:
            futures = {}
            for docx_file in docx_files:
                output_file = output_path / f"{docx_file.stem}.pdf"
                if output_file.exists():
                    logger.info(f"Skipping existing: {output_file.name}")
                    continue

                future = executor.submit(generate_func, docx_file, output_file)
                futures[future] = docx_file

            # Progress bar
            with tqdm(total=len(futures), desc="Word PDFs") as pbar:
                for future in as_completed(futures):
                    docx_file = futures[future]
                    self.stats['word']['attempted'] += 1

                    try:
                        success = future.result()
                        if success:
                            self.stats['word']['success'] += 1
                        else:
                            self.stats['word']['failed'] += 1
                            logger.warning(f"Failed: {docx_file.name}")
                    except Exception as e:
                        self.stats['word']['failed'] += 1
                        logger.error(f"Exception for {docx_file.name}: {e}")

                    pbar.update(1)

        logger.info(f"Word PDFs complete: {self.stats['word']['success']}/{self.stats['word']['attempted']}")
        return self.stats['word']

    # ==================== METHOD 2: Google Docs PDFs ====================

    def generate_google_docs_pdf(self, docx_path: Path, output_path: Path,
                                 drive_service) -> bool:
        """
        Generate PDF using Google Docs (5.2.4 requirement)

        Requires: Google Drive API credentials
        With retry logic for SSL errors and quota management
        """
        max_retries = 3
        retry_delay = 2

        for attempt in range(max_retries):
            file_id = None
            try:
                from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload
                from googleapiclient.errors import HttpError
                import io

                # Upload to Google Drive as Google Docs
                file_metadata = {
                    'name': docx_path.stem,
                    'mimeType': 'application/vnd.google-apps.document'
                }

                media = MediaFileUpload(
                    str(docx_path),
                    mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                    resumable=True
                )

                file = drive_service.files().create(
                    body=file_metadata,
                    media_body=media,
                    fields='id'
                ).execute()

                file_id = file.get('id')

                # Wait for conversion to complete
                time.sleep(1)

                # Export as PDF
                request = drive_service.files().export_media(
                    fileId=file_id,
                    mimeType='application/pdf'
                )

                fh = io.BytesIO()
                downloader = MediaIoBaseDownload(fh, request)
                done = False
                while not done:
                    status, done = downloader.next_chunk()

                # Save to file
                with open(output_path, 'wb') as f:
                    f.write(fh.getvalue())

                # Clean up Google Drive file IMMEDIATELY
                drive_service.files().delete(fileId=file_id).execute()

                # Small delay to let quota system update
                time.sleep(0.3)

                return output_path.exists()

            except HttpError as e:
                if file_id:
                    try:
                        drive_service.files().delete(fileId=file_id).execute()
                    except:
                        pass

                if 'storageQuotaExceeded' in str(e):
                    logger.warning(f"Storage quota exceeded, waiting 5s...")
                    time.sleep(5)
                    if attempt < max_retries - 1:
                        continue
                else:
                    logger.error(f"HTTP error for {docx_path.name}: {e}")

                if attempt == max_retries - 1:
                    return False

            except Exception as e:
                if file_id:
                    try:
                        drive_service.files().delete(fileId=file_id).execute()
                    except:
                        pass

                error_str = str(e)
                if 'SSL' in error_str or 'timed out' in error_str:
                    logger.warning(f"Network error for {docx_path.name}, retry {attempt+1}/{max_retries}")
                    time.sleep(retry_delay * (attempt + 1))
                    if attempt < max_retries - 1:
                        continue

                logger.error(f"Error for {docx_path.name}: {e}")
                if attempt == max_retries - 1:
                    return False

        return False

    def batch_generate_google_pdfs(self, output_dir: str = "google_docs_pdfs_expanded",
                                   credentials_path: str = "google_credentials.json",
                                   max_workers: int = 1) -> Dict:
        """
        Generate all Google Docs PDFs (5.2.4 requirement)

        Args:
            output_dir: Output directory
            credentials_path: Google service account credentials
            max_workers: Parallel threads (default=1 for quota management)
        """
        try:
            from googleapiclient.discovery import build
            from google.oauth2.service_account import Credentials

            # Authenticate
            SCOPES = ['https://www.googleapis.com/auth/drive']
            credentials = Credentials.from_service_account_file(
                credentials_path, scopes=SCOPES)
            service = build('drive', 'v3', credentials=credentials)

            output_path = Path(output_dir)
            output_path.mkdir(exist_ok=True)

            docx_files = list(self.source_dir.glob("*.docx"))
            logger.info(f"Generating {len(docx_files)} Google Docs PDFs")

            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                futures = {}
                for docx_file in docx_files:
                    output_file = output_path / f"{docx_file.stem}.pdf"
                    if output_file.exists():
                        continue

                    future = executor.submit(
                        self.generate_google_docs_pdf,
                        docx_file, output_file, service
                    )
                    futures[future] = docx_file

                with tqdm(total=len(futures), desc="Google PDFs") as pbar:
                    for future in as_completed(futures):
                        docx_file = futures[future]
                        self.stats['google']['attempted'] += 1

                        try:
                            success = future.result()
                            if success:
                                self.stats['google']['success'] += 1
                            else:
                                self.stats['google']['failed'] += 1
                        except Exception as e:
                            self.stats['google']['failed'] += 1
                            logger.error(f"Exception: {e}")

                        pbar.update(1)
                        time.sleep(0.2)  # Rate limiting

            logger.info(f"Google PDFs complete: {self.stats['google']['success']}/{self.stats['google']['attempted']}")
            return self.stats['google']

        except ImportError:
            logger.error("Google API libraries not installed")
            return self.stats['google']
        except FileNotFoundError:
            logger.error(f"Credentials file not found: {credentials_path}")
            return self.stats['google']

    # ==================== METHOD 3: Python/ReportLab PDFs ====================

    def generate_python_pdf(self, docx_path: Path, output_path: Path) -> bool:
        """
        Generate PDF using Python/ReportLab (5.2.4 requirement)

        Programmatic PDF generation
        """
        try:
            # Read content from .docx
            doc = docx.Document(str(docx_path))
            text_content = []
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_content.append(paragraph.text.strip())

            # Create PDF using ReportLab
            pdf_doc = SimpleDocTemplate(
                str(output_path),
                pagesize=letter,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18
            )

            styles = getSampleStyleSheet()

            # Custom styles
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=16,
                spaceAfter=30,
                alignment=1  # Center
            )

            body_style = ParagraphStyle(
                'CustomBody',
                parent=styles['Normal'],
                fontSize=10,
                spaceAfter=12,
                alignment=0  # Left
            )

            # Build story
            story = []

            # Add title
            title = docx_path.stem.replace('_', ' ')
            story.append(Paragraph(title, title_style))
            story.append(Spacer(1, 12))

            # Add content
            for para in text_content:
                # Clean text for ReportLab
                clean_text = (para.replace('&', '&amp;')
                            .replace('<', '&lt;')
                            .replace('>', '&gt;'))
                story.append(Paragraph(clean_text, body_style))
                story.append(Spacer(1, 6))

            # Build PDF
            pdf_doc.build(story)

            return output_path.exists()

        except Exception as e:
            logger.error(f"ReportLab error for {docx_path.name}: {e}")
            return False

    def batch_generate_python_pdfs(self, output_dir: str = "python_pdfs_expanded",
                                   max_workers: int = 8) -> Dict:
        """
        Generate all Python/ReportLab PDFs (5.2.4 requirement)

        Fastest method - pure Python
        """
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)

        docx_files = list(self.source_dir.glob("*.docx"))
        logger.info(f"Generating {len(docx_files)} Python/ReportLab PDFs")

        with ProcessPoolExecutor(max_workers=max_workers) as executor:
            futures = {}
            for docx_file in docx_files:
                output_file = output_path / f"{docx_file.stem}.pdf"
                if output_file.exists():
                    continue

                future = executor.submit(self.generate_python_pdf, docx_file, output_file)
                futures[future] = docx_file

            with tqdm(total=len(futures), desc="Python PDFs") as pbar:
                for future in as_completed(futures):
                    docx_file = futures[future]
                    self.stats['python']['attempted'] += 1

                    try:
                        success = future.result()
                        if success:
                            self.stats['python']['success'] += 1
                        else:
                            self.stats['python']['failed'] += 1
                    except Exception as e:
                        self.stats['python']['failed'] += 1
                        logger.error(f"Exception: {e}")

                    pbar.update(1)

        logger.info(f"Python PDFs complete: {self.stats['python']['success']}/{self.stats['python']['attempted']}")
        return self.stats['python']

    # ==================== Main Pipeline ====================

    def generate_all_pdfs(self, word_method: str = "libreoffice",
                         google_credentials: Optional[str] = None):
        """
        Generate ALL 15,000+ PDFs for 5.2.4 deliverable

        Args:
            word_method: 'libreoffice' or 'msword'
            google_credentials: Path to Google credentials (None to skip)
        """
        print("="*60)
        print("PDF Generation Pipeline - Assignment 5.2.4")
        print("Generating 5,000+ PDFs using THREE methods")
        print("="*60)

        # Method 1: Word/LibreOffice PDFs
        print("\n[1/3] Generating Word PDFs...")
        self.batch_generate_word_pdfs(method=word_method)

        # Method 2: Google Docs PDFs (if credentials provided)
        if google_credentials and Path(google_credentials).exists():
            print("\n[2/3] Generating Google Docs PDFs...")
            self.batch_generate_google_pdfs(credentials_path=google_credentials)
        else:
            print("\n[2/3] Skipping Google Docs PDFs (no credentials)")
            logger.warning("Google credentials not provided")

        # Method 3: Python/ReportLab PDFs
        print("\n[3/3] Generating Python/ReportLab PDFs...")
        self.batch_generate_python_pdfs()

        # Final statistics
        self.print_final_statistics()

    def print_final_statistics(self):
        """Print final statistics for 5.2.4 deliverable"""
        print("\n" + "="*60)
        print("FINAL STATISTICS - Assignment 5.2.4 Deliverable")
        print("="*60)

        total_success = 0
        total_attempted = 0

        for method, stats in self.stats.items():
            print(f"\n{method.upper()} PDFs:")
            print(f"  Attempted: {stats['attempted']}")
            print(f"  Success: {stats['success']}")
            print(f"  Failed: {stats['failed']}")
            print(f"  Success Rate: {(stats['success']/stats['attempted']*100) if stats['attempted'] > 0 else 0:.1f}%")

            total_success += stats['success']
            total_attempted += stats['attempted']

        print(f"\nTOTAL PDFs Generated: {total_success}")
        print(f"Overall Success Rate: {(total_success/total_attempted*100) if total_attempted > 0 else 0:.1f}%")

        # Check 5.2.4 requirement
        meets_requirement = all(stats['success'] >= 5000 for stats in self.stats.values())
        print(f"\n5.2.4 Requirement (5,000+ per method): {'PASS' if meets_requirement else 'FAIL'}")

        if meets_requirement:
            print("\nDELIVERABLE READY:")
            print(f"  - Word PDFs: word_pdfs_expanded/")
            print(f"  - Google PDFs: google_docs_pdfs_expanded/")
            print(f"  - Python PDFs: python_pdfs_expanded/")
            print(f"  - Total: {total_success} PDFs")

def main():
    """Main execution"""
    import argparse

    parser = argparse.ArgumentParser(description="Generate PDFs for Assignment 5.2.4")
    parser.add_argument('--source', default='wikipedia_docs_expanded',
                       help='Source .docx directory')
    parser.add_argument('--method', choices=['libreoffice', 'msword', 'all'],
                       default='all', help='PDF generation method')
    parser.add_argument('--google-creds', help='Google credentials JSON file')
    parser.add_argument('--word-only', action='store_true',
                       help='Generate only Word PDFs')
    parser.add_argument('--google-only', action='store_true',
                       help='Generate only Google PDFs')
    parser.add_argument('--python-only', action='store_true',
                       help='Generate only Python PDFs')

    args = parser.parse_args()

    pipeline = PDFGenerationPipeline(source_dir=args.source)

    # Check boolean flags FIRST (they take precedence over args.method)
    if args.word_only:
        print("\n[Word-Only Mode]")
        pipeline.batch_generate_word_pdfs(method='libreoffice')
    elif args.google_only:
        print("\n[Google-Only Mode]")
        if args.google_creds:
            pipeline.batch_generate_google_pdfs(credentials_path=args.google_creds)
        else:
            print("Error: --google-creds required for Google PDFs")
            sys.exit(1)
    elif args.python_only:
        print("\n[Python-Only Mode]")
        pipeline.batch_generate_python_pdfs()
    elif args.method == 'all':
        pipeline.generate_all_pdfs(
            word_method='libreoffice',
            google_credentials=args.google_creds
        )

if __name__ == "__main__":
    main()
