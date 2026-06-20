# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

מערכת לשימור והחזרת מטופלים למרפאות שיניים ואסתטיקה. המערכת מזהה מטופלים שלא חזרו, ייעוצים שלא נסגרו, וטיפולים הדורשים המשך — ומייצרת עבורם הודעות וואטסאפ מותאמות אישית באמצעות Claude API. הנתונים נקראים מקבצי Excel.

## Tech Stack

- **Python** — שפת הפיתוח הראשית
- **pandas** — קריאה ועיבוד נתוני Excel
- **openpyxl** — תמיכה בקבצי `.xlsx`
- **Claude API (Anthropic)** — ייצור הודעות מותאמות אישית

## `.claude/` Directory

תחת `.claude/` יושבים:
- `agents/` — סוכנים מותאמים לפרויקט
- `skills/` — כישורים (skills) ייעודיים
- `commands/` — פקודות slash מותאמות
