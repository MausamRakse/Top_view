import streamlit as st
import folium
from streamlit_folium import folium_static
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut
import time
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Key Retrieval
MAPTILER_API_KEY = os.getenv("MAPTILER_API_KEY")
if not MAPTILER_API_KEY:
    try:
        if os.path.exists(".env"):
            with open(".env", "r") as f:
                for line in f:
                    if line.startswith("MAPTILER_API_KEY="):
                        MAPTILER_API_KEY = line.split("=", 1)[1].strip()
                        break
    except:
        pass
st.set_page_config(
    page_title="Find Your Home from Space",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for Premium Look
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600&display=swap');

    html, body, [data-testid="stAppViewContainer"] {
        font-family: 'Outfit', sans-serif;
        background-color: #0c0c0c;
        color: #ffffff;
    }

    .stApp {
        background: radial-gradient(circle at top right, #1a1a2e 0%, #0c0c0c 100%);
    }

    .main-title {
        font-size: 3.5rem;
        font-weight: 600;
        text-align: center;
        background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
        padding-top: 2rem;
    }

    .sub-title {
        font-size: 1.2rem;
        text-align: center;
        color: #a0a0a0;
        margin-bottom: 3rem;
    }

    .search-container {
        max-width: 800px;
        margin: 0 auto;
        padding: 2rem;
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        transition: transform 0.3s ease;
    }

    .search-container:hover {
        transform: translateY(-5px);
        border-color: rgba(79, 172, 254, 0.5);
    }

    .result-container {
        text-align: center;
        margin-top: 3rem;
        animation: fadeIn 1s ease-in-out;
    }

    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }

    .home-label {
        font-size: 2rem;
        font-weight: 600;
        color: #00f2fe;
        margin-bottom: 1rem;
    }

    .coords-label {
        font-size: 0.9rem;
        color: #a0a0a0;
        margin-top: 1rem;
    }

    .stTextInput input {
        color: white !important;
        -webkit-text-fill-color: white !important;
    }
    
    .stTextInput > div > div > input {
        background-color: rgba(255, 255, 255, 0.08) !important;
        color: white !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 12px !important;
        padding: 12px 20px !important;
        font-size: 1.1rem !important;
    }

    .stTextInput input::placeholder {
        color: rgba(255, 255, 255, 0.4) !important;
    }

    .stTextInput > div > div > input:focus {
        border-color: #4facfe !important;
        box-shadow: 0 0 10px rgba(79, 172, 254, 0.3) !important;
        background-color: rgba(255, 255, 255, 0.12) !important;
    }

    .stButton > button {
        width: 100%;
        background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%) !important;
        color: white !important;
        font-weight: 600 !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.6rem 2rem !important;
        transition: all 0.3s ease !important;
    }

    .stButton > button:hover {
        transform: scale(1.02) !important;
        box-shadow: 0 5px 15px rgba(79, 172, 254, 0.4) !important;
    }
    
    .map-wrapper {
        border-radius: 20px;
        overflow: hidden;
        box-shadow: 0 20px 50px rgba(0,0,0,0.5);
        border: 2px solid rgba(255, 255, 255, 0.1);
        margin: 0 auto;
        max-width: 1000px;
    }
    </style>
""", unsafe_allow_html=True)

# Application Header
st.markdown('<h1 class="main-title">Find Your Home from Space</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Enter your address to see an interactive satellite perspective from the sky.</p>', unsafe_allow_html=True)

# Main UI
with st.container():
    st.markdown('<div class="search-container">', unsafe_allow_html=True)
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        address_query = st.text_input("", placeholder="Enter your full address (e.g., 20 Cooper Square, New York, NY)", label_visibility="collapsed")
    
    with col2:
        search_button = st.button("🔍 Explore")
    
    st.markdown('</div>', unsafe_allow_html=True)

def geocode_address(address):
    geolocator = Nominatim(user_agent="home_viewer_app")
    try:
        return geolocator.geocode(address, timeout=10)
    except GeocoderTimedOut:
        time.sleep(1)
        return geocode_address(address)
    except Exception:
        return None

if search_button:
    if not address_query:
        st.warning("⚠️ Please enter an address first.")
    else:
        with st.spinner("🛰️ Searching the globe..."):
            location = geocode_address(address_query)
            
            if location:
                lat, lon = location.latitude, location.longitude
                
                st.markdown('<div class="result-container">', unsafe_allow_html=True)
                st.markdown('<p class="home-label">🏡 This is your home!</p>', unsafe_allow_html=True)
                
                # Get API Key for MapTiler tiles
                maptiler_key = MAPTILER_API_KEY
                if not maptiler_key or maptiler_key == "YOUR_API_KEY_HERE":
                    # Fallback to Esri if no key is found
                    tile_url = 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'
                    attribution = 'Esri'
                else:
                    # Use MapTiler Raster Tiles
                    tile_url = f'https://api.maptiler.com/maps/satellite/{{z}}/{{x}}/{{y}}.jpg?key={maptiler_key}'
                    attribution = '<a href="https://www.maptiler.com/copyright/" target="_blank">&copy; MapTiler</a> <a href="https://www.openstreetmap.org/copyright/" target="_blank">&copy; OpenStreetMap contributors</a>'

                # Create Map with Folium using MapTiler Satellite imagery
                m = folium.Map(
                    location=[lat, lon], 
                    zoom_start=18,
                    tiles=tile_url,
                    attr=attribution,
                    control_scale=True
                )
                
                # Add Marker
                folium.Marker(
                    [lat, lon],
                    popup=location.address,
                    icon=folium.Icon(color="red", icon="home")
                ).add_to(m)

                # Display the map
                st.markdown('<div class="map-wrapper">', unsafe_allow_html=True)
                folium_static(m, width=1000, height=500)
                st.markdown('</div>', unsafe_allow_html=True)
                
                st.markdown(f'<p class="coords-label">📍 {location.address}<br>Coordinates: {lat:.6f}, {lon:.6f}</p>', unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.error("❌ Could not find the specified address. Please check for typos or add more details.")

# Footer
st.markdown("""
    <div style="text-align: center; margin-top: 5rem; padding: 2rem; color: #444; border-top: 1px solid #222;">
        Powered by OpenStreetMap (Nominatim) & Esri World Imagery
    </div>
""", unsafe_allow_html=True)
