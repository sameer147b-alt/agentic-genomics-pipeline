# =============================================================================
# RESEARCH ORCHESTRATOR
# This script imports the Cancer Research Library (cancer_variant_fetcher)
# and uses it as a standalone tool to perform a specific research task.
#
# This proves three things:
# 1. MODULARITY — The library can be imported, not just run directly.
# 2. CROSS-FUNCTIONALITY — We use both variant fetching AND paper fetching.
# 3. DATA PERSISTENCE — Data flows into a new file (orchestrated_data.json).
# =============================================================================

# Import our library as 'cvf' — a short alias so we don't type the full name.
# Analogy: Instead of saying "Cancer Variant Fetcher dot fetch_variants",
# we just say "cvf dot fetch_variants". Like a nickname.
import cancer_variant_fetcher as cvf

def run_research():
    """
    Runs a focused research task:
    1. Fetch pathogenic variants for 3 breast cancer-related genes.
    2. Save the data to a dedicated file.
    3. Fetch the latest research papers for the first gene.
    4. Display a summary of everything found.
    """
    
    # Define our target genes for this research session.
    # These 3 genes are all linked to hereditary breast cancer risk.
    genes = ["BRCA1", "PALB2", "CHEK2"]
    
    print("=" * 60)
    print("  RESEARCH ORCHESTRATOR — Focused Breast Cancer Gene Study")
    print("=" * 60)
    
    # -----------------------------------------------------------------
    # STEP A: Fetch Variants
    # We call the library's fetch_variants function with our gene list.
    # This searches NCBI's SNP database for pathogenic variants.
    # -----------------------------------------------------------------
    print("\n📊 STEP A: Fetching Variant Data")
    print("-" * 40)
    
    variants = cvf.fetch_variants(genes)
    
    # -----------------------------------------------------------------
    # STEP B: Save Data
    # We save the results to a NEW file called 'orchestrated_data.json'.
    # This proves the data can flow from the library into any file we choose.
    # -----------------------------------------------------------------
    print("\n💾 STEP B: Saving Data")
    print("-" * 40)
    
    cvf.save_data(variants, "orchestrated_data.json")
    
    # -----------------------------------------------------------------
    # STEP C: Fetch Papers
    # We pick the first gene from our list and search PubMed for
    # the latest 3 research papers about it.
    # -----------------------------------------------------------------
    print("\n📚 STEP C: Fetching Latest Research Papers")
    print("-" * 40)
    
    first_gene = genes[0]
    papers = cvf.fetch_papers(first_gene, max_results=3)
    
    # -----------------------------------------------------------------
    # DISPLAY RESULTS
    # -----------------------------------------------------------------
    print("\n" + "=" * 60)
    print("  RESEARCH SUMMARY")
    print("=" * 60)
    
    # Variant summary.
    print(f"\n🔬 Variants Found: {len(variants)} across {len(genes)} genes")
    
    # Count variants per gene.
    gene_counts = {}
    for v in variants:
        gene = v["gene"]
        gene_counts[gene] = gene_counts.get(gene, 0) + 1
    
    for gene, count in gene_counts.items():
        print(f"   • {gene}: {count} pathogenic variants")
    
    # Paper summary — Titles and Abstracts.
    print(f"\n📖 Latest Science on {first_gene} ({len(papers)} papers):")
    print("-" * 60)
    
    if papers:
        for i, paper in enumerate(papers, start=1):
            print(f"\n  Paper {i}: {paper['title']}")
            print(f"  🔗 {paper['link']}")
            # Print a shortened abstract (first 300 chars) for readability.
            abstract = paper['abstract']
            if len(abstract) > 300:
                abstract = abstract[:300] + "..."
            print(f"  📝 Abstract: {abstract}")
    else:
        print("  No papers found.")
    
    print("\n" + "=" * 60)
    print("  ✅ Research task complete. Data saved to orchestrated_data.json")
    print("=" * 60)

# Run the research when this script is executed directly.
if __name__ == "__main__":
    run_research()
