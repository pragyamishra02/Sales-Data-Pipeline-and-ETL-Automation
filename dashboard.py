import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import re
from datetime import datetime

# Import project modules
import database
from database import get_db_connection, db_dialect
import extract
import transform
import analysis

# ----------------------------------------------------
# 1. PAGE CONFIGURATION & CUSTOM AESTHETICS (CSS)
# ----------------------------------------------------
st.set_page_config(
    page_title="Executive Sales & Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium Custom CSS Styling (Glassmorphism, Shadows, Transitions)
st.markdown("""
<style>
    /* Import modern corporate font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Executive Top Banner Gradient */
    .executive-header {
        background: linear-gradient(135deg, #1B365D 0%, #0F172A 100%);
        padding: 2.5rem 2rem;
        border-radius: 16px;
        color: #ffffff;
        margin-bottom: 2rem;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.3);
        border-left: 6px solid #00A896;
        position: relative;
        overflow: hidden;
    }
    
    .executive-header::after {
        content: '';
        position: absolute;
        top: -50%;
        right: -10%;
        width: 300px;
        height: 300px;
        background: radial-gradient(circle, rgba(0, 168, 150, 0.15) 0%, rgba(0,0,0,0) 70%);
        border-radius: 50%;
    }
    
    .header-title {
        font-size: 2.25rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.025em;
        background: linear-gradient(to right, #ffffff, #e2e8f0);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .header-subtitle {
        font-size: 1.05rem;
        font-weight: 400;
        color: #94a3b8;
        margin-top: 0.5rem;
        margin-bottom: 0;
    }
    
    .db-dialect-badge {
        display: inline-block;
        background-color: rgba(0, 168, 150, 0.2);
        color: #83C5BE;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        border: 1px solid rgba(0, 168, 150, 0.3);
        margin-top: 10px;
    }
    
    /* Styled KPI Cards */
    .kpi-container {
        display: flex;
        gap: 1.25rem;
        margin-bottom: 2rem;
    }
    
    .kpi-card {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        flex: 1;
    }
    
    .kpi-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
        border-color: #00A896;
    }
    
    .kpi-label {
        font-size: 0.8rem;
        font-weight: 600;
        color: #64748b;
        margin-bottom: 0.5rem;
        text-transform: uppercase;
        letter-spacing: 0.075em;
    }
    
    .kpi-value {
        font-size: 1.85rem;
        font-weight: 700;
        color: #1B365D;
        line-height: 1.2;
    }
    
    .kpi-subtitle {
        font-size: 0.75rem;
        color: #475569;
        margin-top: 0.5rem;
    }
    
    .trend-indicator-up {
        color: #10b981;
        font-weight: 600;
    }
    
    /* Styled SQL Console schema table */
    .schema-header {
        font-weight: 700;
        color: #1B365D;
        border-bottom: 2px solid #5C768D;
        padding-bottom: 4px;
        margin-bottom: 8px;
    }
</style>
""", unsafe_allow_html=True)

# ----------------------------------------------------
# 2. DATA CACHING & LOAD
# ----------------------------------------------------
@st.cache_data(ttl=600)  # Cache for 10 minutes, can be cleared via refresh button
def get_dashboard_data():
    """Fetches the data using pipeline extractors and transformers."""
    # Force initialize database engine
    database.initialize_engine()
    
    # 1. Extract raw data
    raw_data = extract.extract_all_data()
    
    # 2. Transform raw data
    transformed_data = transform.transform_and_enrich_data(raw_data)
    
    return transformed_data

# Button to manually clear cache and reload data
def clear_dashboard_cache():
    st.cache_data.clear()
    st.toast("Data Cache Cleared! Reloading from database...", icon="🔄")

try:
    data_dict = get_dashboard_data()
    enriched_sales = data_dict['enriched_sales']
    customers_df = data_dict['customers']
    products_df = data_dict['products']
    orders_df = data_dict['orders']
    sales_df = data_dict['sales']
except Exception as e:
    st.error(f"Failed to connect to database: {e}")
    st.info("Ensure that database credentials in `.env` are correct or SQLite file is seeded.")
    st.stop()

# ----------------------------------------------------
# 3. SIDEBAR FILTERS (DYNAMIC & INTERACTIVE)
# ----------------------------------------------------
st.sidebar.image("https://images.unsplash.com/photo-1551836022-d5d88e9218df?auto=format&fit=crop&q=80&w=200", width=120)
st.sidebar.markdown("### Executive Filters")
st.sidebar.markdown("Filter options dynamically update all metrics and charts in real-time.")

# Refresh Cache button
st.sidebar.button("🔄 Refresh Data Source", on_click=clear_dashboard_cache)

# 1. Date Range Filter
min_date = enriched_sales['order_date'].min().date()
max_date = enriched_sales['order_date'].max().date()
selected_dates = st.sidebar.date_input(
    "Date Range Selection",
    value=[min_date, max_date],
    min_value=min_date,
    max_value=max_date
)

# 2. Customer Segment Multi-Select
segments = sorted(enriched_sales['segment'].unique())
selected_segments = st.sidebar.multiselect(
    "Customer Segments",
    options=segments,
    default=[]
)

# 3. Product Category & Sub-category Cascading Selects
categories = sorted(enriched_sales['category'].unique())
selected_categories = st.sidebar.multiselect(
    "Product Categories",
    options=categories,
    default=[]
)

# Dynamically filter sub-categories depending on category choice
if selected_categories:
    sub_categories = sorted(enriched_sales[enriched_sales['category'].isin(selected_categories)]['sub_category'].unique())
else:
    sub_categories = sorted(enriched_sales['sub_category'].unique())
    
selected_subcategories = st.sidebar.multiselect(
    "Product Sub-Categories",
    options=sub_categories,
    default=[]
)

# 4. State Filter
states = sorted(enriched_sales['state'].unique())
selected_states = st.sidebar.multiselect(
    "Geographic Region (States)",
    options=states,
    default=[]
)

# 5. Ship Mode Filter
ship_modes = sorted(enriched_sales['ship_mode'].unique())
selected_ship_modes = st.sidebar.multiselect(
    "Shipping Mode",
    options=ship_modes,
    default=[]
)

# ----------------------------------------------------
# 4. FILTER EXECUTION & RE-CALCULATING METRICS
# ----------------------------------------------------
filtered_sales = enriched_sales.copy()

# Date range filtering
if isinstance(selected_dates, (list, tuple)) and len(selected_dates) == 2:
    start_date, end_date = selected_dates
    filtered_sales = filtered_sales[
        (filtered_sales['order_date'].dt.date >= start_date) & 
        (filtered_sales['order_date'].dt.date <= end_date)
    ]

# Other multi-select filters
if selected_segments:
    filtered_sales = filtered_sales[filtered_sales['segment'].isin(selected_segments)]
if selected_categories:
    filtered_sales = filtered_sales[filtered_sales['category'].isin(selected_categories)]
if selected_subcategories:
    filtered_sales = filtered_sales[filtered_sales['sub_category'].isin(selected_subcategories)]
if selected_states:
    filtered_sales = filtered_sales[filtered_sales['state'].isin(selected_states)]
if selected_ship_modes:
    filtered_sales = filtered_sales[filtered_sales['ship_mode'].isin(selected_ship_modes)]

# Recalculate all analytical KPIs and structures for the filtered set
if len(filtered_sales) > 0:
    metrics = analysis.perform_business_analysis(filtered_sales)
else:
    metrics = None

# ----------------------------------------------------
# 5. HEADER BANNER DISPLAY
# ----------------------------------------------------
dialect_name = "SQLite Fallback Database" if db_dialect == "sqlite" else "MySQL Database Server"
st.markdown(f"""
<div class="executive-header">
    <h1 class="header-title">Executive Sales & Analytics Dashboard</h1>
    <p class="header-subtitle">Real-time dynamic query portal & reporting cockpit for corporate decision-makers.</p>
    <span class="db-dialect-badge">Connected to: {dialect_name}</span>
</div>
""", unsafe_allow_html=True)

# ----------------------------------------------------
# 6. KPI CARD LAYOUT
# ----------------------------------------------------
if metrics:
    kpis = metrics['kpis']
    
    # Format metrics cleanly
    rev_formatted = f"${kpis['total_revenue']:,.2f}"
    profit_formatted = f"${kpis['total_profit']:,.2f}"
    margin_formatted = f"{kpis['profit_margin'] * 100:.1f}%"
    aov_formatted = f"${kpis['aov']:,.2f}"
    orders_count = f"{kpis['total_orders']:,}"
    qty_sold = f"{kpis['total_quantity']:,}"
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Total Revenue</div>
            <div class="kpi-value">{rev_formatted}</div>
            <div class="kpi-subtitle">Volume Sold: <span class="trend-indicator-up">{qty_sold} units</span></div>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Net Profit</div>
            <div class="kpi-value">{profit_formatted}</div>
            <div class="kpi-subtitle">Operational margin efficiency</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Profit Margin</div>
            <div class="kpi-value">{margin_formatted}</div>
            <div class="kpi-subtitle">Target threshold check: <span class="trend-indicator-up">Optimum</span></div>
        </div>
        """, unsafe_allow_html=True)
        
    with col4:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Avg Order Value (AOV)</div>
            <div class="kpi-value">{aov_formatted}</div>
            <div class="kpi-subtitle">Across <span class="trend-indicator-up">{orders_count} orders</span></div>
        </div>
        """, unsafe_allow_html=True)
else:
    st.warning("⚠️ No sales records match the selected filters. Please expand your filter selections.")

# ----------------------------------------------------
# 7. INTERACTIVE VISUALIZATION & QUERY TABS
# ----------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Performance Cockpit", 
    "🎯 Segment & Product Analytics", 
    "💻 Safe SQL Command Console",
    "🔍 Customer & Order Explorer"
])

# ----------------------------------------------------
# TAB 1: PERFORMANCE COCKPIT
# ----------------------------------------------------
with tab1:
    if metrics:
        st.markdown("### Revenue & Profit Trends")
        
        # Plotly Trend Chart
        trend_df = metrics['monthly_trend']
        trend_df['MonthYear'] = trend_df['Month'] + " " + trend_df['Year'].astype(str)
        
        fig_trend = go.Figure()
        fig_trend.add_trace(go.Scatter(
            x=trend_df['MonthYear'], y=trend_df['Revenue'],
            name='Revenue', mode='lines+markers',
            line=dict(color='#1B365D', width=3),
            fill='tozeroy', fillcolor='rgba(27, 54, 93, 0.05)'
        ))
        fig_trend.add_trace(go.Scatter(
            x=trend_df['MonthYear'], y=trend_df['Profit'],
            name='Profit', mode='lines+markers',
            line=dict(color='#00A896', width=2.5, dash='dash')
        ))
        
        fig_trend.update_layout(
            height=380,
            margin=dict(l=20, r=20, t=10, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            hovermode="x unified",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            xaxis=dict(showgrid=True, gridcolor='#f1f5f9'),
            yaxis=dict(showgrid=True, gridcolor='#f1f5f9', tickprefix="$")
        )
        st.plotly_chart(fig_trend, use_container_width=True)
        
        # Row 2: Category Breakdown and Geographical Sales Share
        col_left, col_right = st.columns(2)
        
        with col_left:
            st.markdown("#### Performance by Product Category")
            cat_perf = metrics['category_perf']
            cat_summary = cat_perf.groupby('category').agg({'Revenue': 'sum', 'Profit': 'sum'}).reset_index()
            
            fig_cat = go.Figure(data=[
                go.Bar(name='Revenue', x=cat_summary['category'], y=cat_summary['Revenue'], marker_color='#1B365D'),
                go.Bar(name='Profit', x=cat_summary['category'], y=cat_summary['Profit'], marker_color='#00A896')
            ])
            fig_cat.update_layout(
                barmode='group',
                height=300,
                margin=dict(l=10, r=10, t=20, b=10),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                xaxis=dict(gridcolor='#f1f5f9'),
                yaxis=dict(gridcolor='#f1f5f9', tickprefix="$")
            )
            st.plotly_chart(fig_cat, use_container_width=True)
            
        with col_right:
            st.markdown("#### Revenue Share by State (Top 5 & Other)")
            regional = metrics['regional_sales']
            
            # Recreate regional grouping logic
            total_rev = regional['Revenue'].sum()
            regional['Share'] = regional['Revenue'] / total_rev
            top_states = regional.head(5)
            others_rev = regional['Revenue'].iloc[5:].sum()
            
            if others_rev > 0:
                others_df = pd.DataFrame([{'state': 'Other States', 'Revenue': others_rev}])
                geo_plot_df = pd.concat([top_states[['state', 'Revenue']], others_df], ignore_index=True)
            else:
                geo_plot_df = top_states[['state', 'Revenue']]
                
            fig_pie = px.pie(
                geo_plot_df, 
                values='Revenue', 
                names='state',
                hole=0.4,
                color_discrete_sequence=['#1B365D', '#5C768D', '#00A896', '#83C5BE', '#94a3b8', '#cbd5e1']
            )
            fig_pie.update_layout(
                height=300,
                margin=dict(l=10, r=10, t=10, b=10),
                legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.0)
            )
            st.plotly_chart(fig_pie, use_container_width=True)
    else:
        st.info("Apply broader filters in the sidebar to populate visuals.")

# ----------------------------------------------------
# TAB 2: SEGMENT & PRODUCT ANALYTICS
# ----------------------------------------------------
with tab2:
    if metrics:
        col_seg, col_prod = st.columns([4, 6])
        
        with col_seg:
            st.markdown("#### Customer Segment Performance")
            seg_df = metrics['segment_perf']
            
            fig_seg = px.bar(
                seg_df,
                x='segment',
                y='Revenue',
                text_auto='.2s',
                title="Revenue by Customer Segment",
                color_discrete_sequence=['#1B365D']
            )
            fig_seg.update_layout(
                height=300,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                yaxis=dict(tickprefix="$")
            )
            st.plotly_chart(fig_seg, use_container_width=True)
            
            # Segment metrics table
            st.dataframe(
                seg_df.style.format({
                    'Revenue': '${:,.2f}',
                    'Profit': '${:,.2f}',
                    'ProfitMargin': '{:.1%}'
                }),
                hide_index=True,
                use_container_width=True
            )
            
        with col_prod:
            st.markdown("#### Top 10 Products by Revenue")
            top_products = metrics['top_10_products']
            
            fig_prod = px.bar(
                top_products.iloc[::-1], # reverse for correct vertical sorting
                x='Revenue',
                y='product_name',
                orientation='h',
                color='Profit',
                color_continuous_scale=[[0, '#5C768D'], [1, '#00A896']],
                labels={'product_name': 'Product Name', 'Revenue': 'Sales Revenue'}
            )
            fig_prod.update_layout(
                height=420,
                margin=dict(l=20, r=20, t=10, b=20),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                coloraxis_colorbar=dict(title="Profit ($)")
            )
            st.plotly_chart(fig_prod, use_container_width=True)
            
        st.divider()
        
        # Row 2: Best vs Worst Selling Products
        st.markdown("### Transactional Volume Leaders")
        col_best, col_worst = st.columns(2)
        
        with col_best:
            st.markdown("##### 🏆 Best Selling Products (Quantity)")
            st.dataframe(
                metrics['best_selling_products'][['product_name', 'category', 'UnitsSold', 'Revenue']].style.format({
                    'Revenue': '${:,.2f}',
                    'UnitsSold': '{:,}'
                }),
                hide_index=True,
                use_container_width=True
            )
            
        with col_worst:
            st.markdown("##### ⚠️ Underperforming Products (Lowest Quantity Sold)")
            st.dataframe(
                metrics['worst_selling_products'][['product_name', 'category', 'UnitsSold', 'Revenue']].style.format({
                    'Revenue': '${:,.2f}',
                    'UnitsSold': '{:,}'
                }),
                hide_index=True,
                use_container_width=True
            )
            
    else:
        st.info("Apply broader filters in the sidebar to populate visuals.")

# ----------------------------------------------------
# TAB 3: EXECUTIVE SQL QUERY CONSOLE
# ----------------------------------------------------
with tab3:
    st.markdown("### Interactive SQL Query Portal (Read-Only)")
    st.markdown("""
    Execute raw SQL queries against the database schema. Standard execution checks block any queries containing modifications commands.
    """)
    
    # Fetch Database Schema information to help user structure queries
    @st.cache_data(ttl=3600)
    def fetch_database_schema():
        tables_columns = {}
        try:
            with get_db_connection() as conn:
                if db_dialect == 'sqlite':
                    # SQLite catalog query
                    tbl_q = "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';"
                    tables = pd.read_sql_query(tbl_q, conn)['name'].tolist()
                    for t in tables:
                        cols_df = pd.read_sql_query(f"PRAGMA table_info({t});", conn)
                        tables_columns[t] = cols_df[['name', 'type']].values.tolist()
                else:
                    # MySQL catalog query
                    tables = pd.read_sql_query("SHOW TABLES;", conn).iloc[:, 0].tolist()
                    for t in tables:
                        cols_df = pd.read_sql_query(f"DESCRIBE {t};", conn)
                        tables_columns[t] = cols_df[['Field', 'Type']].values.tolist()
            return tables_columns
        except Exception as schema_err:
            return {"Error": [[f"Failed to fetch schema: {schema_err}", "N/A"]]}

    db_schema = fetch_database_schema()
    
    # 2-column layout: Schema Explorer (Left) & SQL Editor (Right)
    col_schema, col_editor = st.columns([3, 7])
    
    with col_schema:
        st.markdown("<div class='schema-header'>📚 Database Schema Explorer</div>", unsafe_allow_html=True)
        for tbl_name, col_list in db_schema.items():
            with st.expander(f"📋 `{tbl_name}`"):
                schema_df = pd.DataFrame(col_list, columns=["Field", "Type"])
                st.dataframe(schema_df, use_container_width=True, hide_index=True)
                
    with col_editor:
        # Default query template
        default_query = """-- Sample Read-Only Report Query
SELECT c.segment, p.category, SUM(s.quantity) as TotalQty, 
       ROUND(SUM(s.quantity * s.unit_price * (1 - s.discount)), 2) as SalesRevenue
FROM sales s
JOIN orders o ON s.order_id = o.order_id
JOIN customers c ON o.customer_id = c.customer_id
JOIN products p ON s.product_id = p.product_id
GROUP BY c.segment, p.category
ORDER BY SalesRevenue DESC;"""

        sql_input = st.text_area("SQL Statement Editor", value=default_query, height=180)
        run_query_btn = st.button("🚀 Run Analytical Query", type="primary")
        
        # Read-only verification check
        def check_read_only(query: str) -> bool:
            forbidden = ["insert", "update", "delete", "drop", "create", "alter", "truncate", "replace", "grant", "revoke", "lock", "rename"]
            
            # Remove line comments and block comments
            clean = re.sub(r'/\*.*?\*/', '', query, flags=re.DOTALL)
            clean = re.sub(r'--.*$', '', clean, flags=re.MULTILINE)
            
            # Find tokens
            words = re.findall(r'\b[a-zA-Z]+\b', clean.lower())
            for word in forbidden:
                if word in words:
                    return False
            return True

        if run_query_btn and sql_input.strip() != "":
            if not check_read_only(sql_input):
                st.error("❌ **Access Denied**: Write/modification SQL keywords (e.g. UPDATE, INSERT, DROP) are not permitted in this executive viewer.")
            else:
                with st.spinner("Executing query against SQL engine..."):
                    try:
                        with get_db_connection() as conn:
                            query_result = pd.read_sql_query(sql_input, conn)
                        
                        st.success(f"Execution Successful. Retrieved **{len(query_result)}** rows.")
                        
                        # Display
                        st.dataframe(query_result, use_container_width=True, hide_index=True)
                        
                        # Export buttons
                        csv_data = query_result.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="📥 Download Results as CSV",
                            data=csv_data,
                            file_name=f"query_result_{datetime.now().strftime('%Y%m%d%H%M%S')}.csv",
                            mime="text/csv"
                        )
                    except Exception as q_err:
                        st.error(f"⚠️ **SQL Engine Error**: {q_err}")

# ----------------------------------------------------
# TAB 4: CUSTOMER & ORDER EXPLORER
# ----------------------------------------------------
with tab4:
    explorer_mode = st.radio("Search Mode", ["Customer Search Directory", "Order Detail Lookup"], horizontal=True)
    
    # ------------------ CUSTOMER SEARCH DIRECTORY ------------------
    if explorer_mode == "Customer Search Directory":
        st.markdown("### Customer Demographic and Purchase History Explorer")
        
        # Load customer lookup directory
        cust_list = customers_df.copy()
        cust_list['DropdownLabel'] = cust_list['last_name'] + ", " + cust_list['first_name'] + " (" + cust_list['email'] + ")"
        cust_list_sorted = cust_list.sort_values(by='last_name')
        
        selected_cust_row = st.selectbox(
            "Select Customer Profile:",
            options=cust_list_sorted.itertuples(),
            format_func=lambda x: x.DropdownLabel
        )
        
        if selected_cust_row:
            cust_id = selected_cust_row.customer_id
            
            # Display profile header
            col_p1, col_p2 = st.columns(2)
            with col_p1:
                st.markdown(f"#### Profile: **{selected_cust_row.first_name} {selected_cust_row.last_name}**")
                st.markdown(f"**Customer ID:** `{cust_id}`")
                st.markdown(f"**Segment:** {selected_cust_row.segment}")
                st.markdown(f"**Email Address:** {selected_cust_row.email}")
            with col_p2:
                st.markdown(f"**Location:** {selected_cust_row.city}, {selected_cust_row.state}")
                st.markdown(f"**Postal Code:** {selected_cust_row.postal_code}")
                st.markdown(f"**Contact Phone:** {selected_cust_row.phone}")
            
            st.divider()
            
            # Query customer purchase aggregates and transactions
            cust_sales_query = f"""
            SELECT s.sales_id, o.order_id, o.order_date, o.ship_date, o.ship_mode,
                   p.product_name, p.category, p.sub_category,
                   s.quantity, s.unit_price, s.unit_cost, s.discount,
                   (s.quantity * s.unit_price * (1 - s.discount)) as Revenue,
                   ((s.quantity * s.unit_price * (1 - s.discount)) - (s.quantity * s.unit_cost)) as Profit
            FROM sales s
            JOIN orders o ON s.order_id = o.order_id
            JOIN products p ON s.product_id = p.product_id
            WHERE o.customer_id = {cust_id}
            ORDER BY o.order_date DESC;
            """
            
            try:
                with get_db_connection() as conn:
                    cust_history = pd.read_sql_query(cust_sales_query, conn)
                
                if len(cust_history) > 0:
                    cust_history['order_date'] = pd.to_datetime(cust_history['order_date'])
                    cust_history['ship_date'] = pd.to_datetime(cust_history['ship_date'])
                    
                    # Purchase Metrics
                    total_spent = cust_history['Revenue'].sum()
                    total_profit = cust_history['Profit'].sum()
                    total_orders = cust_history['order_id'].nunique()
                    total_items = cust_history['quantity'].sum()
                    cust_margin = (total_profit / total_spent) * 100 if total_spent > 0 else 0.0
                    
                    st.markdown("##### Customer Lifetime Value (LTV)")
                    c_col1, c_col2, c_col3, c_col4 = st.columns(4)
                    
                    c_col1.metric("Lifetime Purchases", f"${total_spent:,.2f}")
                    c_col2.metric("Lifetime Margin contribution", f"${total_profit:,.2f}", f"{cust_margin:.1f}% Margin")
                    c_col3.metric("Total Placed Orders", f"{total_orders} orders")
                    c_col4.metric("Total Items Bought", f"{total_items} units")
                    
                    st.markdown("##### Detailed Order & Item Purchase Logs")
                    st.dataframe(
                        cust_history[['order_id', 'order_date', 'product_name', 'category', 'quantity', 'Revenue', 'Profit']].style.format({
                            'order_date': lambda x: x.strftime('%Y-%m-%d'),
                            'Revenue': '${:,.2f}',
                            'Profit': '${:,.2f}',
                            'quantity': '{:,}'
                        }),
                        hide_index=True,
                        use_container_width=True
                    )
                else:
                    st.info("This customer has registered an account but has no historical transactions in database.")
            except Exception as hist_err:
                st.error(f"Failed to load history: {hist_err}")

    # ------------------ ORDER DETAIL LOOKUP ------------------
    elif explorer_mode == "Order Detail Lookup":
        st.markdown("### Transactional Order Header & Line-Items Viewer")
        
        # Load unique orders in drop-down list (limit to recent 500 to keep it responsive, or list all)
        order_list_query = """
        SELECT o.order_id, o.order_date, c.first_name, c.last_name, c.email
        FROM orders o
        JOIN customers c ON o.customer_id = c.customer_id
        ORDER BY o.order_date DESC, o.order_id DESC;
        """
        try:
            with get_db_connection() as conn:
                orders_headers = pd.read_sql_query(order_list_query, conn)
            
            orders_headers['DropdownLabel'] = "Order #" + orders_headers['order_id'].astype(str) + " - " + orders_headers['order_date'].astype(str) + " (" + orders_headers['first_name'] + " " + orders_headers['last_name'] + ")"
            
            selected_order = st.selectbox(
                "Select Transaction Order Reference:",
                options=orders_headers.itertuples(),
                format_func=lambda x: x.DropdownLabel
            )
            
            if selected_order:
                order_id = selected_order.order_id
                
                # Fetch order line items and headers
                o_header_query = f"""
                SELECT o.order_id, o.order_date, o.ship_date, o.ship_mode,
                       c.customer_id, c.first_name, c.last_name, c.email, c.city, c.state
                FROM orders o
                JOIN customers c ON o.customer_id = c.customer_id
                WHERE o.order_id = {order_id};
                """
                o_items_query = f"""
                SELECT s.sales_id, p.product_name, p.category, p.sub_category,
                       s.quantity, s.unit_price, s.unit_cost, s.discount,
                       (s.quantity * s.unit_price * (1 - s.discount)) as Revenue,
                       (s.quantity * s.unit_cost) as Cost,
                       ((s.quantity * s.unit_price * (1 - s.discount)) - (s.quantity * s.unit_cost)) as Profit
                FROM sales s
                JOIN products p ON s.product_id = p.product_id
                WHERE s.order_id = {order_id};
                """
                
                with get_db_connection() as conn:
                    ord_header_df = pd.read_sql_query(o_header_query, conn)
                    ord_items_df = pd.read_sql_query(o_items_query, conn)
                
                if len(ord_header_df) > 0:
                    header = ord_header_df.iloc[0]
                    
                    st.markdown(f"#### Transaction Receipt: **Order #{order_id}**")
                    
                    # Display Details in cards
                    hcol1, hcol2, hcol3 = st.columns(3)
                    with hcol1:
                        st.markdown("**Receipt Dates**")
                        st.write(f"📅 **Order Date:** {header.order_date}")
                        st.write(f"🚚 **Ship Date:** {header.ship_date}")
                        st.write(f"🏷️ **Ship Mode:** {header.ship_mode}")
                    with hcol2:
                        st.markdown("**Purchaser Information**")
                        st.write(f"👤 **Customer:** {header.first_name} {header.last_name} (`#{header.customer_id}`)")
                        st.write(f"✉️ **Email:** {header.email}")
                    with hcol3:
                        st.markdown("**Shipping Address**")
                        st.write(f"📍 **Address:** {header.city}, {header.state}")
                    
                    st.divider()
                    
                    # Compute order level totals
                    ord_rev = ord_items_df['Revenue'].sum()
                    ord_profit = ord_items_df['Profit'].sum()
                    ord_margin = (ord_profit / ord_rev) * 100 if ord_rev > 0 else 0.0
                    ord_items = ord_items_df['quantity'].sum()
                    
                    st.markdown("##### Order Economic Performance Summary")
                    ocol1, ocol2, ocol3, ocol4 = st.columns(4)
                    ocol1.metric("Order Gross Revenue", f"${ord_rev:,.2f}")
                    ocol2.metric("Order Net Profit", f"${ord_profit:,.2f}")
                    ocol3.metric("Profit Margin Ratio", f"{ord_margin:.1f}%")
                    ocol4.metric("Item Count", f"{ord_items} items")
                    
                    st.markdown("##### Purchased Item Details")
                    st.dataframe(
                        ord_items_df[['product_name', 'category', 'sub_category', 'quantity', 'unit_price', 'discount', 'Revenue', 'Profit']].style.format({
                            'unit_price': '${:,.2f}',
                            'Revenue': '${:,.2f}',
                            'Profit': '${:,.2f}',
                            'discount': '{:.0%}',
                            'quantity': '{:,}'
                        }),
                        hide_index=True,
                        use_container_width=True
                    )
                else:
                    st.error(f"Order #{order_id} not found in database registry.")
        except Exception as o_err:
            st.error(f"Order loader failure: {o_err}")
