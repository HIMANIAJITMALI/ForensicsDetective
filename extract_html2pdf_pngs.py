#!/usr/bin/env python3
"""
Extract PNG images from HTML2PDF PDFs for classification analysis
"""

import os
from pathlib import Path
from pdf2image import convert_from_path
from tqdm import tqdm

def extract_html2pdf_pngs(
    pdf_dir="html2pdf_pdfs",
    output_dir="html2pdf_pdfs_png",
    max_pdfs=100,
    dpi=72
):
    """Extract first page of each PDF as PNG"""

    pdf_path = Path(pdf_dir)
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    # Get PDF files
    pdf_files = sorted(list(pdf_path.glob("*.pdf")))[:max_pdfs]

    print(f"Extracting PNGs from {len(pdf_files)} HTML2PDF PDFs...")
    print(f"Output directory: {output_dir}/")

    successful = 0
    for pdf_file in tqdm(pdf_files, desc="Extracting PNGs"):
        try:
            # Convert first page to PNG
            images = convert_from_path(
                pdf_file,
                dpi=dpi,
                first_page=1,
                last_page=1,
                grayscale=True
            )

            if images:
                # Resize to 200x200
                img = images[0].resize((200, 200))

                # Save PNG
                output_file = output_path / f"{pdf_file.stem}.png"
                img.save(output_file, "PNG")
                successful += 1

        except Exception as e:
            print(f"\nError processing {pdf_file.name}: {e}")
            continue

    print(f"\nExtraction complete!")
    print(f"Successfully extracted: {successful}/{len(pdf_files)} PNGs")
    print(f"Output directory: {output_dir}/")

    return successful


if __name__ == "__main__":
    extract_html2pdf_pngs(max_pdfs=100)
