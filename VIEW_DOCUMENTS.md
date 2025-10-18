# Where to Find Your Downloaded Documents

## Current Location (RIGHT NOW):
**All downloaded articles are in:** `download_progress.db`

This is a SQLite database file containing 3,800+ articles (and counting)

### To View Articles Now:
```bash
# Open database
sqlite3 download_progress.db

# View 10 articles
SELECT title, category, word_count FROM articles LIMIT 10;

# Search for specific article
SELECT * FROM articles WHERE title = 'Artificial intelligence';

# Count by category
SELECT category, COUNT(*) FROM articles GROUP BY category;
```

---

## Future Locations (WILL BE CREATED AUTOMATICALLY):

### 1. DOCX Files (~ 1-2 hours from now)
**Directory:** `docx_articles/`

Files will be named like:
- `STEM_mathematics_Algebra.docx`
- `Humanities_history_World_War_II.docx`
- etc.

**Total:** 5,400 .docx files

### 2. PDF Files (~ 8-24 hours from now)
**Directories:**
- `pdfs_word/` - 5,000+ Word/LibreOffice PDFs
- `pdfs_gdocs/` - 5,000+ Google Docs PDFs
- `pdfs_python/` - 5,000+ Python/ReportLab PDFs

**Total:** 15,000+ PDF files

---

## How to Check What Exists:

Run this anytime:
```bash
./check_status.sh
```

Or manually:
```bash
# Check database
sqlite3 download_progress.db "SELECT COUNT(*) FROM articles"

# Check DOCX files
ls docx_articles/*.docx | wc -l

# Check PDF files
ls pdfs_*/*.pdf | wc -l
```

---

## Current Progress:
- Articles in database: 3,800+ / 5,400 (70%+)
- ⏳ DOCX conversion: Starts when downloads complete
- ⏳ PDF generation: Starts after DOCX conversion

Everything is automated - files will appear automatically!
