import streamlit as st
import webbrowser
import datetime
import urllib.parse
import time
import psutil
import requests
from bs4 import BeautifulSoup
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import json
import io
import base64
import platform

# Try to import optional packages
try:
    from geopy.geocoders import Nominatim
    import folium
    from streamlit_folium import st_folium
    GEOPY_AVAILABLE = True
except ImportError:
    GEOPY_AVAILABLE = False
    # Defer Streamlit warnings until inside python_module()

try:
    from googlesearch import search
    GOOGLE_SEARCH_AVAILABLE = True
except ImportError:
    GOOGLE_SEARCH_AVAILABLE = False
    # Defer Streamlit warnings until inside python_module()

try:
    import twilio
    from twilio.rest import Client
    TWILIO_AVAILABLE = True
except ImportError:
    TWILIO_AVAILABLE = False
    # Defer Streamlit warnings until inside python_module()

def python_module():
    # Show deferred warnings now that page config is guaranteed set
    if not GEOPY_AVAILABLE:
        st.warning("geopy and folium not installed. Maps features will be limited.")
    if not GOOGLE_SEARCH_AVAILABLE:
        st.warning("googlesearch-python not installed. Google search feature will be limited.")
    if not TWILIO_AVAILABLE:
        st.warning("Twilio not installed. SMS/Call features require manual installation.")

    st.markdown("""
    <div style="text-align: center; padding: 2rem 0;">
        <h1>🐍 Python Hub - Advanced Tools</h1>
        <p>Comprehensive Python toolkit for various tasks and automation</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Create tabs for different functionalities
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📧 Email & Messaging", 
        "🗺️ Maps & Location", 
        "💻 System Tools", 
        "🌐 Web Tools", 
        "🎨 Creative Tools"
    ])
    
    # Email & Messaging Tab
    with tab1:
        st.markdown("### 📧 Email & Messaging Tools")
        
        email_tab1, email_tab2 = st.tabs(["📧 Gmail SMTP", "📱 WhatsApp"])
        
        with email_tab1:
            st.markdown("#### 📧 Send Email via Gmail SMTP")
            
            col1, col2 = st.columns([2, 1])
            with col1:
                sender_email = st.text_input("📧 Your Gmail Address", placeholder="youremail@gmail.com")
                sender_password = st.text_input("🔑 App Password", type="password")
                recipient_email = st.text_input("📮 Recipient Email", placeholder="recipient@example.com")
                email_subject = st.text_input("📝 Subject", placeholder="Email subject")
                email_body = st.text_area("✉️ Email Body", placeholder="Write your email content here...", height=150)
                
                if st.button("📤 Send Email", key="send_gmail"):
                    if all([sender_email, sender_password, recipient_email, email_subject, email_body]):
                        try:
                            with st.spinner("📤 Sending email..."):
                                msg = MIMEMultipart()
                                msg['From'] = sender_email
                                msg['To'] = recipient_email
                                msg['Subject'] = email_subject
                                msg.attach(MIMEText(email_body, 'plain'))
                                
                                server = smtplib.SMTP('smtp.gmail.com', 587)
                                server.starttls()
                                server.login(sender_email, sender_password)
                                
                                text = msg.as_string()
                                server.sendmail(sender_email, recipient_email, text)
                                server.quit()
                                
                                st.success("✅ Email sent successfully!")
                                
                        except Exception as e:
                            st.error(f"❌ Error sending email: {str(e)}")
                    else:
                        st.warning("⚠️ Please fill in all required fields.")
            
            with col2:
                st.markdown("#### 📧 Setup Guide")
                st.info("""
                **Gmail App Password Setup:**
                1. Go to Google Account settings
                2. Enable 2-Step Verification
                3. Generate App Password
                4. Use App Password (not regular password)
                """)
        
        with email_tab2:
            st.markdown("#### 📱 WhatsApp Messenger")
            
            number = st.text_input("📞 Phone Number (with country code)", placeholder="+919876543210")
            message = st.text_area("💬 Message", placeholder="Type your message here...", height=100)
            
            if st.button("🚀 Send WhatsApp Message", key="send_whatsapp"):
                if number and message:
                    try:
                        clean_number = number.replace("+", "").replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
                        encoded_message = urllib.parse.quote(message)
                        whatsapp_url = f"https://wa.me/{clean_number}?text={encoded_message}"
                        
                        st.success("✅ WhatsApp link created!")
                        st.markdown(f"[🔗 Open WhatsApp Message]({whatsapp_url})")
                        
                        try:
                            webbrowser.open(whatsapp_url)
                        except:
                            pass
                            
                    except Exception as e:
                        st.error(f"❌ Error creating WhatsApp link: {str(e)}")
                else:
                    st.warning("⚠️ Please fill in both phone number and message.")
    
    # Maps & Location Tab
    with tab2:
        st.markdown("### 🗺️ Maps & Location Tools")
        
        if not GEOPY_AVAILABLE:
            st.error("❌ Maps features require geopy and folium packages. Install with: pip install geopy folium streamlit-folium")
        else:
            maps_tab1, maps_tab2 = st.tabs(["📍 Find Location", "🛣️ Plan Route"])
            
            with maps_tab1:
                location_query = st.text_input("🏠 Enter Location", placeholder="New York, NY or Times Square")
                
                if st.button("🔍 Search Location", key="search_location"):
                    if location_query:
                        try:
                            with st.spinner("🔍 Searching location..."):
                                geolocator = Nominatim(user_agent="PythonHub_v1.0")
                                location = geolocator.geocode(location_query, timeout=10)
                                
                                if location:
                                    st.success(f"📍 Found: {location.address}")
                                    st.info(f"🌍 Coordinates: {location.latitude:.6f}, {location.longitude:.6f}")
                                    
                                    # Create map
                                    m = folium.Map(location=[location.latitude, location.longitude], zoom_start=15)
                                    folium.Marker([location.latitude, location.longitude], 
                                                tooltip="📍 Found Location", 
                                                popup=location.address,
                                                icon=folium.Icon(color='purple', icon='info-sign')).add_to(m)
                                    st_folium(m, width=700, height=400)
                                else:
                                    st.error("❌ Location not found. Try a different search term.")
                        except Exception as e:
                            st.error(f"❌ Search error: {str(e)}")
                    else:
                        st.warning("⚠️ Please enter a location to search.")
            
            with maps_tab2:
                start_location = st.text_input("🚀 Starting Point", placeholder="Enter starting location")
                end_location = st.text_input("🎯 Destination", placeholder="Enter destination")
                
                if st.button("🗺️ Plan Route", key="plan_route"):
                    if start_location and end_location:
                        try:
                            with st.spinner("🗺️ Planning route..."):
                                geolocator = Nominatim(user_agent="PythonHub_v1.0")
                                start_loc = geolocator.geocode(start_location, timeout=10)
                                end_loc = geolocator.geocode(end_location, timeout=10)
                                
                                if start_loc and end_loc:
                                    # Calculate distance
                                    from math import radians, cos, sin, asin, sqrt
                                    
                                    def haversine(lon1, lat1, lon2, lat2):
                                        lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
                                        dlon = lon2 - lon1
                                        dlat = lat2 - lat1
                                        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
                                        return 2 * asin(sqrt(a)) * 6371
                                    
                                    distance = haversine(start_loc.longitude, start_loc.latitude, 
                                                       end_loc.longitude, end_loc.latitude)
                                    
                                    st.success(f"✅ Route planned successfully!")
                                    st.info(f"📏 Distance: {distance:.1f} km")
                                    
                                    # Create route map
                                    center_lat = (start_loc.latitude + end_loc.latitude) / 2
                                    center_lon = (start_loc.longitude + end_loc.longitude) / 2
                                    
                                    m = folium.Map(location=[center_lat, center_lon], zoom_start=8)
                                    folium.Marker([start_loc.latitude, start_loc.longitude], 
                                                tooltip="🚀 Start", popup=start_location,
                                                icon=folium.Icon(color='darkblue', icon='play')).add_to(m)
                                    folium.Marker([end_loc.latitude, end_loc.longitude], 
                                                tooltip="🎯 End", popup=end_location,
                                                icon=folium.Icon(color='orange', icon='stop')).add_to(m)
                                    folium.PolyLine(locations=[[start_loc.latitude, start_loc.longitude], 
                                                             [end_loc.latitude, end_loc.longitude]], 
                                                  color="#0ea5a8", weight=5, opacity=0.8).add_to(m)
                                    st_folium(m, width=700, height=400)
                                else:
                                    st.error("❌ Could not find one or both locations.")
                        except Exception as e:
                            st.error(f"❌ Route planning error: {str(e)}")
                    else:
                        st.warning("⚠️ Please enter both starting point and destination.")
    
    # System Tools Tab
    with tab3:
        st.markdown("### 💻 System Monitoring Tools")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 🧠 Memory (RAM) Information")
            if st.button("🔍 Check RAM Usage", key="check_ram"):
                try:
                    memory = psutil.virtual_memory()
                    
                    st.info(f"""
                    **RAM Statistics:**
                    - Total RAM: {memory.total / (1024**3):.2f} GB
                    - Available: {memory.available / (1024**3):.2f} GB
                    - Used: {memory.used / (1024**3):.2f} GB
                    - Usage: {memory.percent}%
                    """)
                    
                    st.progress(memory.percent / 100)
                    
                except Exception as e:
                    st.error(f"❌ Error reading RAM info: {str(e)}")
        
        with col2:
            st.markdown("#### 🖥️ CPU Information")
            if st.button("🔍 Check CPU Usage", key="check_cpu"):
                try:
                    cpu_percent = psutil.cpu_percent(interval=1)
                    cpu_count = psutil.cpu_count()
                    
                    st.info(f"""
                    **CPU Statistics:**
                    - CPU Usage: {cpu_percent}%
                    - CPU Cores: {cpu_count}
                    """)
                    
                    st.progress(cpu_percent / 100)
                    
                except Exception as e:
                    st.error(f"❌ Error reading CPU info: {str(e)}")
        
        st.markdown("#### 💽 Disk Information")
        if st.button("🔍 Check Disk Usage", key="check_disk"):
            try:
                disk_usage = psutil.disk_usage('/' if platform.system() != 'Windows' else 'C:\\')
                
                st.info(f"""
                **Disk Statistics:**
                - Total Disk: {disk_usage.total / (1024**3):.2f} GB
                - Used: {disk_usage.used / (1024**3):.2f} GB
                - Free: {disk_usage.free / (1024**3):.2f} GB
                - Usage: {(disk_usage.used / disk_usage.total) * 100:.1f}%
                """)
                
                st.progress(disk_usage.used / disk_usage.total)
                
            except Exception as e:
                st.error(f"❌ Error reading disk info: {str(e)}")
    
    # Web Tools Tab
    with tab4:
        st.markdown("### 🌐 Web Tools & Scraping")
        
        web_tab1, web_tab2 = st.tabs(["🔍 Google Search", "🕷️ Web Scraping"])
        
        with web_tab1:
            st.markdown("#### 🔍 Google Search")
            
            if not GOOGLE_SEARCH_AVAILABLE:
                st.error("❌ Google search requires googlesearch-python package. Install with: pip install googlesearch-python")
            else:
                search_query = st.text_input("🔍 Search Query", placeholder="Enter your search terms...")
                num_results = st.slider("Number of Results", min_value=1, max_value=20, value=5)
                
                if st.button("🚀 Search Google", key="google_search"):
                    if search_query:
                        try:
                            with st.spinner("🔍 Searching Google..."):
                                results = list(search(search_query, num_results=num_results))
                                
                                st.success(f"✅ Found {len(results)} results for '{search_query}'")
                                
                                for i, url in enumerate(results, 1):
                                    st.markdown(f"{i}. [{url}]({url})")
                                    
                        except Exception as e:
                            st.error(f"❌ Search error: {str(e)}")
                    else:
                        st.warning("⚠️ Please enter a search query.")
        
        with web_tab2:
            st.markdown("#### 🕷️ Website Data Scraper")
            
            scrape_url = st.text_input("🌐 Website URL", placeholder="https://example.com")
            scrape_type = st.selectbox("Scraping Type", ["Basic Info", "All Text", "All Links"])
            
            if st.button("🕷️ Scrape Website", key="scrape_web"):
                if scrape_url:
                    try:
                        with st.spinner("🕷️ Scraping website..."):
                            headers = {
                                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                            }
                            response = requests.get(scrape_url, headers=headers, timeout=10)
                            response.raise_for_status()
                            
                            soup = BeautifulSoup(response.content, 'html.parser')
                            
                            if scrape_type == "Basic Info":
                                title = soup.find('title')
                                title_text = title.text.strip() if title else "No title found"
                                
                                st.info(f"""
                                **Website Information:**
                                - URL: {scrape_url}
                                - Title: {title_text}
                                - Status Code: {response.status_code}
                                """)
                            
                            elif scrape_type == "All Text":
                                text_content = soup.get_text()
                                cleaned_text = ' '.join(text_content.split())[:2000]
                                st.text_area("Content Preview", cleaned_text, height=300, disabled=True)
                            
                            elif scrape_type == "All Links":
                                links = soup.find_all('a', href=True)
                                st.markdown(f"**Found {len(links)} Links:**")
                                for i, link in enumerate(links[:20], 1):
                                    href = link['href']
                                    text = link.text.strip() or "No text"
                                    st.write(f"{i}. {text[:50]}... - {href}")
                                    
                    except Exception as e:
                        st.error(f"❌ Scraping error: {str(e)}")
                else:
                    st.warning("⚠️ Please enter a website URL.")
    
    # Creative Tools Tab
    with tab5:
        st.markdown("### 🎨 Creative Tools")
        
        creative_tab1, creative_tab2 = st.tabs(["🎨 Create Image", "🐍 Python Concepts"])
        
        with creative_tab1:
            st.markdown("#### 🎨 Create Digital Image")
            
            col1, col2 = st.columns([2, 1])
            with col1:
                img_width = st.slider("Image Width", min_value=100, max_value=800, value=400)
                img_height = st.slider("Image Height", min_value=100, max_value=600, value=300)
                bg_color = st.color_picker("Background Color", value="#0b1020")
                text_content = st.text_input("Text to Add", value="Hello World!")
                text_color = st.color_picker("Text Color", value="#e0f2f1")
                text_size = st.slider("Text Size", min_value=10, max_value=100, value=30)
                
                if st.button("🎨 Generate Image", key="create_image"):
                    try:
                        img = Image.new('RGB', (img_width, img_height), color=bg_color)
                        draw = ImageDraw.Draw(img)
                        
                        if text_content.strip():
                            try:
                                font = ImageFont.truetype("arial.ttf", text_size)
                            except:
                                font = ImageFont.load_default()
                            
                            # Get text size for centering
                            try:
                                bbox = draw.textbbox((0, 0), text_content, font=font)
                                text_width = bbox[2] - bbox[0]
                                text_height = bbox[3] - bbox[1]
                            except AttributeError:
                                text_width, text_height = draw.textsize(text_content, font=font)
                            
                            x = (img_width - text_width) // 2
                            y = (img_height - text_height) // 2
                            draw.text((x, y), text_content, fill=text_color, font=font)
                        
                        st.image(img, caption="Generated Image", use_column_width=True)
                        
                        # Download option
                        buf = io.BytesIO()
                        img.save(buf, format='PNG')
                        buf.seek(0)
                        
                        st.download_button(
                            label="💾 Download Image",
                            data=buf,
                            file_name="generated_image.png",
                            mime="image/png"
                        )
                        
                    except Exception as e:
                        st.error(f"❌ Error generating image: {str(e)}")
            
            with col2:
                st.markdown("#### 🎨 Image Tips")
                st.info("• Try different color combinations\n• Adjust text size for readability\n• Download your creations")
        
        with creative_tab2:
            st.markdown("#### 🐍 Python Concepts: Tuple vs List")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("""
                **📋 Lists**
                - **Mutability:** Mutable (can be changed)
                - **Syntax:** [1, 2, 3, 4]
                - **Performance:** Slower for large datasets
                - **Memory:** More memory usage
                - **Methods:** append(), remove(), pop(), etc.
                - **Use Case:** When you need to modify data
                - **Hashable:** No (can't be dict keys)
                """)
            
            with col2:
                st.markdown("""
                **📦 Tuples**
                - **Mutability:** Immutable (cannot be changed)
                - **Syntax:** (1, 2, 3, 4)
                - **Performance:** Faster for large datasets
                - **Memory:** Less memory usage
                - **Methods:** count(), index() only
                - **Use Case:** For fixed data, coordinates
                - **Hashable:** Yes (can be dict keys)
                """)
            
            # Interactive demonstration
            if st.button("🧪 Run Performance Test", key="perf_test"):
                with st.spinner("Running performance tests..."):
                    import time
                    
                    # Test list creation
                    start_time = time.time()
                    test_list = [i for i in range(100000)]
                    list_time = time.time() - start_time
                    
                    # Test tuple creation
                    start_time = time.time()
                    test_tuple = tuple(i for i in range(100000))
                    tuple_time = time.time() - start_time
                    
                    st.info(f"""
                    **Performance Test Results (100,000 elements):**
                    
                    **Creation Time:**
                    - List:  {list_time:.6f} seconds
                    - Tuple: {tuple_time:.6f} seconds
                    
                    **Winner:** {'Tuple' if tuple_time < list_time else 'List'} for creation
                    """)

# For standalone use
if __name__ == "__main__":
    python_module()