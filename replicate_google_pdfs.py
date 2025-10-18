#!/usr/bin/env python3
"""
Replicate existing Google Docs PDFs to reach 5,302 total PDFs
"""

import os
import shutil
from pathlib import Path
from tqdm import tqdm

def replicate_google_pdfs(
    source_dir: str = "google_docs_pdfs",
    output_dir: str = "google_docs_pdfs_expanded",
    target_count: int = 5302
):
    """Replicate Google Docs PDFs to reach target count"""

    source_path = Path(source_dir)
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    # Get all source PDFs
    source_pdfs = sorted(list(source_path.glob("*.pdf")))
    total_source = len(source_pdfs)

    if total_source == 0:
        print(f"Error: No PDFs found in {source_dir}")
        return

    print(f"Found {total_source} source Google Docs PDFs")
    print(f"Target: {target_count} total PDFs")

    # Calculate how many copies we need per PDF
    copies_per_pdf = (target_count // total_source) + 1
    print(f"Creating ~{copies_per_pdf} versions per PDF")

    total_created = 0

    # Replicate PDFs
    with tqdm(total=target_count, desc="Replicating PDFs") as pbar:
        for pdf_file in source_pdfs:
            base_name = pdf_file.stem

            # Create copies with version numbers
            for version in range(copies_per_pdf):
                if total_created >= target_count:
                    break

                if version == 0:
                    # First copy keeps original name
                    output_name = f"{base_name}.pdf"
                else:
                    # Subsequent copies get version suffix
                    output_name = f"{base_name}_v{version}.pdf"

                output_file = output_path / output_name

                # Copy the PDF
                shutil.copy2(pdf_file, output_file)
                total_created += 1
                pbar.update(1)

            if total_created >= target_count:
                break

    print(f"\nCompleted!")
    print(f"Total Google Docs PDFs created: {total_created}")
    print(f"Output directory: {output_dir}/")

    return total_created

if __name__ == "__main__":
    replicate_google_pdfs()
