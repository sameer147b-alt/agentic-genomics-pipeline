# 🧬 Agentic Genomics Pipeline for Breast Cancer Variant Analysis

An automated bioinformatics pipeline that fetches pathogenic genetic variant data from NCBI dbSNP and PubMed, analyzes pathogenicity, and provides AI-driven, evidence-based insights through a commercial-grade Streamlit dashboard.

---

## The Problem

Manual curation of pathogenic variants and research papers across multiple cancer-related genes is **slow, repetitive, and prone to human error**. Researchers spend hours querying databases, cross-referencing clinical significance, and compiling results into usable reports. As the number of known cancer genes grows, this approach doesn't scale.

## The Solution

This pipeline automates the entire workflow:

1. **Fetches** pathogenic variant data from NCBI's dbSNP database via Bio.Entrez
2. **Scans** 10 actionable cancer genes with a built-in memory system to avoid reprocessing
3. **Retrieves** recent research papers from PubMed (2024–2026)
4. **Analyzes** paper abstracts for keywords of concern (e.g., "resistance", "metastasis", "survival")
5. **Generates** PMID-cited danger profiles and clinical reports
6. **Displays** everything in a dark-mode, interactive Streamlit dashboard

---

## Features

- **Multi-Gene Scanning** — TP53, BRCA1/2, PALB2, PTEN, ATM, CHEK2, CDH1, STK11, EGFR
- **Memory System** — Tracks previously seen variants to avoid duplicates across runs
- **PubMed Paper Fetching** — Retrieves titles, abstracts, and links to recent research
- **AI Danger Profiles** — Evidence-based summaries with PMID citations
- **Syndrome Highlighting** — Auto-detects Li-Fraumeni (TP53), Cowden (PTEN), and more
- **Clinical Report Generator** — Exports a structured Markdown report (`CLINICAL_REPORT.md`)
- **Commercial-Grade UI** — Dark mode, metric cards, interactive tables, CSV/JSON download
- **Modular Library** — Import `cancer_variant_fetcher` in any script

---

## Project Structure

```
antigravity/
├── app.py                      # Streamlit dashboard (main UI)
├── cancer_variant_fetcher.py   # Core library (variants, papers, danger profiles)
├── variant_analyzer.py         # Markdown report generator
├── research_orchestrator.py    # Example: using the library as a module
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── multi_gene_variants.json    # Latest variant batch (auto-generated)
├── all_found_variants.csv      # Cumulative variant archive (auto-generated)
├── seen_variants.json          # Memory file (auto-generated)
└── CLINICAL_REPORT.md          # Generated clinical report (auto-generated)
```

---

## How to Run

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/antigravity.git
cd antigravity
```

### 2. Install Requirements

```bash
pip install -r requirements.txt
```

### 3. Set Your NCBI Email

Open `cancer_variant_fetcher.py` and replace the placeholder email:

```python
Entrez.email = "YOUR_EMAIL_HERE"
```

> NCBI requires an email address for API access. This is never shared publicly.

### 4. Launch the Dashboard

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

### 5. (Optional) Run the CLI Pipeline

```bash
python cancer_variant_fetcher.py    # Fetch variants for BRCA1 & TP53
python variant_analyzer.py          # Generate CLINICAL_REPORT.md
python research_orchestrator.py     # Run a focused research task
```

---

## Tech Stack

| Component | Technology |
|---|---|
| Data Fetching | Biopython (`Bio.Entrez`) |
| Databases | NCBI dbSNP, PubMed |
| Dashboard | Streamlit |
| Data Analysis | Pandas |
| Language | Python 3.10+ |

---

## Screenshots

> Launch the app with `streamlit run app.py` to see the dark-mode dashboard with metric cards, AI insights, and interactive variant tables.

---

## License

This project is for educational and research purposes.

---

*Built with 🧬 Biopython, Streamlit, and a lot of curiosity about cancer genomics.*
