import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime, timedelta

# --- Configuration ---
# Set Streamlit page configuration for a professional, wide look
st.set_page_config(
    page_title="RBI Economic Analysis Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Apply custom CSS for better aesthetics and branding (like RBI colors)
st.markdown("""
    <style>
    /* Main container styling */
    .reportview-container {
        background: #f0f2f6; /* Light gray background */
    }
    /* Header and Title styling */
    .css-1ht1j4b h1 {
        color: #004d40; /* Dark Teal - A professional color */
        font-family: 'Inter', sans-serif;
        font-weight: 700;
        border-bottom: 3px solid #ff9800; /* Orange accent */
        padding-bottom: 10px;
    }
    /* Metric Card Styling */
    [data-testid="stMetricValue"] {
        font-size: 1.5rem;
        color: #d32f2f; /* Red for emphasis, or Green for positive rates */
        font-weight: 700;
    }
    [data-testid="stMetricLabel"] {
        color: #455a64; /* Dark gray for labels */
        font-size: 0.9rem;
    }
    /* Sidebar styling */
    .st-emotion-cache-1kyxreq {
        background-color: #e0f2f1; /* Lighter background for sidebar */
    }
    /* Tabs styling */
    [data-testid="stTabs"] {
        background-color: #ffffff;
        padding: 10px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .stTabs [role="tablist"] {
        background-color: #f5f5f5;
        border-radius: 8px;
        padding: 5px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #00897b !important; /* Teal for active tab */
        color: white !important;
        border-radius: 5px;
        font-weight: bold;
    }
    /* Riskometer Styling (Custom for Streamlit) */
    .riskometer {
        text-align: center;
        margin-top: 20px;
        padding: 20px;
        border: 2px solid #ccc;
        border-radius: 10px;
        background-color: #ffffff;
    }
    </style>
""", unsafe_allow_html=True)


# --- Data Generation (MOCK Functions - Replace with Real Data Sources) ---

def generate_mock_policy_rates(last_repo=6.50):
    """Generates mock RBI policy rates."""
    return pd.DataFrame({
        'Rate': ['Repo Rate', 'Reverse Repo Rate', 'MSF Rate', 'Bank Rate', 'CRR', 'SLR'],
        'Value (%)': [last_repo, last_repo - 3.15, last_repo + 0.25, last_repo + 0.25, 4.50, 18.00],
        'Change (bps)': [0, 0, 0, 0, 0, 0]
    })

def generate_mock_cpi_data(start_date, periods):
    """Generates mock CPI (Inflation) data for 3 regions."""
    dates = [start_date + timedelta(days=30 * i) for i in range(periods)]
    
    # Simulate a trend (e.g., gradual decrease, then a bump)
    base_trend = 10 + np.sin(np.linspace(0, 2 * np.pi * 3, periods)) * 1.5
    
    data = {
        'Date': dates,
        'India CPI (% YoY)': base_trend + np.random.randn(periods) * 0.5,
        'USA CPI (% YoY)': (base_trend * 0.8) + np.random.randn(periods) * 0.4,
        'World Avg Inflation (%)': (base_trend * 0.9) + np.random.randn(periods) * 0.6
    }
    df = pd.DataFrame(data).set_index('Date')
    
    # Ensure all values are positive and realistic
    for col in df.columns:
        df[col] = df[col].apply(lambda x: max(2.0, round(x, 2)))

    return df

def generate_mock_liquidity_data(start_date, periods):
    """Generates mock liquidity (Net LAF) data in Crores INR."""
    dates = [start_date + timedelta(days=30 * i) for i in range(periods)]
    
    # Simulate liquidity (ranging from surplus to deficit)
    liquidity_india = (np.sin(np.linspace(0, 2 * np.pi * 2, periods)) * 150000) + 50000 # +/- 150,000 Cr
    liquidity_usa = (np.cos(np.linspace(0, 2 * np.pi * 2, periods)) * 500) + 1000 # +/- 500 Billion USD
    
    df = pd.DataFrame({
        'Date': dates,
        'India Net LAF (Cr INR)': liquidity_india.astype(int),
        'USA Central Bank Balance Sheet Change (B USD)': liquidity_usa.round(0)
    }).set_index('Date')
    return df


# --- CALCULATOR FUNCTIONS ---

def calculate_inflation_cost(principal, rate, years):
    """Calculates the future cost of an item due to inflation."""
    future_cost = principal * (1 + rate / 100) ** years
    return future_cost

def calculate_cagr(start_value, end_value, years):
    """Calculates Compound Annual Growth Rate (CAGR)."""
    if start_value <= 0:
        return 0
    cagr = ((end_value / start_value) ** (1 / years)) - 1
    return cagr * 100 # Return as percentage

# --- DATA INITIALIZATION ---
DATE_TODAY = datetime(2025, 12, 1) # Mock current date for consistency
CPI_DF = generate_mock_cpi_data(DATE_TODAY - timedelta(days=365 * 3), 36)
LIQUIDITY_DF = generate_mock_liquidity_data(DATE_TODAY - timedelta(days=365 * 2), 24)
POLICY_RATES_DF = generate_mock_policy_rates(last_repo=6.75)


# --- DASHBOARD PAGES ---

def monetary_policy_page():
    """Page 1: Overview of Monetary Policy and Economic Indicators."""
    st.subheader("🏦 RBI Monetary Policy & Key Economic Indicators")
    st.markdown("""
        _This section provides an overview of the current Monetary Policy Stance and key rates, 
        central to the RBI's function of maintaining price stability and supporting growth._
    """)
    
    st.markdown("---")

    # 1. Policy Rates Metrics
    st.markdown("### :money_with_wings: Current Policy Rates (MPC Decisions)")
    
    cols = st.columns(6)
    
    # Helper to display metrics neatly
    rates_dict = POLICY_RATES_DF.set_index('Rate')['Value (%)'].to_dict()
    
    rates_to_display = ['Repo Rate', 'MSF Rate', 'Reverse Repo Rate', 'CRR', 'SLR']
    for i, rate in enumerate(rates_to_display):
        with cols[i % 6]:
            value = rates_dict.get(rate, 0.0)
            delta = POLICY_RATES_DF[POLICY_RATES_DF['Rate'] == rate]['Change (bps)'].iloc[0]
            st.metric(label=rate, value=f"{value:.2f}%", delta=f"{delta} bps")

    st.markdown("---")

    # 2. Monetary Policy Stance and Commentary (MOCK)
    col1, col2 = st.columns([2, 3])
    
    with col1:
        st.markdown("### :balance_scale: Monetary Policy Stance")
        st.info("**Stance: Withdrawal of Accommodation**")
        st.markdown("""
            The MPC remains resolute in aligning inflation to the target while supporting growth. 
            The focus is on keeping inflation expectations anchored and ensuring a soft landing for the economy.
            - **Target:** CPI Inflation at 4% ± 2%.
            - **Recent Action:** Rates held steady to assess the cumulative impact of past actions.
        """)

    with col2:
        st.markdown("### :chart_with_upwards_trend: India Inflation Trend (CPI)")
        
        # Plotly Graph: India CPI vs. Target (4%)
        fig_cpi = px.line(
            CPI_DF[['India CPI (% YoY)']],
            title="India CPI Inflation (Y-o-Y)",
            markers=True
        )
        fig_cpi.add_hline(y=4.0, line_dash="dash", line_color="orange", annotation_text="MPC Target (4%)")
        fig_cpi.update_layout(
            height=300, 
            margin=dict(l=20, r=20, t=30, b=20),
            legend_title_text=''
        )
        st.plotly_chart(fig_cpi, use_container_width=True)
        
    st.markdown("---")

    # 3. Global Comparison
    st.markdown("### :world_map: Global Inflation Comparison")
    
    df_melt = CPI_DF.melt(ignore_index=False, value_vars=['India CPI (% YoY)', 'USA CPI (% YoY)', 'World Avg Inflation (%)'], var_name='Region', value_name='Inflation Rate')
    
    fig_global = px.line(
        df_melt.reset_index(), 
        x='Date', 
        y='Inflation Rate', 
        color='Region', 
        title='International Inflation Trends',
        template='plotly_white'
    )
    fig_global.update_layout(
        height=400,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig_global, use_container_width=True)


def calculator_page():
    """Page 2: Inflation and Interest Rate (CAGR) Calculator."""
    st.subheader("🧮 Inflation & Investment Return Calculators")
    st.markdown("""
        _Analyze the impact of inflation on purchasing power and calculate the expected return on investments 
        (Compound Annual Growth Rate - CAGR)._
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### :shopping_bags: Inflation Calculator (Future Cost)")
        
        # Inflation Calculator Inputs
        initial_cost = st.number_input("Current Cost of Item (₹)", value=1000.00, min_value=1.00, step=100.0)
        inflation_rate = st.slider("Average Annual Inflation Rate (%)", min_value=1.0, max_value=15.0, value=6.0, step=0.1)
        years = st.number_input("Years into the Future", min_value=1, max_value=50, value=10)
        
        if st.button("Calculate Future Cost", key="calc_infl"):
            future_cost = calculate_inflation_cost(initial_cost, inflation_rate, years)
            st.success(f"**Future Cost in {years} years:** ₹ {future_cost:,.2f}")
            
            # Plotting Purchasing Power Erosion
            years_list = np.arange(0, years + 1)
            future_costs = [calculate_inflation_cost(initial_cost, inflation_rate, y) for y in years_list]
            
            df_pp = pd.DataFrame({'Year': years_list, 'Cost': future_costs})
            fig_pp = px.area(
                df_pp, 
                x='Year', 
                y='Cost', 
                title='Purchasing Power Erosion',
                color_discrete_sequence=['#f44336'] # Red color for cost
            )
            fig_pp.update_layout(height=300, margin=dict(t=30, b=20))
            st.plotly_chart(fig_pp, use_container_width=True)


    with col2:
        st.markdown("### :chart_line_with_upwards_trend: Interest Rate Calculator (CAGR)")
        
        # CAGR Calculator Inputs (referencing "Interest Rate calculator" from user image)
        start_value = st.number_input("Initial Investment Value (₹)", value=100000.00, min_value=1.00, step=1000.0, key="cagr_start")
        end_value = st.number_input("Final Redemption Value (₹)", value=150000.00, min_value=1.00, step=1000.0, key="cagr_end")
        cagr_years = st.number_input("Investment Period (Years)", min_value=1, max_value=50, value=5, key="cagr_years")
        
        if st.button("Calculate CAGR", key="calc_cagr"):
            cagr = calculate_cagr(start_value, end_value, cagr_years)
            if cagr > 0:
                 st.balloons()
                 st.success(f"**Compound Annual Growth Rate (CAGR):** {cagr:,.2f}%")
            elif cagr < 0:
                 st.warning(f"**Compound Annual Growth Rate (CAGR):** {cagr:,.2f}% (Loss)")
            else:
                 st.info("**CAGR:** 0.00%")

            
            # Plotting Growth Trajectory
            cagr_growth = calculate_cagr(start_value, end_value, cagr_years) / 100
            
            years_list = np.arange(0, cagr_years + 1)
            values = [start_value * (1 + cagr_growth) ** y for y in years_list]
            
            df_growth = pd.DataFrame({'Year': years_list, 'Value': values})
            
            fig_growth = px.line(
                df_growth, 
                x='Year', 
                y='Value', 
                title='Investment Value Trajectory',
                color_discrete_sequence=['#4caf50'] # Green color for growth
            )
            fig_growth.update_layout(height=300, margin=dict(t=30, b=20))
            st.plotly_chart(fig_growth, use_container_width=True)
            

def risk_liquidity_page():
    """Page 3: Riskometer and Liquidity Analysis."""
    st.subheader("🛡️ Riskometer & Liquidity Analysis (India & USA)")
    st.markdown("""
        _A crucial aspect of financial stability and market operations is liquidity management. 
        The Riskometer helps gauge the potential risk exposure._
    """)
    
    st.markdown("---")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("### :gauge: Investment Riskometer")
        # Simulate Riskometer using a slider and colored text based on SEBI/AMFI categories
        risk_score = st.slider(
            "Select/Input Underlying Portfolio Risk Score (0-10)",
            min_value=0.0, max_value=10.0, value=4.5, step=0.1,
            help="This simulates the quantitative risk score derived from portfolio volatility, market cap, and liquidity."
        )
        
        # Risk level determination logic (Based on SEBI/AMFI guidelines)
        if risk_score < 2.0:
            risk_level = "Low Risk"
            color = "#4CAF50" # Green
        elif risk_score < 4.0:
            risk_level = "Moderately Low Risk"
            color = "#8BC34A" # Light Green
        elif risk_score < 6.0:
            risk_level = "Moderate Risk"
            color = "#FFC107" # Yellow
        elif risk_score < 8.0:
            risk_level = "Moderately High Risk"
            color = "#FF9800" # Orange
        elif risk_score < 9.0:
            risk_level = "High Risk"
            color = "#FF5722" # Deep Orange
        else:
            risk_level = "Very High Risk"
            color = "#D32F2F" # Red
            
        st.markdown(f"""
            <div class="riskometer" style="border: 2px solid {color};">
                <p style="font-size: 1.2rem; margin-bottom: 5px; color: #333;">Calculated Risk Level:</p>
                <h2 style="color: {color}; margin-top: 0px; font-weight: 800;">{risk_level}</h2>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")

    with col2:
        st.markdown("### :currency_exchange: Liquidity Trend Analysis (India & USA)")
        
        # Plotly Graph: Liquidity Trends
        df_liquidity_melt = LIQUIDITY_DF.melt(ignore_index=False, var_name='Metric', value_name='Value').reset_index()

        fig_liq = px.area(
            df_liquidity_melt, 
            x='Date', 
            y='Value', 
            color='Metric', 
            facet_col='Metric', 
            facet_col_wrap=1,
            title='Central Bank Liquidity Operations'
        )
        fig_liq.update_layout(height=400, margin=dict(t=40, b=20))
        fig_liq.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1])) # Clean facet titles
        st.plotly_chart(fig_liq, use_container_width=True)
        
        st.markdown(f"""
        <p style="font-size: 0.8rem; color: #666;">
        *India Net LAF (Liquidity Adjustment Facility) indicates the overall liquidity position of the banking system 
        (Positive = Surplus, Negative = Deficit). 
        USA data represents a proxy for monetary stimulus/withdrawal through balance sheet changes.
        </p>
        """, unsafe_allow_html=True)


# --- MAIN APP LAYOUT ---

def main_app():
    """Main function to structure the Streamlit app."""
    
    # Header and Sidebar
    st.title("RBI Summer Internship: Comprehensive Financial Dashboard")
    st.caption(f"**Last Updated (Mock):** {DATE_TODAY.strftime('%B %d, %Y')}")

    # Use Tabs for main navigation
    tab1, tab2, tab3 = st.tabs([
        "📊 Monetary Policy Overview", 
        "🧮 Inflation & CAGR Calculators", 
        "🛡️ Riskometer & Liquidity"
    ])

    with tab1:
        monetary_policy_page()

    with tab2:
        calculator_page()

    with tab3:
        risk_liquidity_page()
        
    st.sidebar.header("Project Details")
    st.sidebar.markdown("""
        **Project Focus:** Analysis of Macroeconomic Stability, 
        Inflation Targeting, and Market Risk Assessment.
        
        **Built with:** Python, Streamlit, Pandas, Plotly.
    """)
    st.sidebar.info("This application is a proof-of-concept for the RBI Summer Internship Scheme.")


if __name__ == "__main__":
    main_app()
