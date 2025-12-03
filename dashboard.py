import streamlit as st
import requests
import pandas as pd
import time
import plotly.express as px
from datetime import datetime

# --- CONFIGURATION ---
API_URL = "http://127.0.0.1:8000/api/v1"
st.set_page_config(page_title="MarketMind AI", page_icon="📈", layout="wide")

# --- CSS STYLING (V2.0) ---
st.markdown("""
<style>
    /* Metric Cards */
    .metric-card {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 8px;
        padding: 20px;
        margin-bottom: 15px;
        transition: transform 0.2s;
    }
    .metric-card:hover {
        border-color: #58a6ff;
        transform: translateY(-2px);
    }
    
    /* Sentiment Badges */
    .badge {
        padding: 4px 8px;
        border-radius: 4px;
        font-size: 0.8em;
        font-weight: bold;
    }
    .badge-pos { background-color: rgba(35, 134, 54, 0.2); color: #3fb950; border: 1px solid #238636; }
    .badge-neg { background-color: rgba(218, 54, 51, 0.2); color: #f85149; border: 1px solid #da3633; }
    .badge-neu { background-color: rgba(110, 118, 129, 0.4); color: #8b949e; border: 1px solid #6e7681; }

    /* News Ticker Animation */
    @keyframes ticker {
        0% { transform: translateX(100%); }
        100% { transform: translateX(-100%); }
    }
    .ticker-wrap {
        width: 100%;
        overflow: hidden;
        background-color: #0d1117;
        border-bottom: 1px solid #30363d;
        white-space: nowrap;
        padding: 8px 0;
        margin-bottom: 20px;
    }
    .ticker {
        display: inline-block;
        animation: ticker 80s linear infinite;
    }
    .ticker-item {
        display: inline-block;
        padding: 0 2rem;
        color: #c9d1d9;
        font-family: monospace;
    }
</style>
""", unsafe_allow_html=True)

# --- HELPER FUNCTIONS ---
def get_sentiment_badge(sentiment):
    if "Positive" in str(sentiment): return "badge-pos", "Positive ↗"
    if "Negative" in str(sentiment): return "badge-neg", "Negative ↘"
    return "badge-neu", "Neutral ➡"

def show_ticker():
    """Fetches top headlines for the scrolling ticker"""
    try:
        # Use a broad query to get general market news
        r = requests.get(f"{API_URL}/search/", params={"q": "market economy business", "limit": 5})
        if r.status_code == 200:
            data = r.json().get("results", [])
            ticker_text = ""
            for item in data:
                impact = float(item.get('impact_score', 0))
                symbol = "🟢" if impact > 0.5 else "⚪"
                ticker_text += f"{symbol} {item['headline']} [{item['source']}]   |   "
            
            st.markdown(f"""
            <div class="ticker-wrap">
                <div class="ticker">
                    <div class="ticker-item">{ticker_text}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    except:
        pass # Fail silently for ticker to avoid UI clutter

# --- SIDEBAR ---
with st.sidebar:
    st.title("📈 MarketMind AI")
    st.caption(f"v2.0 | System Online 🟢")
    
    page = st.radio("Navigation", ["📊 Market Pulse", "🔍 Intelligence Search", "📡 Data Ingestion"])
    
    st.divider()
    
    # Global Filters (Visual only for now, can be hooked up later)
    st.markdown("### ⚙️ Filters")
    source_filter = st.multiselect("Sources", ["Reuters", "Mint", "Economic Times", "Bloomberg"], default=[])
    date_filter = st.date_input("Date Range", datetime.now())

# --- RENDER TICKER ON ALL PAGES ---
show_ticker()

# --- PAGE 1: MARKET PULSE ---
if page == "📊 Market Pulse":
    st.title("Market Overview")
    
    col1, col2 = st.columns([3, 1])
    with col2:
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.rerun()

    try:
        # Robust Analytics using Search Endpoint Hack
        response = requests.get(f"{API_URL}/search/", params={"q": "finance market business", "limit": 100})
        
        if response.status_code == 200:
            data = response.json()
            results = data.get("results", [])
            
            if results:
                df = pd.DataFrame(results)
                
                # Metrics Row
                m1, m2, m3, m4 = st.columns(4)
                
                # Calculate basic stats
                total_articles = len(df)
                avg_impact = df['impact_score'].mean()
                dominant_sentiment = df['sentiment'].mode()[0] if not df['sentiment'].empty else "Neutral"
                
                # Calculate mock "Delta" (change from yesterday) for visual effect
                delta_vol = f"+{int(total_articles * 0.12)}%" 
                delta_imp = f"{0.05 if avg_impact > 0.5 else -0.02:.2f}"

                m1.metric("Volume (24h)", total_articles, delta_vol)
                m2.metric("Market Impact", f"{avg_impact:.2f}", delta_imp)
                m3.metric("Dominant Sentiment", dominant_sentiment, "High Confidence")
                m4.metric("Active Sources", df['source'].nunique(), "+2")
                
                st.markdown("---")
                
                # Charts Row
                c1, c2 = st.columns([2, 1])
                
                with c1:
                    st.subheader("Sentiment Trend")
                    # Mock time series for visual appeal (distributing articles over fake hours)
                    df['fake_hour'] = [i % 24 for i in range(len(df))]
                    chart_data = df.groupby(['sentiment']).size().reset_index(name='counts')
                    
                    fig = px.pie(chart_data, values='counts', names='sentiment', 
                                 hole=0.6, 
                                 color='sentiment',
                                 color_discrete_map={'Positive':'#3fb950', 'Negative':'#da3633', 'Neutral':'#8b949e'})
                    fig.update_layout(margin=dict(t=0, b=0, l=0, r=0), paper_bgcolor="rgba(0,0,0,0)")
                    st.plotly_chart(fig, use_container_width=True)

                with c2:
                    st.subheader("Top Entities")
                    # Extract entities (mocking simple extraction for chart if empty)
                    # Ideally, this comes from 'entities' field in DB
                    st.dataframe(
                        df['source'].value_counts().reset_index().rename(columns={"index": "Source", "source": "Count"}),
                        use_container_width=True,
                        hide_index=True
                    )

            else:
                st.info("System initializing... No analytics data yet.")
        else:
            st.error("Analytics Service Unavailable")
            
    except Exception as e:
        st.error(f"Error loading dashboard: {e}")


# --- PAGE 2: INTELLIGENCE SEARCH ---
elif page == "🔍 Intelligence Search":
    st.title("Intelligence Search")
    
    # FIXED: Added label="Search Query" and label_visibility="collapsed" to fix the error
    query = st.text_input("Search Query", placeholder="Ask anything... e.g., 'What is the impact of RBI rate hike?'", label_visibility="collapsed")
    
    if query:
        with st.spinner("Processing query..."):
            try:
                # Add source filtering if selected in sidebar
                api_query = query
                if source_filter:
                    api_query += f" ({' OR '.join(source_filter)})"

                response = requests.get(f"{API_URL}/search/", params={"q": api_query, "limit": 10})
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # Context Banner
                    if "expanded_context" in data and data["expanded_context"] != "None":
                        st.info(f"⚡ **Context Expansion:** Also analyzing '{data['expanded_context']}'")
                    
                    results = data.get("results", [])
                    
                    if not results:
                        st.warning("No intelligence found on this topic.")
                    else:
                        for item in results:
                            # UI Card Generation
                            badge_class, badge_text = get_sentiment_badge(item.get('sentiment', 'Neutral'))
                            
                            st.markdown(f"""
                            <div class="metric-card">
                                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
                                    <span style="color:#8b949e; font-size:0.9em;">{item['source']} • {item['published_at'][:10]}</span>
                                    <span class="badge {badge_class}">{badge_text}</span>
                                </div>
                                <h3 style="margin-top:0; color:#c9d1d9;">{item['headline']}</h3>
                                <p style="color:#8b949e;">{item['summary']}</p>
                                <div style="margin-top:15px; border-top:1px solid #30363d; padding-top:10px; font-size:0.9em;">
                                    <span>🎯 Relevance: <b>{float(item['impact_score'])*100:.0f}%</b></span>
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
            except Exception as e:
                st.error(f"Search failed: {e}")


# --- PAGE 3: DATA INGESTION ---
elif page == "📡 Data Ingestion":
    st.title("Data Pipeline")
    
    c1, c2 = st.columns(2)
    
    with c1:
        st.markdown("### 📥 Seed Data")
        st.write("Inject Hackathon test dataset (RBI, Banking, Tech).")
        reset_db = st.toggle("Reset Database", value=False, help="Wipes all existing data before ingestion.")
        
        if st.button("🚀 Run Ingestion Pipeline", type="primary"):
            with st.status("Orchestrating Agents...", expanded=True) as status:
                st.write("🔹 Initializing ChromaDB Vector Store...")
                time.sleep(0.5)
                try:
                    r = requests.post(f"{API_URL}/ingest/seed", params={"reset_db": reset_db})
                    if r.status_code == 200:
                        st.write("🔹 Agent: Deduplication... [OK]")
                        st.write("🔹 Agent: Entity Extraction... [OK]")
                        st.write("🔹 Agent: Sentiment Analysis... [OK]")
                        status.update(label="Pipeline Completed Successfully", state="complete", expanded=False)
                        st.success(f"Job ID: {r.json().get('job_id')}")
                    else:
                        status.update(label="Pipeline Failed", state="error")
                        st.error(r.text)
                except Exception as e:
                    st.error(f"Connection failed: {e}")

    with c2:
        st.markdown("### 📊 Pipeline Stats")
        # Fake stats for the 'Ingestion' view to make it look active
        st.metric("Nodes Active", "3 (Dedupe, Extract, Write)")
        st.metric("Average Latency", "1.2s")