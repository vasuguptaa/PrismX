import streamlit as st
import sys
import os

# Page configuration MUST be the first Streamlit command
st.set_page_config(
    page_title="Multi-Module Platform", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Add modules directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'modules'))

# Import modules (capture import errors to display after config is set)
_import_error_message = None
try:
    from aws_menu import aws_module
    from linux_menu import linux_module
    from python_menu import python_module
    from gestures import gesture_ec2_launcher
except ImportError as e:
    _import_error_message = f"Error importing modules: {e}"

# If there was an import error, show it now (after page config)
if _import_error_message:
    st.error(_import_error_message)
    st.info("Please ensure all required modules are available in the modules/ directory")

# Enhanced Custom CSS with animations and modern styling
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');
    
    /* Global Styles */
    .main {
        font-family: 'Poppins', sans-serif;
        background: linear-gradient(135deg, #0ea5a8 0%, #1e3a8a 100%);
        min-height: 100vh;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Animated Header */
    .main-header {
        text-align: center;
        padding: 3rem 2rem;
        background: linear-gradient(135deg, rgba(255,255,255,0.2) 0%, rgba(255,255,255,0.08) 100%);
        backdrop-filter: blur(15px);
        border-radius: 20px;
        margin-bottom: 2rem;
        color: white;
        box-shadow: 0 20px 40px rgba(0,0,0,0.1);
        animation: slideInDown 0.8s ease-out;
        border: 1px solid rgba(255,255,255,0.18);
    }
    
    .main-header h1 {
        font-size: 3.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        animation: glow 2s ease-in-out infinite alternate;
    }
    
    .main-header p {
        font-size: 1.2rem;
        font-weight: 300;
        opacity: 0.9;
        animation: fadeInUp 1s ease-out 0.3s both;
    }
    
    /* Glow animation for title */
    @keyframes glow {
        from { text-shadow: 2px 2px 4px rgba(0,0,0,0.3); }
        to { text-shadow: 2px 2px 20px rgba(255,255,255,0.25); }
    }
    
    /* Slide animations */
    @keyframes slideInDown {
        from {
            opacity: 0;
            transform: translateY(-50px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes slideInLeft {
        from {
            opacity: 0;
            transform: translateX(-50px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    @keyframes slideInRight {
        from {
            opacity: 0;
            transform: translateX(50px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    /* Developer Card */
    .developer-card {
        background: rgba(255,255,255,0.14);
        backdrop-filter: blur(15px);
        border-radius: 20px;
        padding: 2rem;
        margin: 2rem 0;
        border: 1px solid rgba(255,255,255,0.18);
        box-shadow: 0 15px 35px rgba(0,0,0,0.1);
        animation: slideInLeft 0.8s ease-out 0.2s both;
        color: white;
        transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    }
    
    .developer-card:hover {
        transform: translateY(-10px) scale(1.02);
        box-shadow: 0 25px 50px rgba(0,0,0,0.2);
    }
    
    /* Module Cards Grid */
    .modules-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
        gap: 2rem;
        margin: 2rem 0;
    }
    
    .module-card {
        background: rgba(255,255,255,0.14);
        backdrop-filter: blur(15px);
        border-radius: 20px;
        padding: 2rem;
        border: 1px solid rgba(255,255,255,0.18);
        box-shadow: 0 15px 35px rgba(0,0,0,0.1);
        transition: all 0.4s cubic-bezier(0.25, 0.46, 0.45, 0.94);
        animation: fadeInUp 0.8s ease-out;
        color: white;
        position: relative;
        overflow: hidden;
    }
    
    .module-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.08), transparent);
        transition: left 0.5s;
    }
    
    .module-card:hover::before {
        left: 100%;
    }
    
    .module-card:hover {
        transform: translateY(-15px) scale(1.03);
    }
    
    .module-icon {
        font-size: 3rem;
        margin-bottom: 1rem;
        display: block;
        animation: bounce 2s infinite;
    }
    
    @keyframes bounce {
        0%, 20%, 50%, 80%, 100% {
            transform: translateY(0);
        }
        40% {
            transform: translateY(-10px);
        }
        60% {
            transform: translateY(-5px);
        }
    }
    
    .module-title {
        font-size: 1.5rem;
        font-weight: 600;
        margin-bottom: 1rem;
        color: #fff;
    }
    
    .module-description {
        font-size: 1rem;
        line-height: 1.6;
        opacity: 0.9;
        font-weight: 300;
    }
    
    /* Profile Image */
    .profile-container {
        text-align: center;
        animation: slideInRight 0.8s ease-out 0.4s both;
    }
    
    .circular-img {
        border-radius: 50%;
        border: 4px solid rgba(255,255,255,0.28);
        transition: all 0.3s ease;
        animation: rotate 10s linear infinite;
    }
    
    .circular-img:hover {
        transform: scale(1.1);
        border-color: rgba(255,255,255,0.55);
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
    }
    
    @keyframes rotate {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
    
    /* Sidebar Styling */
    .sidebar .sidebar-content {
        background: rgba(255,255,255,0.1);
        backdrop-filter: blur(15px);
    }
    
    /* Feature Cards */
    .feature-card {
        background: rgba(255,255,255,0.12);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid rgba(255,255,255,0.18);
        transition: all 0.3s ease;
        animation: fadeInUp 0.6s ease-out;
        color: white;
    }
    
    .feature-card:hover {
        background: rgba(255,255,255,0.18);
        transform: translateX(10px);
    }
    
    /* Status Indicators */
    .status-indicator {
        display: inline-block;
        width: 10px;
        height: 10px;
        border-radius: 50%;
        margin-right: 8px;
        animation: pulse 2s infinite;
    }
    
    .status-online {
        background-color: #22c55e;
    }
    
    .status-warning {
        background-color: #f59e0b;
    }
    
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.5; }
        100% { opacity: 1; }
    }
    
    /* Footer */
    .footer {
        text-align: center;
        padding: 2rem;
        background: rgba(255,255,255,0.1);
        backdrop-filter: blur(15px);
        border-radius: 20px;
        margin-top: 3rem;
        border: 1px solid rgba(255,255,255,0.18);
        color: rgba(255,255,255,0.85);
        animation: fadeInUp 0.8s ease-out 0.6s both;
    }
    
    /* Loading Animation */
    .loading {
        display: inline-block;
        width: 20px;
        height: 20px;
        border: 3px solid rgba(255,255,255,.3);
        border-radius: 50%;
        border-top-color: #fff;
        animation: spin 1s ease-in-out infinite;
    }
    
    @keyframes spin {
        to { transform: rotate(360deg); }
    }
    
    /* Responsive */
    @media (max-width: 768px) {
        .main-header h1 {
            font-size: 2.5rem;
        }
        
        .modules-grid {
            grid-template-columns: 1fr;
        }
        
        .module-card {
            padding: 1.5rem;
        }
    }
    
    /* Stagger animations for cards */
    .module-card:nth-child(1) { animation-delay: 0.1s; }
    .module-card:nth-child(2) { animation-delay: 0.2s; }
    .module-card:nth-child(3) { animation-delay: 0.3s; }
    .module-card:nth-child(4) { animation-delay: 0.4s; }
</style>
""", unsafe_allow_html=True)

# Animated Header
st.markdown("""
<div class="main-header">
    <h1>🚀 Modular Platform</h1>
    <p>Advanced Multi-Module Development Environment</p>
</div>
""", unsafe_allow_html=True)

# Developer info with enhanced styling
col1, col2 = st.columns([1, 2])
with col1:
    st.markdown('<div class="profile-container">', unsafe_allow_html=True)
    try:
        st.image("kiran.jpeg", width=150, caption="", output_format="PNG")
    except:
        st.markdown("""
        <div style="width: 150px; height: 150px; background: linear-gradient(135deg, #0ea5a8, #1e3a8a); 
                    border-radius: 50%; display: flex; align-items: center; justify-content: center; 
                    color: white; font-size: 3rem; margin: 0 auto;">
            👨‍💻
        </div>
        """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="developer-card">
        <h2>👨‍💻 Vasu Gupta</h2>
        <h4>🏆 Team Ktizo</h4>
        <p><span class="status-indicator status-online"></span>Full Stack Developer</p>
        <p><span class="status-indicator status-online"></span>Cloud Architecture Specialist</p>
        <p><span class="status-indicator status-online"></span>DevOps Engineer</p>
        <p><span class="status-indicator status-warning"></span>AI/ML Integration Expert</p>
    </div>
    """, unsafe_allow_html=True)

# Enhanced Sidebar
st.sidebar.markdown("## 🎯 Navigation Hub")
st.sidebar.markdown("---")

module_choice = st.sidebar.radio(
    "Select Module", 
    [
        "🏠 Dashboard", 
        "☁️ AWS Tools", 
        "🐧 Linux Terminal", 
        "🐍 Python Hub",
        "🖐 Gesture Control"
    ],
    key="module_selector"
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 📊 System Status")
st.sidebar.markdown('<span class="status-indicator status-online"></span>**Platform:** Online', unsafe_allow_html=True)
st.sidebar.markdown('<span class="status-indicator status-online"></span>**Modules:** 4 Active', unsafe_allow_html=True)
st.sidebar.markdown('<span class="status-indicator status-warning"></span>**Camera:** Standby', unsafe_allow_html=True)

# Main content area with enhanced structure
if module_choice == "🏠 Dashboard":
    # Welcome Section
    st.markdown("""
    <div style="text-align: center; margin: 2rem 0; color: white;">
        <h2 style="font-weight: 600;">Welcome to Your Development Platform</h2>
        <p style="font-size: 1.1rem; opacity: 0.9;">Streamline your workflow with integrated tools and automation</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Modules Overview Grid
    st.markdown('<div class="modules-grid">', unsafe_allow_html=True)
    
    # AWS Module Card
    st.markdown("""
    <div class="module-card">
        <div class="module-icon">☁️</div>
        <div class="module-title">AWS Cloud Tools</div>
        <div class="module-description">
            Complete AWS management suite including EC2 instance control, S3 bucket operations, 
            IAM management, and cloud resource monitoring. Deploy and manage your infrastructure with ease.
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Linux Module Card  
    st.markdown("""
    <div class="module-card">
        <div class="module-icon">🐧</div>
        <div class="module-title">Linux Terminal</div>
        <div class="module-description">
            Interactive Linux command execution environment with system monitoring capabilities. 
            Execute commands, monitor resources, and manage your Linux systems efficiently.
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Python Module Card
    st.markdown("""
    <div class="module-card">
        <div class="module-icon">🐍</div>
        <div class="module-title">Python Development Hub</div>
        <div class="module-description">
            Advanced Python toolkit featuring email automation, messaging services, interactive maps, 
            data processing, and API integrations. Your complete Python development environment.
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Gesture Module Card
    st.markdown("""
    <div class="module-card">
        <div class="module-icon">🖐</div>
        <div class="module-title">Gesture Control</div>
        <div class="module-description">
            Revolutionary gesture-based EC2 instance launcher using computer vision. 
            Control your cloud infrastructure with simple hand gestures via webcam interface.
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Features Overview
    st.markdown("---")
    st.markdown("""
    <div style="color: white; text-align: center; margin: 3rem 0;">
        <h3>✨ Platform Features</h3>
    </div>
    """, unsafe_allow_html=True)
    
    feature_col1, feature_col2, feature_col3 = st.columns(3)
    
    with feature_col1:
        st.markdown("""
        <div class="feature-card">
            <h4>🚀 High Performance</h4>
            <p>Optimized for speed and reliability with modern architecture</p>
        </div>
        """, unsafe_allow_html=True)
    
    with feature_col2:
        st.markdown("""
        <div class="feature-card">
            <h4>🔐 Secure</h4>
            <p>Enterprise-grade security with encrypted connections</p>
        </div>
        """, unsafe_allow_html=True)
    
    with feature_col3:
        st.markdown("""
        <div class="feature-card">
            <h4>📱 Responsive</h4>
            <p>Works seamlessly across all devices and screen sizes</p>
        </div>
        """, unsafe_allow_html=True)

elif module_choice == "☁️ AWS Tools":
    st.markdown("""
    <div style="text-align: center; margin: 2rem 0; color: white;">
        <h2>☁️ AWS Cloud Management</h2>
        <p>Manage your AWS infrastructure with professional tools</p>
    </div>
    """, unsafe_allow_html=True)
    try:
        aws_module()
    except Exception as e:
        st.error(f"Error loading AWS module: {e}")
        st.info("Please check if all AWS dependencies are installed")

elif module_choice == "🐧 Linux Terminal":
    st.markdown("""
    <div style="text-align: center; margin: 2rem 0; color: white;">
        <h2>🐧 Linux Command Center</h2>
        <p>Execute and monitor Linux systems interactively</p>
    </div>
    """, unsafe_allow_html=True)
    try:
        linux_module()
    except Exception as e:
        st.error(f"Error loading Linux module: {e}")
        st.info("Please check if all Linux dependencies are installed")

elif module_choice == "🐍 Python Hub":
    st.markdown("""
    <div style="text-align: center; margin: 2rem 0; color: white;">
        <h2>🐍 Python Development Suite</h2>
        <p>Comprehensive Python tools and integrations</p>
    </div>
    """, unsafe_allow_html=True)
    try:
        python_module()
    except Exception as e:
        st.error(f"Error loading Python module: {e}")
        st.info("Please check if all Python dependencies are installed")

elif module_choice == "🖐 Gesture Control":
    st.markdown("""
    <div style="text-align: center; margin: 2rem 0; color: white;">
        <h2>🖐 Gesture-Based Control</h2>
        <p>Launch EC2 instances with intuitive hand gestures</p>
    </div>
    """, unsafe_allow_html=True)
    try:
        gesture_ec2_launcher()
    except Exception as e:
        st.error(f"Error loading Gesture Control: {e}")
        st.info("Please check camera permissions and gesture dependencies")

# Enhanced Footer
st.markdown("""
<div class="footer">
    <h3>🌟 Multi-Module Development Platform</h3>
    <p>Built with ❤️ using Streamlit, Python & Modern Web Technologies</p>
    <p>Professional toolkit for cloud development and automation</p>
    <div style="margin-top: 1rem;">
        <span style="margin: 0 1rem;">🚀 Performance Optimized</span>
        <span style="margin: 0 1rem;">🔒 Security First</span>
        <span style="margin: 0 1rem;">📱 Mobile Responsive</span>
    </div>
</div>
""", unsafe_allow_html=True)