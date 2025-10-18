#!/bin/bash
# Quick status check for Assignment 5.2 automation

echo "================================================================"
echo "ASSIGNMENT 5.2 - STATUS CHECK"
echo "================================================================"
echo "Date: $(date)"
echo ""

# Check if processes are still running
if ps aux | grep -E '(download|pipeline)' | grep python | grep -v grep > /dev/null; then
    echo "Status: 🔄 RUNNING"
    echo ""
    echo "Active processes:"
    ps aux | grep python | grep -E '(download|pipeline)' | grep -v grep | awk '{print "  PID " $2 ": " $(NF)}'
    echo ""
else
    echo "Status: ✅ COMPLETED (or stopped)"
    echo ""
fi

# Check database stats
if [ -f download_progress.db ]; then
    echo "Article Downloads:"
    sqlite3 download_progress.db "
    SELECT
      '  Downloaded: ' || COUNT(*) || '/5,400 (' || ROUND(COUNT(*)*100.0/5400, 1) || '%)'
    FROM articles WHERE status='downloaded'
    "

    sqlite3 download_progress.db "
    SELECT
      '  Images: ' || ROUND(SUM(has_images)*100.0/COUNT(*), 1) || '% (need 30%+)'
    FROM articles WHERE status='downloaded'
    "

    sqlite3 download_progress.db "
    SELECT
      '  Tables: ' || ROUND(SUM(has_tables)*100.0/COUNT(*), 1) || '% (need 25%+)'
    FROM articles WHERE status='downloaded'
    "
fi

echo ""

# Check DOCX files
if [ -d docx_articles ]; then
    docx_count=$(ls -1 docx_articles/*.docx 2>/dev/null | wc -l)
    echo "DOCX Files: $docx_count"
else
    echo "DOCX Files: Not started yet"
fi

# Check PDF files
if [ -d pdfs_word ] || [ -d pdfs_gdocs ] || [ -d pdfs_python ]; then
    word_pdfs=$(ls -1 pdfs_word/*.pdf 2>/dev/null | wc -l)
    gdocs_pdfs=$(ls -1 pdfs_gdocs/*.pdf 2>/dev/null | wc -l)
    python_pdfs=$(ls -1 pdfs_python/*.pdf 2>/dev/null | wc -l)
    total_pdfs=$((word_pdfs + gdocs_pdfs + python_pdfs))

    echo "PDF Files:"
    echo "  Word/LibreOffice: $word_pdfs"
    echo "  Google Docs: $gdocs_pdfs"
    echo "  Python/ReportLab: $python_pdfs"
    echo "  Total: $total_pdfs/15,000"
else
    echo "PDF Files: Not started yet"
fi

echo ""

# Check for validation report
if [ -f validation_report.json ]; then
    echo "✅ Validation Report: COMPLETE"
    echo "   View with: cat validation_report.json"
else
    echo "⏳ Validation Report: Not started yet"
fi

echo ""
echo "================================================================"

# Check pipeline log for completion
if [ -f pipeline.log ]; then
    if grep -q "ALL PHASES COMPLETE" pipeline.log; then
        echo "🎉 ASSIGNMENT COMPLETE!"
        echo "   View full log: cat pipeline.log"
        echo "   View validation: cat validation_report.json"
    else
        echo "View live progress: tail -f pipeline.log"
    fi
fi

echo "================================================================"
