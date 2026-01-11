"""
AdRecon - AI Audit
Financial Reconciliation Tool for Ad Spend vs Bank Statements
"""

import streamlit as st
import pandas as pd
from logic import reconcile_data, generate_dummy_data


# Page configuration
st.set_page_config(
    page_title="AdRecon - AI Audit",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for modern styling
st.markdown("""
<style>
    /* Main container styling */
    .main .block-container {
        padding-top: 2rem;
        max-width: 1200px;
    }
    
    /* Header styling */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        text-align: center;
        box-shadow: 0 10px 40px rgba(102, 126, 234, 0.3);
    }
    
    .main-header h1 {
        color: white;
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
        text-shadow: 0 2px 4px rgba(0,0,0,0.2);
    }
    
    .main-header p {
        color: rgba(255,255,255,0.9);
        font-size: 1.1rem;
        margin-top: 0.5rem;
    }
    
    /* Card styling */
    .upload-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.08);
        border: 1px solid #e0e0e0;
        margin-bottom: 1rem;
    }
    
    /* Stats cards */
    .stat-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        text-align: center;
        box-shadow: 0 4px 20px rgba(0,0,0,0.08);
    }
    
    .stat-card.green {
        border-left: 5px solid #10b981;
    }
    
    .stat-card.red {
        border-left: 5px solid #ef4444;
    }
    
    .stat-card.blue {
        border-left: 5px solid #3b82f6;
    }
    
    .stat-number {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1f2937;
    }
    
    .stat-label {
        color: #6b7280;
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    /* Button styling */
    .stButton > button {
        width: 100%;
        border-radius: 8px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0;
        padding: 10px 24px;
        font-weight: 600;
    }
    
    /* Success message */
    .success-box {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    /* Warning message */
    .warning-box {
        background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
        color: white;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    /* Footer */
    .footer {
        text-align: center;
        color: #9ca3af;
        font-size: 0.85rem;
        margin-top: 3rem;
        padding: 1rem;
        border-top: 1px solid #e5e7eb;
    }
</style>
""", unsafe_allow_html=True)


# Header
st.markdown("""
<div class="main-header">
    <h1>💰 AdRecon - AI Audit</h1>
    <p>Intelligent Financial Reconciliation for Ad Spend</p>
</div>
""", unsafe_allow_html=True)


# Initialize session state
if 'ad_data' not in st.session_state:
    st.session_state.ad_data = None
if 'bank_data' not in st.session_state:
    st.session_state.bank_data = None


# Main content layout
col1, col2 = st.columns(2)

with col1:
    st.markdown("### 📊 Ad Spend Data")
    
    # Generate Dummy Data button
    if st.button("🎲 Generate Dummy Data", type="secondary", key="dummy"):
        ad_df, bank_df = generate_dummy_data()
        st.session_state.ad_data = ad_df
        st.session_state.bank_data = bank_df
        st.success("✅ Dummy data generated!")
    
    # File uploader for Ad Spend
    ad_file = st.file_uploader(
        "Upload Ad Spend CSV",
        type=['csv'],
        key="ad_upload",
        help="CSV with columns: Date, Amount, Platform (optional), Campaign (optional)"
    )
    
    if ad_file is not None:
        st.session_state.ad_data = pd.read_csv(ad_file)
    
    if st.session_state.ad_data is not None:
        st.dataframe(st.session_state.ad_data, use_container_width=True, height=200)

with col2:
    st.markdown("### 🏦 Bank Statement Data")
    
    # File uploader for Bank Statement
    bank_file = st.file_uploader(
        "Upload Bank Statement CSV",
        type=['csv'],
        key="bank_upload",
        help="CSV with columns: Date, Amount, Description (optional)"
    )
    
    if bank_file is not None:
        st.session_state.bank_data = pd.read_csv(bank_file)
    
    if st.session_state.bank_data is not None:
        st.dataframe(st.session_state.bank_data, use_container_width=True, height=200)


# Divider
st.markdown("---")


# Run Audit button
col_left, col_center, col_right = st.columns([1, 2, 1])

with col_center:
    run_audit = st.button(
        "🚀 Run Audit",
        type="primary",
        use_container_width=True
    )

if run_audit:
    if st.session_state.ad_data is None or st.session_state.bank_data is None:
        st.error("⚠️ Please upload both Ad Spend and Bank Statement data before running the audit.")
    else:
        with st.spinner("🔍 Analyzing transactions..."):
            # Run reconciliation
            matches, unmatched_ads, unmatched_bank = reconcile_data(
                st.session_state.ad_data,
                st.session_state.bank_data
            )
        
        # Display summary stats
        st.markdown("## 📈 Audit Summary")
        
        stat_col1, stat_col2, stat_col3, stat_col4 = st.columns(4)
        
        with stat_col1:
            st.markdown(f"""
            <div class="stat-card green">
                <div class="stat-number">{len(matches)}</div>
                <div class="stat-label">Matched</div>
            </div>
            """, unsafe_allow_html=True)
        
        with stat_col2:
            st.markdown(f"""
            <div class="stat-card red">
                <div class="stat-number">{len(unmatched_ads)}</div>
                <div class="stat-label">Unmatched Ads</div>
            </div>
            """, unsafe_allow_html=True)
        
        with stat_col3:
            st.markdown(f"""
            <div class="stat-card red">
                <div class="stat-number">{len(unmatched_bank)}</div>
                <div class="stat-label">Unmatched Bank</div>
            </div>
            """, unsafe_allow_html=True)
        
        with stat_col4:
            total = len(st.session_state.ad_data)
            match_rate = (len(matches) / total * 100) if total > 0 else 0
            st.markdown(f"""
            <div class="stat-card blue">
                <div class="stat-number">{match_rate:.1f}%</div>
                <div class="stat-label">Match Rate</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Display results in tabs
        tab1, tab2, tab3 = st.tabs([
            f"✅ Matched Transactions ({len(matches)})",
            f"❌ Unmatched Ad Spend ({len(unmatched_ads)})",
            f"❌ Unmatched Bank Entries ({len(unmatched_bank)})"
        ])
        
        with tab1:
            if len(matches) > 0:
                st.markdown("""
                <div class="success-box">
                    <strong>✅ Successfully Matched!</strong> These transactions have been reconciled.
                </div>
                """, unsafe_allow_html=True)
                st.dataframe(
                    matches,
                    use_container_width=True,
                    hide_index=True
                )
                
                # Download button for matches
                csv = matches.to_csv(index=False)
                st.download_button(
                    label="📥 Download Matches CSV",
                    data=csv,
                    file_name="matched_transactions.csv",
                    mime="text/csv"
                )
            else:
                st.info("No matches found.")
        
        with tab2:
            if len(unmatched_ads) > 0:
                st.markdown("""
                <div class="warning-box">
                    <strong>⚠️ Attention Required!</strong> These ad spend entries have no matching bank transactions.
                </div>
                """, unsafe_allow_html=True)
                st.dataframe(
                    unmatched_ads,
                    use_container_width=True,
                    hide_index=True
                )
                
                # Download button
                csv = unmatched_ads.to_csv(index=False)
                st.download_button(
                    label="📥 Download Unmatched Ads CSV",
                    data=csv,
                    file_name="unmatched_ads.csv",
                    mime="text/csv"
                )
            else:
                st.success("🎉 All ad spend entries have been matched!")
        
        with tab3:
            if len(unmatched_bank) > 0:
                st.markdown("""
                <div class="warning-box">
                    <strong>⚠️ Attention Required!</strong> These bank entries have no matching ad spend records.
                </div>
                """, unsafe_allow_html=True)
                st.dataframe(
                    unmatched_bank,
                    use_container_width=True,
                    hide_index=True
                )
                
                # Download button
                csv = unmatched_bank.to_csv(index=False)
                st.download_button(
                    label="📥 Download Unmatched Bank CSV",
                    data=csv,
                    file_name="unmatched_bank.csv",
                    mime="text/csv"
                )
            else:
                st.success("🎉 All bank entries have been matched!")


# Footer
st.markdown("""
<div class="footer">
    <p>AdRecon - AI Audit | Built with ❤️ using Streamlit</p>
</div>
""", unsafe_allow_html=True)
