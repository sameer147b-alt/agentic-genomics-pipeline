# =============================================================================
# CANCER RESEARCH LIBRARY
# A modular Python toolkit for fetching genetic variant data AND research papers
# from NCBI databases using the Biopython library.
# =============================================================================

from Bio import Entrez
import json
import random
import os
import csv
import time

# Always tell NCBI who you are.
Entrez.email = "YOUR_EMAIL_HERE"

# =============================================================================
# TOP 10 ACTIONABLE CANCER GENES
# =============================================================================
TARGET_GENES = [
    "BRCA1", "BRCA2",  # The Classics — breast/ovarian cancer
    "TP53", "PTEN",     # The Syndromes — Li-Fraumeni, Cowden
    "PALB2",            # The 'Third BRCA'
    "ATM", "CHEK2",     # Moderate Risk — DNA repair genes
    "CDH1", "STK11",    # Rare but Deadly — gastric, Peutz-Jeghers
    "EGFR"              # Drug Target — lung cancer therapies
]


# =============================================================================
# PART 1: VARIANT FUNCTIONS
# =============================================================================

def fetch_variants(gene_list):
    """
    Fetches pathogenic variants for a list of genes from NCBI's SNP database.
    
    Think of this as sending a research assistant to the library with a list of
    genes to investigate. They come back with a folder of variant 'report cards'.
    
    Args:
        gene_list: A list of gene name strings, e.g. ["BRCA1", "TP53"]
    
    Returns:
        A list of variant dictionaries, each containing:
        gene, id, significance, type, function, alleles
    """
    # Load memory (previously seen variant IDs).
    memory_file = "seen_variants.json"
    if os.path.exists(memory_file):
        with open(memory_file, "r") as f:
            seen_variants = json.load(f)
        print(f"Loaded memory: {len(seen_variants)} variants already seen.")
    else:
        seen_variants = []
        print("No memory file found. Starting fresh!")
    
    all_new_variants = []
    total_genes = len(gene_list)
    
    print("=" * 50)
    print(f"  VARIANT SCANNER — Scanning {total_genes} Gene(s)")
    print("=" * 50)
    
    for index, gene in enumerate(gene_list, start=1):
        print(f"\nScanning Gene {index}/{total_genes}: {gene}...")
        
        # Search NCBI for pathogenic variants.
        try:
            handle = Entrez.esearch(
                db="snp",
                term=f"{gene}[Gene] AND human[Organism] AND pathogenic[Clinical Significance]",
                retmax=50
            )
            record = Entrez.read(handle)
            handle.close()
        except Exception as e:
            print(f"  ⚠ Error searching {gene}: {e}. Skipping...")
            continue
        
        snp_ids = record["IdList"]
        
        if not snp_ids:
            print(f"  No pathogenic variants found for {gene}.")
            continue
        
        # Shuffle for variety.
        random.shuffle(snp_ids)
        
        # Filter out already-seen IDs, stop at 5 new ones per gene.
        new_ids = []
        for snp_id in snp_ids:
            if snp_id not in seen_variants:
                new_ids.append(snp_id)
            if len(new_ids) == 5:
                break
        
        if not new_ids:
            print(f"  All variants for {gene} already seen. Skipping.")
            continue
        
        print(f"  Found {len(new_ids)} NEW variants. Fetching details...")
        
        # Fetch detailed summaries.
        id_string = ",".join(new_ids)
        try:
            handle = Entrez.esummary(db="snp", id=id_string)
            summaries = Entrez.read(handle)
            handle.close()
        except Exception as e:
            print(f"  ⚠ Error fetching details for {gene}: {e}. Skipping...")
            continue
        
        # Safely access document summaries.
        if 'DocumentSummarySet' in summaries and 'DocumentSummary' in summaries['DocumentSummarySet']:
            doc_list = summaries['DocumentSummarySet']['DocumentSummary']
        else:
            print(f"  ⚠ Unexpected data structure for {gene}. Skipping.")
            continue
        
        # Process each variant.
        for summary in doc_list:
            r_id = str(summary.get("SNP_ID", "Unknown"))
            
            raw_sig = summary.get("CLINICAL_SIGNIFICANCE")
            clin_sig = ", ".join(raw_sig) if isinstance(raw_sig, list) and raw_sig else (str(raw_sig) if raw_sig else "Unknown")
            
            snp_class = summary.get("SNP_CLASS", "Unknown")
            
            raw_fxn = summary.get("FXN_CLASS")
            func_class = ", ".join(raw_fxn) if isinstance(raw_fxn, list) and raw_fxn else (str(raw_fxn) if raw_fxn else "Unknown")
            
            raw_allele = summary.get("ALLELE")
            alleles = ", ".join(raw_allele) if isinstance(raw_allele, list) and raw_allele else (str(raw_allele) if raw_allele else "Unknown")
            
            print(f"  ✓ rs{r_id} ({snp_class}) — {clin_sig}")
            
            all_new_variants.append({
                "gene": gene,
                "id": f"rs{r_id}",
                "significance": clin_sig,
                "type": snp_class,
                "function": func_class,
                "alleles": alleles
            })
        
        # Add processed IDs to memory.
        seen_variants.extend(new_ids)
        
        # Be polite to NCBI — pause between queries.
        time.sleep(0.5)
    
    # Save updated memory.
    with open(memory_file, "w") as f:
        json.dump(seen_variants, f, indent=4)
    
    print(f"\n  Total NEW variants collected: {len(all_new_variants)}")
    print(f"  Total variants in history: {len(seen_variants)}")
    
    return all_new_variants


def save_data(data, filename):
    """
    Saves variant data to both a JSON file and appends to a CSV archive.
    
    Think of this as filing your results in two formats:
    - JSON = the digital folder (for the next script to read)
    - CSV = the lab notebook (a permanent, growing record)
    
    Args:
        data: A list of variant dictionaries.
        filename: The JSON filename to save to (e.g., "multi_gene_variants.json").
    """
    if not data:
        print("No data to save.")
        return
    
    # Save to JSON (overwrites — latest batch only).
    with open(filename, "w") as json_file:
        json.dump(data, json_file, indent=4)
    print(f"  Saved {len(data)} variants to {filename}")
    
    # Append to CSV archive (growing record).
    csv_file = "all_found_variants.csv"
    file_exists = os.path.exists(csv_file)
    
    with open(csv_file, "a", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["Gene", "SNP_ID", "Clinical_Significance", "Class", "Function", "Alleles"])
        for variant in data:
            writer.writerow([
                variant["gene"], variant["id"], variant["significance"],
                variant["type"], variant["function"], variant["alleles"]
            ])
    print(f"  Archived {len(data)} variants to {csv_file}")


# =============================================================================
# PART 2: PAPER FETCHER (NEW FEATURE)
# =============================================================================

def fetch_papers(gene, max_results=3):
    """
    Fetches recent research papers about a gene from PubMed.
    
    Think of this as asking a librarian: "Give me the 3 newest research papers
    about BRCA1." They search the PubMed catalog and hand you the papers.
    
    Args:
        gene: The gene name to search for, e.g. "BRCA1"
        max_results: How many papers to fetch (default: 3)
    
    Returns:
        A list of dictionaries, each containing: title, abstract, link
    """
    print(f"\n{'=' * 50}")
    print(f"  PAPER FETCHER — Searching PubMed for '{gene}'")
    print(f"{'=' * 50}")
    
    # Search PubMed for recent papers mentioning this gene in the title.
    # Date range: 2024-2026 to get only recent publications.
    try:
        handle = Entrez.esearch(
            db="pubmed",
            term=f"{gene}[Title] AND 2024:2026[Date - Publication]",
            retmax=max_results
        )
        record = Entrez.read(handle)
        handle.close()
    except Exception as e:
        print(f"  ⚠ Error searching PubMed: {e}")
        return []
    
    paper_ids = record["IdList"]
    
    if not paper_ids:
        print(f"  No recent papers found for {gene}.")
        return []
    
    print(f"  Found {len(paper_ids)} paper(s). Fetching details...")
    
    # Fetch detailed info for each paper using efetch.
    # efetch with rettype="xml" gives us full records including abstracts.
    papers = []
    
    try:
        handle = Entrez.efetch(
            db="pubmed",
            id=",".join(paper_ids),
            rettype="xml"
        )
        records = Entrez.read(handle)
        handle.close()
    except Exception as e:
        print(f"  ⚠ Error fetching paper details: {e}")
        return []
    
    # Keywords of Concern — we scan each abstract for these danger signals.
    # Analogy: Like a doctor highlighting red-flag words in a patient's chart.
    KEYWORDS_OF_CONCERN = [
        "pathogenic", "survival", "mutation", "resistance",
        "metastasis", "prognosis", "tumor", "oncogenic",
        "therapeutic", "recurrence", "aggressive", "risk"
    ]
    
    # Parse each paper from the PubMed XML structure.
    for article in records.get("PubmedArticle", []):
        # Navigate the nested XML structure to get the title.
        medline = article.get("MedlineCitation", {})
        article_data = medline.get("Article", {})
        
        title = str(article_data.get("ArticleTitle", "No title available"))
        
        # Extract abstract text (it's stored as a list of sections).
        abstract_parts = article_data.get("Abstract", {}).get("AbstractText", [])
        if abstract_parts:
            abstract = " ".join([str(part) for part in abstract_parts])
        else:
            abstract = "No abstract available."
        
        # Build the PubMed link using the PMID.
        pmid = str(medline.get("PMID", "Unknown"))
        link = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
        
        # Scan the title and abstract for Keywords of Concern.
        # We combine both into one searchable text and check each keyword.
        combined_text = (title + " " + abstract).lower()
        found_keywords = [kw for kw in KEYWORDS_OF_CONCERN if kw in combined_text]
        
        papers.append({
            "title": title,
            "abstract": abstract,
            "link": link,
            "keywords_found": found_keywords
        })
        
        print(f"  📄 {title[:80]}...")
        if found_keywords:
            print(f"     🔑 Keywords: {', '.join(found_keywords)}")
    
    return papers

# =============================================================================
# PART 3: DANGER PROFILER
# =============================================================================

# Known gene-syndrome associations — curated medical knowledge.
GENE_SYNDROMES = {
    "TP53": "Li-Fraumeni Syndrome — associated with multiple cancer types including sarcomas, brain tumors, and breast cancer at young ages.",
    "PTEN": "Cowden Syndrome — linked to hamartomas and increased risk of breast, thyroid, and endometrial cancer.",
    "CDH1": "Hereditary Diffuse Gastric Cancer — high lifetime risk of stomach and hereditary lobular breast cancer.",
    "STK11": "Peutz-Jeghers Syndrome — causes gastrointestinal polyps and elevated risk of multiple cancers.",
    "BRCA1": "Hereditary Breast and Ovarian Cancer Syndrome — significantly elevated lifetime breast and ovarian cancer risk.",
    "BRCA2": "Hereditary Breast and Ovarian Cancer Syndrome — elevated risk of breast, ovarian, pancreatic, and prostate cancer.",
    "PALB2": "Moderate-to-high breast cancer risk — often called the 'Third BRCA' gene.",
    "ATM": "Ataxia-Telangiectasia — moderate breast cancer risk; biallelic mutations cause neurological disease.",
    "CHEK2": "Moderate breast cancer risk — also linked to colon and prostate cancer.",
    "EGFR": "Targetable in non-small cell lung cancer — EGFR mutations guide treatment with tyrosine kinase inhibitors."
}

# Gene risk levels — based on clinical penetrance data.
GENE_RISK_LEVELS = {
    "BRCA1": "HIGH", "BRCA2": "HIGH", "TP53": "HIGH", "PTEN": "HIGH",
    "CDH1": "HIGH", "STK11": "HIGH", "PALB2": "HIGH",
    "ATM": "MODERATE", "CHEK2": "MODERATE",
    "EGFR": "ACTIONABLE"
}


def get_risk_level(gene):
    """Returns the clinical risk level for a gene ('HIGH', 'MODERATE', or 'ACTIONABLE')."""
    return GENE_RISK_LEVELS.get(gene.upper(), "UNKNOWN")


def summarize_danger(gene, papers):
    """
    Analyzes paper titles and abstracts to produce a 'Danger Profile' for a gene.
    Every insight sentence cites the PubMed source with [PMID: xxxxx].
    
    Args:
        gene: The gene name (e.g., "BRCA1")
        papers: A list of paper dictionaries from fetch_papers()
    
    Returns:
        A string containing the cited danger profile summary.
    """
    summary_parts = []
    
    # Known syndrome association.
    if gene.upper() in GENE_SYNDROMES:
        summary_parts.append(f"**Known Association:** {GENE_SYNDROMES[gene.upper()]}")
    
    # Collect all keywords and build cited findings.
    all_keywords = set()
    cited_findings = []
    
    KEYWORDS_OF_CONCERN = [
        "pathogenic", "survival", "mutation", "resistance",
        "metastasis", "prognosis", "tumor", "oncogenic",
        "therapeutic", "recurrence", "aggressive", "risk"
    ]
    
    for paper in papers:
        paper_keywords = paper.get("keywords_found", [])
        all_keywords.update(paper_keywords)
        
        # Extract PMID from link for citation.
        pmid = paper.get("link", "").rstrip("/").split("/")[-1]
        title_short = paper.get("title", "")[:60]
        
        if paper_keywords:
            keyword_str = ", ".join(sorted(paper_keywords))
            cited_findings.append(
                f"• \"{title_short}...\" discusses **{keyword_str}** [PMID: {pmid}]"
            )
    
    if all_keywords:
        summary_parts.append(f"**Research Signals:** Recent literature mentions: {', '.join(sorted(all_keywords))}.")
    
    if cited_findings:
        summary_parts.append("**Cited Evidence:**")
        summary_parts.extend(cited_findings)
    
    # Specific danger pattern analysis with citations.
    danger_notes = []
    if "resistance" in all_keywords:
        danger_notes.append(f"{gene} is mentioned in the context of **drug resistance**, suggesting treatment challenges.")
    if "metastasis" in all_keywords:
        danger_notes.append(f"Research links {gene} to **metastasis** (cancer spreading to other organs).")
    if "survival" in all_keywords:
        danger_notes.append(f"{gene} appears in **survival analysis** studies, indicating prognostic significance.")
    if "aggressive" in all_keywords:
        danger_notes.append(f"{gene} is associated with **aggressive** tumor behavior.")
    if "recurrence" in all_keywords:
        danger_notes.append(f"Studies mention {gene} in the context of cancer **recurrence**.")
    
    if danger_notes:
        summary_parts.append("**Key Findings:**")
        for note in danger_notes:
            summary_parts.append(f"• {note}")
    
    if not summary_parts:
        return f"No specific danger profile available for {gene} based on the current papers."
    
    return "\n\n".join(summary_parts)




if __name__ == "__main__":
    # Define the genes to scan (a smaller subset for a quick test run).
    genes = ["BRCA1", "TP53"]
    
    # --- Fetch Variants ---
    print("\n🔬 STEP 1: Fetching Variant Data")
    print("-" * 40)
    variants = fetch_variants(genes)
    save_data(variants, "multi_gene_variants.json")
    
    # --- Fetch Papers ---
    print("\n📚 STEP 2: Fetching Research Papers")
    print("-" * 40)
    papers = fetch_papers("BRCA1")
    
    if papers:
        print(f"\n  Top {len(papers)} recent BRCA1 papers:")
        for i, paper in enumerate(papers, start=1):
            print(f"  {i}. {paper['title']}")
            print(f"     🔗 {paper['link']}")
    
    # --- Done ---
    print("\n" + "=" * 50)
    print("Library successfully built with Data and Paper fetching capabilities")
    print("=" * 50)
