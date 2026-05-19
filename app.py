# ==========================================
# FILE NAME: app.py
# ==========================================

import streamlit as st
import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import networkx as nx
import plotly.graph_objects as go
import google.generativeai as genai

# Set up the page configuration
st.set_page_config(page_title="Causal Engine Terminal", layout="wide", initial_sidebar_state="collapsed")

# --- FUNCTION TO GENERATE SYNTHETIC DATA ---
def generate_mock_data(num_records=100, num_flagged=5):
    accounts = [f"ACCT_{random.randint(10000, 99999)}" for _ in range(20)]
    data = []
    start_date = datetime.now() - timedelta(days=30)
    
    for i in range(num_records):
        origin = random.choice(accounts)
        destination = random.choice([acc for acc in accounts if acc != origin])
        amount = round(random.uniform(10.0, 5000.0), 2)
        timestamp = start_date + timedelta(
            days=random.randint(0, 30), 
            hours=random.randint(0, 23), 
            minutes=random.randint(0, 59)
        )
        
        data.append({
            "Transaction_ID": f"TXN_{1000 + i}",
            "Origin_Account": origin,
            "Destination_Account": destination,
            "Amount_USD": amount,
            "Timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "is_Flagged": False
        })
        
    df = pd.DataFrame(data)
    flagged_indices = random.sample(range(num_records), num_flagged)
    
    for idx in flagged_indices:
        df.at[idx, "is_Flagged"] = True
        df.at[idx, "Amount_USD"] = round(random.uniform(50000.0, 250000.0), 2)
        
    df = df.sort_values(by="Timestamp").reset_index(drop=True)
    return df

# ==========================================
# HEADER & GLOBAL METRICS (THE TOP STRIP)
# ==========================================
st.markdown("### 🛡️ Compliance Intelligence Causal Engine")

if 'transaction_data' not in st.session_state:
    st.session_state['transaction_data'] = None

# Top control row
ctrl_col1, ctrl_col2, ctrl_col3 = st.columns([2, 2, 4])
with ctrl_col1:
    if st.button("🚀 Generate Data Stream", type="primary", use_container_width=True):
        with st.spinner("Compiling network data..."):
            st.session_state['transaction_data'] = generate_mock_data()
with ctrl_col2:
    api_key = st.text_input("Gemini API Key:", type="password", placeholder="Enter key to unlock AI...")

st.divider()

if st.session_state['transaction_data'] is not None:
    df = st.session_state['transaction_data']
    
    # Global Metrics Strip
    met_col1, met_col2, met_col3, met_col4 = st.columns(4)
    met_col1.metric("Total Edges (Txns)", len(df))
    met_col2.metric("High-Risk Nodes", df['is_Flagged'].sum())
    met_col3.metric("Network Volume", f"${df['Amount_USD'].sum():,.2f}")
    met_col4.metric("Engine Status", "Online & Ready" if api_key else "Awaiting API Key")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Pre-build graph structure to allow traversal in both columns
    G = nx.from_pandas_edgelist(
        df, source='Origin_Account', target='Destination_Account', 
        edge_attr=['Amount_USD', 'is_Flagged', 'Transaction_ID'], create_using=nx.DiGraph()
    )
    
    # ==========================================
    # THE SPLIT-PANE WORKSPACE
    # ==========================================
    pane_left, pane_right = st.columns([1, 2.5], gap="large")
    
    # ------------------------------------------
    # LEFT PANE: THE QUEUE & LEDGER
    # ------------------------------------------
    with pane_left:
        st.markdown("#### 📋 Investigation Queue")
        
        flagged_df = df[df['is_Flagged'] == True]
        flagged_txns = flagged_df['Transaction_ID'].tolist()
        
        selected_txn = st.selectbox("Select Target Alert:", flagged_txns if flagged_txns else ["No alerts found"])
        
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("#### 🗄️ Raw Ledger")
        
        def highlight_flagged(row):
            if row['Transaction_ID'] == selected_txn:
                return ['background-color: rgba(255, 75, 75, 0.4); font-weight: bold;'] * len(row)
            elif row['is_Flagged']:
                return ['background-color: rgba(255, 75, 75, 0.15)'] * len(row)
            return [''] * len(row)

        st.dataframe(
            df.style.apply(highlight_flagged, axis=1),
            use_container_width=True,
            hide_index=True,
            height=400 
        )

    # ------------------------------------------
    # RIGHT PANE: DYNAMIC GRAPH CANVAS & AI REPORT
    # ------------------------------------------
    with pane_right:
        st.markdown("#### 🕸️ Causal Topology Map")
        
        # Pull transactional details for graph highlighting
        if flagged_txns and selected_txn != "No alerts found":
            target_data = flagged_df[flagged_df['Transaction_ID'] == selected_txn].iloc[0]
            target_origin = target_data['Origin_Account']
            target_dest = target_data['Destination_Account']
            
            # Map out exact causal pathways
            upstream_nodes = [edge[0] for edge in G.in_edges(target_origin)]
            downstream_nodes = [edge[1] for edge in G.out_edges(target_dest)]
        else:
            target_origin, target_dest = None, None
            upstream_nodes, downstream_nodes = [], []

        with st.spinner("Calculating subgraph vectors..."):
            pos = nx.spring_layout(G, k=0.5, iterations=50, seed=42) # Fixed seed keeps layout stable when switching alerts
            fig = go.Figure()

            # 1. DRAW EDGES
            for edge in G.edges(data=True):
                x0, y0 = pos[edge[0]]
                x1, y1 = pos[edge[1]]
                
                # Dynamic highlighting rules for paths
                if edge[2]['Transaction_ID'] == selected_txn:
                    edge_color = 'rgba(255, 75, 75, 1.0)' # High-intensity neon red for primary threat edge
                    edge_width = 4
                elif edge[2]['is_Flagged']:
                    edge_color = 'rgba(255, 75, 75, 0.4)' # Soft red for other general threats
                    edge_width = 2
                elif edge[0] in upstream_nodes and edge[1] == target_origin:
                    edge_color = 'rgba(252, 160, 65, 0.6)' # Orange for feeding lines
                    edge_width = 1.5
                elif edge[0] == target_dest and edge[1] in downstream_nodes:
                    edge_color = 'rgba(0, 196, 170, 0.6)' # Teal for exit lines
                    edge_width = 1.5
                else:
                    edge_color = 'rgba(80, 80, 80, 0.15)' # Heavily faded grey for unrelated nodes
                    edge_width = 0.5
                    
                fig.add_trace(go.Scatter(
                    x=[x0, x1, None], y=[y0, y1, None],
                    line=dict(width=edge_width, color=edge_color),
                    hoverinfo='none', mode='lines', showlegend=False
                ))

            # 2. DRAW NODES
            node_x, node_y, node_text, node_size, node_colors = [], [], [], [], []
            for node in G.nodes():
                node_x.append(pos[node][0])
                node_y.append(pos[node][1])
                degree = G.degree(node)
                node_size.append(16 + (degree * 1.5))
                node_text.append(f"Account: {node}<br>Network Degree: {degree}")
                
                # Dynamic highlighting rules for node entities
                if node == target_origin or node == target_dest:
                    node_colors.append('#FF4B4B') # Neon Red for targets
                elif node in upstream_nodes:
                    node_colors.append('#FCA041') # Orange for upstream origins
                elif node in downstream_nodes:
                    node_colors.append('#00C4AA') # Teal for downstream destinations
                else:
                    node_colors.append('#262730') # Dark slate background fill for passive nodes

            fig.add_trace(go.Scatter(
                x=node_x, y=node_y, mode='markers+text',
                text=[n.split('_')[1] for n in G.nodes()], 
                textposition="bottom center", hovertext=node_text, hoverinfo='text',
                marker=dict(
                    showscale=False, color=node_colors, size=node_size, 
                    line_width=2, line_color=['white' if c != '#262730' else '#555555' for c in node_colors]
                ),
                showlegend=False
            ))

            fig.update_layout(
                hovermode='closest', margin=dict(b=0, l=0, r=0, t=0),
                plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                height=380
            )
            st.plotly_chart(fig, use_container_width=True)
            
        # Legend guide for the interviewer
        st.markdown("<p style='text-align: center; font-size: 0.85rem; color: #888888;'>"
                    "<span style='color: #FF4B4B; font-weight: bold;'>■</span> Flagged Entities &nbsp;&nbsp;&nbsp;&nbsp;"
                    "<span style='color: #FCA041; font-weight: bold;'>■</span> Upstream Layer &nbsp;&nbsp;&nbsp;&nbsp;"
                    "<span style='color: #00C4AA; font-weight: bold;'>■</span> Downstream Targets</p>", 
                    unsafe_allow_html=True)
        
        # --- AI INVESTIGATOR BLOCK ---
        st.markdown("#### 🤖 Live Intelligence Report")
        
        if api_key and flagged_txns and selected_txn != "No alerts found":
            if st.button("🔍 Execute Trace & Generate Report", type="primary", use_container_width=True):
                with st.spinner("Traversing subgraph metrics and contacting Gemini API..."):
                    genai.configure(api_key=api_key)
                    model = genai.GenerativeModel('gemini-1.5-flash') 
                    
                    prompt = f"""
                    You are an expert financial compliance AI. Analyze this specific flagged transaction and its causal network topology.
                    
                    Flagged Transaction Data:
                    - ID: {selected_txn}
                    - Amount: ${target_data['Amount_USD']:,.2f}
                    - Sender: {target_origin}
                    - Receiver: {target_dest}

                    Network Traversal Data:
                    - Upstream Feeding Accounts (Sent money to Sender): {upstream_nodes}
                    - Downstream Exit Accounts (Received money from Receiver): {downstream_nodes}

                    Based on this structural data, write a highly professional, 3-bullet-point root cause analysis. 
                    Focus on the layout patterns (e.g., if multiple upstream nodes are funneling into the sender, or if the receiver is distributing out). Keep it brief, factual, and highly authoritative.
                    """

                    try:
                        response = model.generate_content(prompt)
                        st.info(f"**Structural Trace Context:** {len(upstream_nodes)} nodes upstream ➔ 🚨 Primary Target ({selected_txn}) ➔ {len(downstream_nodes)} nodes downstream")
                        st.markdown(response.text)
                    except Exception as e:
                        st.error(f"API Error. Check your key. Details: {e}")
        elif not api_key:
            st.warning("⚠️ Provide a Gemini API key at the top of the screen to enable live reporting.")
        else:
            st.success("No flagged alerts requiring investigation.")

else:
    st.info("System idle. Click 'Generate Data Stream' to initialize the engine.")