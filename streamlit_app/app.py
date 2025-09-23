import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import os

# Configuration
METRICS_API = os.getenv("METRICS_API", "http://fastapi-api:8000")
ALERTS_API = os.getenv("ALERTS_API", "http://fastapi-api:8000")

st.set_page_config(
    page_title="ML Feature Store Monitor",
    page_icon="📊",
    layout="wide"
)

def fetch_metrics():
    """Fetch latest metrics from API."""
    try:
        response = requests.get(f"{METRICS_API}/metrics/latest", timeout=5)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Failed to fetch metrics: {e}")
        return []

def fetch_feature_history(feature_name: str, limit: int = 100):
    """Fetch feature time series from API."""
    try:
        response = requests.get(f"{METRICS_API}/metrics/{feature_name}?limit={limit}", timeout=5)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Failed to fetch feature history: {e}")
        return []

def fetch_alerts(limit: int = 50):
    """Fetch recent alerts from API."""
    try:
        response = requests.get(f"{ALERTS_API}/alerts?limit={limit}", timeout=5)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Failed to fetch alerts: {e}")
        return []

def main():
    st.title("📊 ML Feature Store Monitor")
    
    # Sidebar
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Choose a page", ["Overview", "Feature Details", "Alerts"])
    
    if page == "Overview":
        show_overview()
    elif page == "Feature Details":
        show_feature_details()
    elif page == "Alerts":
        show_alerts()

def show_overview():
    """Show overview dashboard."""
    st.header("Feature Overview")
    
    metrics = fetch_metrics()
    if not metrics:
        st.warning("No metrics available")
        return
    
    # Summary cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Features", len(metrics))
    
    with col2:
        stale_count = sum(1 for m in metrics if is_stale(m))
        st.metric("Stale Features", stale_count)
    
    with col3:
        alerts = fetch_alerts(limit=10)
        st.metric("Recent Alerts", len(alerts))
    
    with col4:
        active_features = sum(1 for m in metrics if not is_stale(m))
        st.metric("Active Features", active_features)
    
    # Features table
    st.subheader("Feature Status")
    df = pd.DataFrame([
        {
            "Feature": m["feature"],
            "Last Seen": datetime.fromtimestamp(m["timestamp"]).strftime("%Y-%m-%d %H:%M:%S"),
            "Count": m["stats"].get("count", 0),
            "Mean": m["stats"].get("mean", 0),
            "Std": m["stats"].get("std", 0),
            "Status": "🟢 Active" if not is_stale(m) else "🔴 Stale"
        }
        for m in metrics
    ])
    st.dataframe(df, use_container_width=True)

def show_feature_details():
    """Show detailed feature analysis."""
    st.header("Feature Details")
    
    metrics = fetch_metrics()
    if not metrics:
        st.warning("No metrics available")
        return
    
    # Feature selector
    feature_names = [m["feature"] for m in metrics]
    selected_feature = st.selectbox("Select Feature", feature_names)
    
    if selected_feature:
        history = fetch_feature_history(selected_feature)
        if history:
            # Time series plot
            st.subheader(f"Time Series: {selected_feature}")
            
            df = pd.DataFrame(history)
            df['datetime'] = pd.to_datetime(df['timestamp'], unit='s')
            
            # Mean and std over time
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df['datetime'],
                y=df['stats'].apply(lambda x: x.get('mean', 0)),
                mode='lines+markers',
                name='Mean',
                line=dict(color='blue')
            ))
            fig.add_trace(go.Scatter(
                x=df['datetime'],
                y=df['stats'].apply(lambda x: x.get('mean', 0) + x.get('std', 0)),
                mode='lines',
                name='Mean + Std',
                line=dict(color='lightblue', dash='dash'),
                showlegend=False
            ))
            fig.add_trace(go.Scatter(
                x=df['datetime'],
                y=df['stats'].apply(lambda x: x.get('mean', 0) - x.get('std', 0)),
                mode='lines',
                name='Mean - Std',
                line=dict(color='lightblue', dash='dash'),
                fill='tonexty',
                showlegend=False
            ))
            
            fig.update_layout(
                title=f"{selected_feature} Statistics Over Time",
                xaxis_title="Time",
                yaxis_title="Value",
                hovermode='x unified'
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Current stats
            latest = history[0] if history else {}
            stats = latest.get('stats', {})
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Count", stats.get('count', 0))
                st.metric("Mean", f"{stats.get('mean', 0):.4f}")
            with col2:
                st.metric("Std", f"{stats.get('std', 0):.4f}")
                st.metric("Min", f"{stats.get('min', 0):.4f}")
            with col3:
                st.metric("Max", f"{stats.get('max', 0):.4f}")
                st.metric("P95", f"{stats.get('p95', 0):.4f}")

def show_alerts():
    """Show alerts dashboard."""
    st.header("Recent Alerts")
    
    alerts = fetch_alerts()
    if not alerts:
        st.info("No alerts available")
        return
    
    # Alerts table with severity styling
    df = pd.DataFrame([
        {
            "Timestamp": datetime.fromtimestamp(alert["timestamp"]).strftime("%Y-%m-%d %H:%M:%S"),
            "Level": alert["level"],
            "Subject": alert["subject"],
            "Message": alert["message"]
        }
        for alert in alerts
    ])
    
    # Color code severity levels
    def color_severity(val):
        if val == "CRITICAL":
            return "background-color: #ffebee; color: #c62828"
        elif val == "WARNING":
            return "background-color: #fff3e0; color: #ef6c00"
        elif val == "INFO":
            return "background-color: #e3f2fd; color: #1565c0"
        return ""
    
    styled_df = df.style.applymap(color_severity, subset=['Level'])
    st.dataframe(styled_df, use_container_width=True)
    
    # Alert level distribution
    if alerts:
        st.subheader("Alert Level Distribution")
        level_counts = df['Level'].value_counts()
        
        # Color mapping for pie chart
        color_map = {
            "CRITICAL": "#c62828",
            "WARNING": "#ef6c00", 
            "INFO": "#1565c0"
        }
        colors = [color_map.get(level, "#757575") for level in level_counts.index]
        
        fig = px.pie(
            values=level_counts.values, 
            names=level_counts.index, 
            title="Alert Levels",
            color_discrete_sequence=colors
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Alert trends over time
        st.subheader("Alert Trends")
        df['datetime'] = pd.to_datetime(df['Timestamp'])
        df['date'] = df['datetime'].dt.date
        
        daily_counts = df.groupby(['date', 'Level']).size().reset_index(name='count')
        fig_trend = px.bar(
            daily_counts, 
            x='date', 
            y='count', 
            color='Level',
            title="Daily Alert Counts",
            color_discrete_map=color_map
        )
        st.plotly_chart(fig_trend, use_container_width=True)

def is_stale(metric: dict) -> bool:
    """Check if a feature is stale based on last seen timestamp."""
    threshold_seconds = int(os.getenv("STALENESS_THRESHOLD_SECONDS", "86400"))
    last_seen = metric.get("stats", {}).get("last_seen", 0)
    current_time = time.time()
    return (current_time - last_seen) > threshold_seconds

if __name__ == "__main__":
    main()
