import streamlit as st
import pandas as pd
import plotly.express as px
import pydeck as pdk

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Akola Event Planners Intelligence",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- ULTRA-PREMIUM CSS STYLING ---
st.markdown("""
<style>
    /* Dark Premium Background */
    .stApp {
        background-color: #0d1117;
    }
    
    /* Clean up top padding */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 5rem;
    }

    /* Floating KPI Cards */
    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, #161b22, #21262d);
        padding: 25px 15px;
        border-radius: 20px;
        border: 1px solid #30363d;
        box-shadow: 0 10px 30px rgba(0,0,0,0.6);
        transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
        text-align: center;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-10px);
        box-shadow: 0 15px 40px rgba(0, 198, 255, 0.15);
        border: 1px solid #00c6ff;
    }
    div[data-testid="stMetricValue"] {
        font-size: 3.5rem !important;
        color: #ffffff;
        font-weight: 900;
        text-shadow: 0px 4px 15px rgba(0,0,0,0.5);
    }
    div[data-testid="stMetricLabel"] {
        font-size: 1.1rem;
        color: #8b949e;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 1.5px;
    }
    
    /* Hero Headers */
    .main-header {
        font-size: 4rem;
        font-weight: 900;
        background: -webkit-linear-gradient(45deg, #00c6ff, #0072ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        line-height: 1.2;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.4rem;
        color: #8b949e;
        text-align: center;
        font-weight: 400;
        margin-bottom: 4rem;
        letter-spacing: 1px;
    }
    
    /* Section Titles */
    .section-title {
        font-size: 2rem;
        font-weight: 800;
        color: #ffffff;
        margin-top: 3rem;
        margin-bottom: 1.5rem;
        display: flex;
        align-items: center;
        gap: 15px;
    }
    .section-title::after {
        content: "";
        flex: 1;
        height: 1px;
        background: linear-gradient(90deg, #30363d, transparent);
    }
</style>
""", unsafe_allow_html=True)

# --- DATA LOADING ---
@st.cache_data
def load_data():
    df = pd.read_excel('Akola Event Planners and Decoraters Combined.xlsx', sheet_name='Event Planners')
    df = df.replace(r'^\s*$', pd.NA, regex=True)
    
    def has_value(x):
        return 1 if pd.notna(x) and x != 0 and str(x).strip() != '0.0' else 0

    df['Has_Website'] = df['Website'].apply(has_value)
    df['Has_Phone'] = df['Phone'].apply(has_value)
    df['Has_Facebook'] = df['Facebook'].apply(has_value)
    df['Has_Instagram'] = df['Instagram'].apply(has_value)
    df['Digital_Presence'] = (df['Has_Website'] | df['Has_Facebook'] | df['Has_Instagram'] | df['Emails'].apply(has_value))
    df = df.dropna(subset=['Latitude', 'Longitude'])
    return df

df = load_data()

# --- SIDEBAR CONTROL CENTER ---
st.sidebar.markdown("<h2 style='text-align: center; color: #00c6ff;'>Filters</h2>", unsafe_allow_html=True)
categories = sorted(df['Category'].unique().tolist())
selected_categories = st.sidebar.multiselect("Select Categories", categories, default=categories)
st.sidebar.markdown("---")
st.sidebar.markdown("**Digital Footprint**")
req_website = st.sidebar.checkbox("🌐 Must have Website")
req_phone = st.sidebar.checkbox("📞 Must have Phone")
req_social = st.sidebar.checkbox("📱 Must have Social Media")

# Apply filters
filtered_df = df[df['Category'].isin(selected_categories)]
if req_website: filtered_df = filtered_df[filtered_df['Has_Website'] == 1]
if req_phone: filtered_df = filtered_df[filtered_df['Has_Phone'] == 1]
if req_social: filtered_df = filtered_df[(filtered_df['Has_Facebook'] == 1) | (filtered_df['Has_Instagram'] == 1)]

# --- HERO SECTION ---
st.markdown('<div class="main-header">Market Intelligence Console</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Akola Event Planners & Decorators</div>', unsafe_allow_html=True)

# --- 1. KPI SECTION (TOP) ---
total_businesses = len(filtered_df)
digital_ready_count = filtered_df['Digital_Presence'].sum()
digital_readiness = (digital_ready_count / total_businesses * 100) if total_businesses > 0 else 0
phone_count = filtered_df['Has_Phone'].sum()
phone_readiness = (phone_count / total_businesses * 100) if total_businesses > 0 else 0
dominant_category = filtered_df['Category'].mode()[0] if not filtered_df.empty else "N/A"

col1, col2, col3, col4 = st.columns(4)
with col1: st.metric("Total Market Size", f"{total_businesses}")
with col2: st.metric("Digital Readiness", f"{digital_readiness:.1f}%")
with col3: st.metric("Phone Availability", f"{phone_readiness:.1f}%")
with col4: st.metric("Dominant Sector", dominant_category)


# --- 2. CHARTS SECTION (MIDDLE) ---
st.markdown('<div class="section-title">📊 Market Insights</div>', unsafe_allow_html=True)

col_a, col_b = st.columns(2)

with col_a:
    if total_businesses > 0:
        cat_counts = filtered_df['Category'].value_counts().reset_index()
        cat_counts.columns = ['Category', 'Count']
        fig_cat = px.bar(
            cat_counts, x='Count', y='Category', orientation='h', 
            color='Count', color_continuous_scale=px.colors.sequential.Tealgrn,
            title="Distribution by Category"
        )
        fig_cat.update_layout(
            yaxis={'categoryorder':'total ascending'}, 
            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#8b949e', size=14),
            title_font=dict(size=20, color='white', family="sans-serif")
        )
        st.plotly_chart(fig_cat, use_container_width=True)

with col_b:
    if total_businesses > 0:
        platforms = ['Website', 'Phone', 'Facebook', 'Instagram']
        counts = [
            filtered_df['Has_Website'].sum(),
            filtered_df['Has_Phone'].sum(),
            filtered_df['Has_Facebook'].sum(),
            filtered_df['Has_Instagram'].sum()
        ]
        plat_df = pd.DataFrame({'Platform': platforms, 'Count': counts})
        fig_plat = px.bar(
            plat_df, x='Platform', y='Count', text='Count',
            color='Platform', color_discrete_sequence=px.colors.qualitative.Set2,
            title="Digital Platform Adoption"
        )
        fig_plat.update_traces(textposition='outside', textfont_size=18, textfont_color='white')
        fig_plat.update_layout(
            showlegend=False, 
            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#8b949e', size=14),
            title_font=dict(size=20, color='white', family="sans-serif")
        )
        st.plotly_chart(fig_plat, use_container_width=True)


# --- 3. GEOSPATIAL MAP SECTION (BOTTOM) ---
st.markdown('<div class="section-title">🗺️ Geospatial Distribution</div>', unsafe_allow_html=True)

if total_businesses > 0:
    layer = pdk.Layer(
        "ScatterplotLayer",
        data=filtered_df,
        get_position="[Longitude, Latitude]",
        get_color="[0, 198, 255, 200]",
        get_radius=250,
        pickable=True,
    )
    
    view_state = pdk.ViewState(
        latitude=filtered_df['Latitude'].mean(),
        longitude=filtered_df['Longitude'].mean(),
        zoom=11.5,
        pitch=50,
        bearing=10,
    )

    r = pdk.Deck(
        layers=[layer],
        initial_view_state=view_state,
        tooltip={
            "html": "<b style='font-size: 1.2rem; color: #00c6ff;'>{Name}</b><br/><br/><b>Category:</b> {Category}<br/><b>Phone:</b> {Phone}", 
            "style": {"color": "white", "backgroundColor": "#161b22", "border": "1px solid #30363d", "borderRadius": "10px", "padding": "15px"}
        },
        map_style="mapbox://styles/mapbox/dark-v10"
    )
    st.pydeck_chart(r, use_container_width=True)
else:
    st.warning("No data matches the selected filters for mapping.")


# --- 4. INTERACTIVE DIRECTORY ---
st.markdown('<div class="section-title">🗂️ Raw Data Explorer</div>', unsafe_allow_html=True)

if total_businesses > 0:
    display_cols = ['Name', 'Category', 'Address', 'Phone', 'Website', 'Facebook', 'Instagram']
    st.dataframe(
        filtered_df[display_cols].fillna("N/A"), 
        use_container_width=True, 
        height=300
    )
    
    csv = filtered_df[display_cols].to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Export Data (CSV)",
        data=csv,
        file_name='akola_market_intel.csv',
        mime='text/csv',
    )
