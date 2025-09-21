import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

# Set page configuration
st.set_page_config(
    page_title="FloatChat - ARGO Ocean Data Explorer",
    page_icon="🌊",
    layout="wide"
)

# Load and preprocess the data
@st.cache_data
def load_data():
    data = {
        'Date': ['2025-09-01', '2025-09-02', '2025-09-03', '2025-09-04', '2025-09-05', 
                '2025-09-06', '2025-09-07', '2025-09-08', '2025-09-09', '2025-09-10',
                '2025-09-11', '2025-09-12', '2025-09-13', '2025-09-14', '2025-09-15',
                '2025-09-16', '2025-09-17', '2025-09-18', '2025-09-19', '2025-09-20',
                '2025-09-21', '2025-09-22', '2025-09-23', '2025-09-24', '2025-09-25',
                '2025-09-26', '2025-09-27', '2025-09-28', '2025-09-29', '2025-09-30'],
        'Ocean': ['Atlantic', 'Pacific', 'Indian', 'Atlantic', 'Pacific', 
                 'Indian', 'Southern', 'Arctic', 'Atlantic', 'Pacific',
                 'Indian', 'Atlantic', 'Pacific', 'Indian', 'Southern',
                 'Arctic', 'Atlantic', 'Pacific', 'Indian', 'Atlantic',
                 'Pacific', 'Indian', 'Southern', 'Arctic', 'Atlantic',
                 'Pacific', 'Indian', 'Southern', 'Arctic', 'Atlantic'],
        'Latitude': [12.34, 12.5, 12.6, 12.7, 12.8, 12.9, -45, 80, 13.2, 13.3,
                    13.4, 13.5, 13.6, 13.7, -46, 81, 14, 14.1, 14.2, 14.3,
                    14.4, 14.5, -47, 82, 14.8, 14.9, 15, -48, 83, 15.1],
        'Longitude': [45.67, 145.8, 80.9, 46, 146.1, 81.2, 30, -50, 46.5, 146.6,
                     81.7, 46.8, 147, 82, 31, -51, 47.3, 147.4, 82.5, 47.6,
                     147.7, 83, 32, -52, 48.1, 148, 83.5, 33, -53, 48.5],
        'Temperature (°C)': [26.5, 26.8, 27, 27.2, 26.9, 26.7, 2.5, -1.2, 26.6, 26.8,
                            27, 27.1, 27, 26.7, 2.7, -1, 26.5, 26.9, 27.1, 27.2,
                            26.8, 26.6, 2.9, -0.8, 26.7, 26.9, 27, 3, -0.7, 26.8],
        'Salinity (PSU)': [35.1, 35, 34.9, 35.2, 35.1, 34.8, 34.7, 33.5, 35, 35.2,
                          34.9, 35.1, 35, 34.8, 34.9, 33.6, 34.9, 35, 35.2, 35.1,
                          35, 34.8, 35, 33.7, 34.9, 35.1, 34.9, 35, 33.6, 35],
        'Depth (m)': [10, 15, 20, 5, 12, 8, 50, 40, 10, 15, 20, 25, 12, 8, 18, 22,
                     10, 15, 20, 25, 12, 8, 18, 22, 10, 15, 20, 18, 22, 12],
        'pH': [8.1, 8, 8.2, 8.1, 8, 8.3, 8, 8.1, 8, 8.1, 8.3, 8.2, 8.1, 8, 8.2, 8.1,
               8, 8.1, 8.3, 8.2, 8.1, 8, 8.2, 8.1, 8, 8.1, 8.2, 8.1, 8, 8.1],
        'Chlorophyll (mg/m³)': [1.2, 1.5, 1.3, 1.1, 1.4, 1.2, 0.8, 0.5, 1.1, 1.4, 1.5,
                               1.3, 1.2, 1.1, 1.5, 1.4, 1.3, 1.2, 1.5, 1.6, 1.3, 1.1,
                               1.4, 1.5, 1.2, 1.4, 1.5, 1.3, 1.2, 1.3],
        'Current Speed (m/s)': [0.5, 0.6, 0.4, 0.3, 0.7, 0.6, 0.3, 0.2, 0.7, 0.5, 0.6,
                               0.4, 0.5, 0.6, 0.7, 0.4, 0.5, 0.6, 0.7, 0.5, 0.6, 0.4,
                               0.5, 0.6, 0.7, 0.6, 0.5, 0.6, 0.5, 0.6]
    }
    df = pd.DataFrame(data)
    df['Date'] = pd.to_datetime(df['Date'])
    return df

# Initialize the data
df = load_data()

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hi! I'm FloatChat, your ARGO ocean data assistant. I can help you explore ocean .What would you like to know?"}
    ]

# Functions for query processing
def extract_ocean(query):
    oceans = {
        "atlantic": "Atlantic",
        "pacific": "Pacific",
        "indian": "Indian",
        "southern": "Southern",
        "arctic": "Arctic"
    }
    for ocean_key, ocean_name in oceans.items():
        if ocean_key in query.lower():
            return ocean_name
    return None

def extract_parameter(query):
    parameters = {
        "temperature": "Temperature (°C)",
        "temp": "Temperature (°C)",
        "salinity": "Salinity (PSU)",
        "ph": "pH",
        "chlorophyll": "Chlorophyll (mg/m³)",
        "current": "Current Speed (m/s)",
        "current speed": "Current Speed (m/s)",
        "depth": "Depth (m)"
    }
    for param_key, param_name in parameters.items():
        if param_key in query.lower():
            return param_name
    return None

def generate_ocean_map(df, ocean=None):
    if ocean:
        ocean_df = df[df['Ocean'] == ocean]
        title = f"ARGO Float Locations in the {ocean} Ocean"
    else:
        ocean_df = df
        title = "ARGO Float Locations Across All Oceans"
    
    fig = px.scatter_geo(ocean_df, 
                         lat='Latitude', 
                         lon='Longitude',
                         color='Ocean',
                         hover_name='Ocean',
                         hover_data=['Temperature (°C)', 'Salinity (PSU)', 'Depth (m)'],
                         projection='natural earth',
                         title=title)
    fig.update_layout(height=500)
    return fig

def generate_time_series(df, parameter, ocean=None):
    if ocean:
        ocean_df = df[df['Ocean'] == ocean]
        title = f"{parameter} Over Time in the {ocean} Ocean"
    else:
        ocean_df = df
        title = f"{parameter} Over Time Across All Oceans"
    
    fig = px.line(ocean_df, x='Date', y=parameter, color='Ocean',
                  title=title, markers=True)
    fig.update_layout(height=400)
    return fig

def generate_comparison(df, parameter):
    avg_by_ocean = df.groupby('Ocean')[parameter].mean().reset_index()
    fig = px.bar(avg_by_ocean, x='Ocean', y=parameter,
                 title=f"Average {parameter} by Ocean",
                 color='Ocean')
    fig.update_layout(height=400)
    return fig

def process_query(query, df):
    query_lower = query.lower()
    
    # Greeting
    if any(word in query_lower for word in ["hello", "hi", "hey", "greetings"]):
        return "Hello! I'm FloatChat, your ARGO ocean data assistant. I can help you explore ocean temperature, salinity, pH, chlorophyll levels, and more. What would you like to know?"
    
    # Show data
    elif any(word in query_lower for word in ["show data", "display data", "view data"]):
        ocean = extract_ocean(query_lower)
        if ocean:
            ocean_data = df[df['Ocean'] == ocean]
            st.dataframe(ocean_data, use_container_width=True)
            return f"Here's the data for the {ocean} Ocean:"
        else:
            st.dataframe(df, use_container_width=True)
            return "Here's the complete ARGO ocean dataset:"
    
    # Show map
    elif any(word in query_lower for word in ["map", "location", "where"]):
        ocean = extract_ocean(query_lower)
        fig = generate_ocean_map(df, ocean)
        st.plotly_chart(fig, use_container_width=True)
        if ocean:
            return f"Here's a map showing ARGO float locations in the {ocean} Ocean."
        else:
            return "Here's a map showing all ARGO float locations across oceans."
    
    # Parameter analysis
    elif any(word in query_lower for word in ["temperature", "salinity", "ph", "chlorophyll", "current", "depth"]):
        parameter = extract_parameter(query_lower)
        ocean = extract_ocean(query_lower)
        
        if not parameter:
            return "I can help you analyze temperature, salinity, pH, chlorophyll, current speed, or depth. Which parameter are you interested in?"
        
        # Time series
        if any(word in query_lower for word in ["over time", "trend", "change"]):
            fig = generate_time_series(df, parameter, ocean)
            st.plotly_chart(fig, use_container_width=True)
            if ocean:
                return f"Here's how {parameter} has changed over time in the {ocean} Ocean."
            else:
                return f"Here's how {parameter} has changed over time across all oceans."
        
        # Comparison
        elif any(word in query_lower for word in ["compare", "difference", "between"]):
            fig = generate_comparison(df, parameter)
            st.plotly_chart(fig, use_container_width=True)
            return f"Here's a comparison of average {parameter} across different oceans."
        
        # Summary statistics
        else:
            if ocean:
                ocean_data = df[df['Ocean'] == ocean]
                avg_value = ocean_data[parameter].mean()
                min_value = ocean_data[parameter].min()
                max_value = ocean_data[parameter].max()
                
                return (f"In the {ocean} Ocean:\n"
                       f"- Average {parameter}: {avg_value:.2f}\n"
                       f"- Minimum {parameter}: {min_value:.2f}\n"
                       f"- Maximum {parameter}: {max_value:.2f}")
            else:
                avg_value = df[parameter].mean()
                min_value = df[parameter].min()
                max_value = df[parameter].max()
                
                return (f"Across all oceans:\n"
                       f"- Average {parameter}: {avg_value:.2f}\n"
                       f"- Minimum {parameter}: {min_value:.2f}\n"
                       f"- Maximum {parameter}: {max_value:.2f}")
    
    # Help
    elif any(word in query_lower for word in ["help", "what can you do", "support"]):
        return ("""
        I'm FloatChat, your ARGO ocean data assistant. I can help you:
        
        🌊 Explore ocean data: Show data for specific oceans or all oceans
        🗺️ View ARGO float locations: See where measurements were taken
        📈 Analyze parameters: Temperature, salinity, pH, chlorophyll, current speed, depth
        📊 Visualize trends: See how parameters change over time
        🔍 Compare oceans: See differences between ocean basins
        
        Try asking me:
        - "Show me a map of ARGO floats in the Pacific Ocean"
        - "How does temperature change over time in the Atlantic?"
        - "Compare salinity between oceans"
        - "What's the average pH in the Indian Ocean?"
        """)
    
    # Default response
    else:
        return "I'm not sure I understand. I can help you explore ocean data, show visualizations, and analyze parameters like temperature, salinity, and pH. Try asking about a specific ocean or parameter."

# Main app
st.title("FloatChat 🌊")
st.subheader("AI-Powered Conversational Interface for ARGO Ocean Data Discovery")

# Streamlit chat interface
if user_input := st.chat_input("Ask about ocean data..."):
    # Append user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Get assistant response
    response = process_query(user_input, df)
    st.session_state.messages.append({"role": "assistant", "content": response})

# Display chat messages
for message in st.session_state.messages:
    if message["role"] == "user":
        st.chat_message("user").write(message["content"])
    else:
        st.chat_message("assistant").write(message["content"])

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666;'>FloatChat - ARGO Ocean Data Explorer | "
    "Powered by AI and Ocean Science</div>",
    unsafe_allow_html=True
)
