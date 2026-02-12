# =============================================================================
# 🧬 CANCER RESEARCH DASHBOARD — Commercial Grade
# A premium Streamlit web app for genomic research analysis.
# =============================================================================

import streamlit as st
import pandas as pd
import json
import re
import cancer_variant_fetcher as cvf


def _markdown_to_html(md_text):
    """Converts simple markdown bold/bullet formatting to HTML for the evidence panel."""
    html = md_text.replace("\n\n", "<br><br>")
    html = html.replace("\n", "<br>")
    html = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', html)
    html = html.replace("• ", "<br>→ ")
    return f"<p>{html}</p>"


# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Genomic Research Suite",
    page_icon="🧬",
    layout="wide"
)

# --- DARK MODE CLINICAL CSS ---
st.markdown("""
<style>
    /* === DARK MODE BASE === */
    .stApp {
        background-color: #0e1117;
        color: #e0e0e0;
    }

    /* === METRIC CARD STYLING === */
    .metric-card {
        background: linear-gradient(135deg, #1a1f2e 0%, #141820 100%);
        border: 1px solid #2a3040;
        border-radius: 16px;
        padding: 28px 24px;
        text-align: center;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 30px rgba(0, 180, 255, 0.1);
    }
    .metric-card .metric-label {
        font-size: 13px;
        font-weight: 600;
        color: #7a8ba8;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin-bottom: 8px;
    }
    .metric-card .metric-value {
        font-size: 36px;
        font-weight: 800;
        margin: 4px 0;
    }
    .metric-card .metric-sub {
        font-size: 12px;
        color: #5a6a80;
        margin-top: 4px;
    }

    /* Risk level colors */
    .risk-high { color: #ff4b4b; text-shadow: 0 0 20px rgba(255, 75, 75, 0.3); }
    .risk-moderate { color: #ffa726; text-shadow: 0 0 20px rgba(255, 167, 38, 0.3); }
    .risk-actionable { color: #00b4ff; text-shadow: 0 0 20px rgba(0, 180, 255, 0.3); }
    .risk-unknown { color: #7a8ba8; }
    .accent-blue { color: #00b4ff; text-shadow: 0 0 15px rgba(0, 180, 255, 0.2); }
    .accent-green { color: #66bb6a; text-shadow: 0 0 15px rgba(102, 187, 106, 0.2); }

    /* === EVIDENCE PANEL === */
    .evidence-panel {
        background: linear-gradient(135deg, #0d1a2d 0%, #111827 100%);
        border: 1px solid #1e3a5f;
        border-left: 4px solid #00b4ff;
        border-radius: 12px;
        padding: 24px 28px;
        margin: 16px 0;
        box-shadow: 0 4px 20px rgba(0, 180, 255, 0.05);
    }
    .evidence-panel h3 {
        color: #00b4ff;
        font-size: 18px;
        font-weight: 700;
        margin-bottom: 16px;
        letter-spacing: 0.5px;
    }
    .evidence-panel p, .evidence-panel li {
        color: #c8d6e5;
        font-size: 14px;
        line-height: 1.7;
    }

    /* === HEADER STYLING === */
    .dashboard-header {
        text-align: center;
        padding: 20px 0 10px 0;
    }
    .dashboard-header h1 {
        font-size: 42px;
        font-weight: 800;
        background: linear-gradient(90deg, #00b4ff, #00e5ff, #00b4ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 4px;
    }
    .dashboard-header p {
        color: #5a6a80;
        font-size: 14px;
        letter-spacing: 2px;
        text-transform: uppercase;
    }

    /* === SIDEBAR === */
    section[data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid #1e293b;
    }
    section[data-testid="stSidebar"] .stTextInput label,
    section[data-testid="stSidebar"] .stSelectbox label {
        color: #7a8ba8;
        font-weight: 600;
        text-transform: uppercase;
        font-size: 12px;
        letter-spacing: 1px;
    }

    /* === TAB STYLING === */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #1a1f2e;
        border-radius: 8px;
        color: #7a8ba8;
        border: 1px solid #2a3040;
        padding: 8px 20px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #00b4ff !important;
        color: white !important;
        border-color: #00b4ff !important;
    }

    /* === EXPANDER STYLING === */
    .streamlit-expanderHeader {
        background-color: #1a1f2e;
        border: 1px solid #2a3040;
        border-radius: 8px;
        color: #c8d6e5;
    }

    /* === DOWNLOAD BUTTON === */
    .stDownloadButton > button {
        background: linear-gradient(135deg, #00b4ff, #0086cc);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        letter-spacing: 0.5px;
        transition: all 0.2s ease;
    }
    .stDownloadButton > button:hover {
        background: linear-gradient(135deg, #00c8ff, #0099e6);
        box-shadow: 0 4px 15px rgba(0, 180, 255, 0.3);
    }
</style>
""", unsafe_allow_html=True)

# --- HEADER ---
st.markdown("""
<div class="dashboard-header">
    <h1>🧬 Cancer Research Dashboard</h1>
    <p>Powered by NCBI Entrez &bull; Cancer Research Library</p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# --- SIDEBAR ---
st.sidebar.markdown("### 🔧 Control Panel")

# Use session state for gene so quick buttons can update it.
if "selected_gene" not in st.session_state:
    st.session_state["selected_gene"] = "BRCA1"

gene_input = st.sidebar.text_input("Gene Name", value=st.session_state["selected_gene"])
paper_count = st.sidebar.slider("Papers to fetch", min_value=1, max_value=10, value=3)
run_button = st.sidebar.button("🚀 Run Analysis", use_container_width=True)

# Quick gene shortcuts.
st.sidebar.markdown("---")
st.sidebar.markdown("**Quick Select:**")
quick_cols = st.sidebar.columns(2)
quick_genes = ["BRCA1", "TP53", "PTEN", "EGFR", "CDH1", "PALB2"]
for i, qg in enumerate(quick_genes):
    if quick_cols[i % 2].button(qg, key=f"quick_{qg}", use_container_width=True):
        st.session_state["selected_gene"] = qg
        st.session_state["auto_run"] = True
        st.rerun()

# Check if we should auto-run (from quick select).
if st.session_state.pop("auto_run", False):
    run_button = True
    gene_input = st.session_state["selected_gene"]

# --- MAIN AREA ---
if run_button:

    # Fetch all data.
    with st.spinner(f"🔬 Scanning {gene_input}..."):
        variants = cvf.fetch_variants([gene_input])
        papers = cvf.fetch_papers(gene_input, max_results=paper_count)
    
    # === EXECUTIVE SUMMARY ROW (3 Metric Cards) ===
    risk_level = cvf.get_risk_level(gene_input)
    
    # Calculate pathogenic vs VUS percentage.
    if variants:
        pathogenic_count = sum(1 for v in variants if "pathogenic" in v.get("significance", "").lower())
        path_pct = int((pathogenic_count / len(variants)) * 100) if variants else 0
    else:
        pathogenic_count = 0
        path_pct = 0
    
    # Risk level color class.
    risk_color = {
        "HIGH": "risk-high", "MODERATE": "risk-moderate",
        "ACTIONABLE": "risk-actionable"
    }.get(risk_level, "risk-unknown")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Gene Risk Level</div>
            <div class="metric-value {risk_color}">{risk_level}</div>
            <div class="metric-sub">{gene_input} &bull; Clinical Penetrance</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Clinical Significance</div>
            <div class="metric-value accent-blue">{path_pct}%</div>
            <div class="metric-sub">{pathogenic_count}/{len(variants)} Pathogenic Variants</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Publication Impact</div>
            <div class="metric-value accent-green">{len(papers)}</div>
            <div class="metric-sub">Recent Papers (2024–2026)</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # === TABS ===
    tab1, tab2 = st.tabs(["📊 Variant Data", "📚 Research & Evidence"])
    
    # ===================== TAB 1: VARIANT DATA =====================
    with tab1:
        if variants:
            df = pd.DataFrame(variants)
            
            st.success(f"✅ Found **{len(variants)}** pathogenic variants for **{gene_input}**")
            
            # Interactive, sortable, filterable dataframe.
            st.dataframe(
                df,
                use_container_width=True,
                height=400,
                column_config={
                    "id": st.column_config.TextColumn("Variant ID", width="medium"),
                    "gene": st.column_config.TextColumn("Gene", width="small"),
                    "significance": st.column_config.TextColumn("Significance", width="medium"),
                    "type": st.column_config.TextColumn("Mutation Type", width="small"),
                    "function": st.column_config.TextColumn("Functional Impact", width="large"),
                    "alleles": st.column_config.TextColumn("Allele Change", width="small"),
                }
            )
            
            # Download buttons.
            st.markdown("---")
            dl_col1, dl_col2, dl_spacer = st.columns([1, 1, 3])
            
            with dl_col1:
                csv_data = df.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="📥 Download CSV",
                    data=csv_data,
                    file_name=f"{gene_input}_variants.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            
            with dl_col2:
                json_data = json.dumps(variants, indent=4).encode("utf-8")
                st.download_button(
                    label="📥 Download JSON",
                    data=json_data,
                    file_name=f"{gene_input}_variants.json",
                    mime="application/json",
                    use_container_width=True
                )
        else:
            st.warning(f"No new variants found for {gene_input}.")
    
    # ===================== TAB 2: RESEARCH & EVIDENCE =====================
    with tab2:
        if papers:
            # --- EVIDENCE PANEL (The Killer Feature) ---
            danger_summary = cvf.summarize_danger(gene_input, papers)
            
            st.markdown(f"""
            <div class="evidence-panel">
                <h3>🧠 AI Pathogenicity Insight — {gene_input}</h3>
                {_markdown_to_html(danger_summary)}
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("---")
            st.subheader(f"📚 Research Papers ({len(papers)} found)")
            
            for i, paper in enumerate(papers, start=1):
                pmid = paper.get("link", "").rstrip("/").split("/")[-1]
                with st.expander(f"📄 Paper {i}: {paper['title'][:90]}"):
                    st.markdown(f"**Title:** {paper['title']}")
                    st.markdown(f"🔗 [View on PubMed]({paper['link']}) &bull; PMID: {pmid}")
                    
                    keywords = paper.get("keywords_found", [])
                    if keywords:
                        kw_badges = " ".join([f"`{kw}`" for kw in keywords])
                        st.markdown(f"🔑 **Keywords of Concern:** {kw_badges}")
                    
                    st.markdown("---")
                    st.markdown(f"**Abstract:** {paper['abstract']}")
        else:
            st.warning(f"No recent papers found for {gene_input}.")

else:
    # Default landing state.
    st.markdown("""
    <div style="text-align: center; padding: 60px 0;">
        <p style="font-size: 64px; margin-bottom: 8px;">🧬</p>
        <h2 style="color: #00b4ff; font-weight: 700;">Ready to Analyze</h2>
        <p style="color: #5a6a80; font-size: 16px; max-width: 500px; margin: 0 auto;">
            Enter a gene name in the sidebar and click <strong>Run Analysis</strong>
            to fetch variants, research papers, and AI-powered danger profiles.
        </p>
    </div>
    """, unsafe_allow_html=True)

