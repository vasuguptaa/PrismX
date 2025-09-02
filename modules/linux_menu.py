import streamlit as st
import subprocess
import platform
import os

# Note: Page configuration is handled in main.py

# Linux Commands Database
commands = {
    "File Operations": {
        "ls": "List directory contents",
        "pwd": "Show current directory",
        "cd": "Change directory",
        "mkdir": "Create a new directory",
        "rmdir": "Remove an empty directory",
        "touch": "Create a new empty file",
        "cp": "Copy files or directories",
        "mv": "Move or rename files",
        "rm": "Remove files",
        "find": "Search for files in a directory"
    },
    "File Viewing & Editing": {
        "cat": "View file content",
        "less": "View file content (scrollable)",
        "more": "View file content (paged)",
        "head": "Show first lines of a file",
        "tail": "Show last lines of a file",
        "nano": "Edit file in nano editor",
        "vim": "Edit file in vim editor",
        "wc": "Count words, lines, and characters",
        "stat": "Show detailed file information",
        "file": "Determine file type"
    },
    "System Information": {
        "whoami": "Show current user",
        "uname -a": "Show system information",
        "hostname": "Show system hostname",
        "uptime": "Show system uptime",
        "df -h": "Show disk usage",
        "du -sh": "Show folder size",
        "top -n 1 -b": "Show running processes (snapshot)",
        "htop": "Interactive process viewer",
        "free -h": "Show memory usage",
        "ps aux": "Show all processes"
    },
    "Networking": {
        "ping -c 4 google.com": "Check network connectivity",
        "ifconfig": "Show network interfaces",
        "ip a": "Show IP addresses",
        "netstat -tuln": "Show listening ports",
        "curl example.com": "Fetch web content",
        "wget example.com": "Download a file",
        "ssh user@host": "SSH into another machine",
        "scp file user@host:/path": "Securely copy files",
        "traceroute google.com": "Trace route to a host",
        "dig google.com": "DNS lookup"
    },
    "User Management": {
        "who": "Show logged-in users",
        "id": "Show user ID and groups",
        "groups": "Show groups for a user",
        "adduser newuser": "Add a new user",
        "passwd": "Change user password",
        "usermod": "Modify a user account",
        "deluser username": "Delete a user",
        "chmod": "Change file permissions",
        "chown": "Change file ownership",
        "sudo": "Run command as superuser"
    }
}

def linux_module():
    st.markdown("""
    <div style="text-align: center; padding: 2rem 0;">
        <h1>🐧 Linux Command Center</h1>
        <p>Interactive Linux command execution and system monitoring</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Check if running on Linux
    if platform.system() != "Linux":
        st.warning("⚠️ This module is designed for Linux systems. Some commands may not work on Windows.")
    
    # Create tabs for different command categories
    tab1, tab2, tab3 = st.tabs(["💻 Command Executor", "📊 System Monitor", "🔧 Custom Commands"])
    
    with tab1:
        st.markdown("### 💻 Linux Command Executor")
        
        # Sidebar Category & Command
        category = st.sidebar.selectbox("📂 Select Category", list(commands.keys()))
        command = st.selectbox("💻 Select Command", list(commands[category].keys()))
        
        # Show description & command syntax
        st.write(f"**📄 Description:** {commands[category][command]}")
        st.code(command, language="bash")
        
        # Auto-run and show output
        if st.button("🚀 Execute Command", key="execute_cmd"):
            try:
                with st.spinner("Executing command..."):
                    result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
                    
                    st.subheader("📜 Output:")
                    if result.stdout:
                        st.code(result.stdout, language="bash")
                    else:
                        st.info("No output from command")
                    
                    if result.stderr:
                        st.error("Error Output:")
                        st.code(result.stderr, language="bash")
                        
                    st.info(f"Return Code: {result.returncode}")
                    
            except subprocess.TimeoutExpired:
                st.error("❌ Command timed out after 30 seconds")
            except Exception as e:
                st.error(f"❌ Error running command: {e}")
    
    with tab2:
        st.markdown("### 📊 System Information")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🖥️ System Info", key="sys_info"):
                try:
                    # Get system information
                    system_info = {
                        "OS": platform.system(),
                        "OS Release": platform.release(),
                        "Architecture": platform.architecture()[0],
                        "Machine": platform.machine(),
                        "Processor": platform.processor(),
                        "Python Version": platform.python_version()
                    }
                    
                    st.markdown("#### System Details:")
                    for key, value in system_info.items():
                        st.write(f"**{key}:** {value}")
                        
                except Exception as e:
                    st.error(f"Error getting system info: {e}")
            
            if st.button("💾 Memory Info", key="mem_info"):
                try:
                    result = subprocess.run("free -h", shell=True, capture_output=True, text=True)
                    if result.stdout:
                        st.code(result.stdout, language="bash")
                except Exception as e:
                    st.error(f"Error getting memory info: {e}")
        
        with col2:
            if st.button("💽 Disk Usage", key="disk_info"):
                try:
                    result = subprocess.run("df -h", shell=True, capture_output=True, text=True)
                    if result.stdout:
                        st.code(result.stdout, language="bash")
                except Exception as e:
                    st.error(f"Error getting disk info: {e}")
            
            if st.button("🌐 Network Info", key="net_info"):
                try:
                    result = subprocess.run("ip a", shell=True, capture_output=True, text=True)
                    if result.stdout:
                        st.code(result.stdout, language="bash")
                except Exception as e:
                    st.error(f"Error getting network info: {e}")
    
    with tab3:
        st.markdown("### 🔧 Custom Command Execution")
        
        custom_command = st.text_input("🔧 Enter Custom Command", placeholder="ls -la")
        
        if st.button("🚀 Run Custom Command", key="custom_cmd"):
            if custom_command:
                try:
                    with st.spinner("Executing custom command..."):
                        result = subprocess.run(custom_command, shell=True, capture_output=True, text=True, timeout=30)
                        
                        st.subheader("📜 Output:")
                        if result.stdout:
                            st.code(result.stdout, language="bash")
                        else:
                            st.info("No output from command")
                        
                        if result.stderr:
                            st.error("Error Output:")
                            st.code(result.stderr, language="bash")
                            
                        st.info(f"Return Code: {result.returncode}")
                        
                except subprocess.TimeoutExpired:
                    st.error("❌ Command timed out after 30 seconds")
                except Exception as e:
                    st.error(f"❌ Error running command: {e}")
            else:
                st.warning("⚠️ Please enter a command")
        
        # Quick command buttons
        st.markdown("### ⚡ Quick Commands")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📁 Current Directory", key="pwd_cmd"):
                try:
                    result = subprocess.run("pwd", shell=True, capture_output=True, text=True)
                    st.code(result.stdout, language="bash")
                except Exception as e:
                    st.error(f"Error: {e}")
        
        with col2:
            if st.button("👤 Current User", key="whoami_cmd"):
                try:
                    result = subprocess.run("whoami", shell=True, capture_output=True, text=True)
                    st.code(result.stdout, language="bash")
                except Exception as e:
                    st.error(f"Error: {e}")
        
        with col3:
            if st.button("⏰ Uptime", key="uptime_cmd"):
                try:
                    result = subprocess.run("uptime", shell=True, capture_output=True, text=True)
                    st.code(result.stdout, language="bash")
                except Exception as e:
                    st.error(f"Error: {e}")

# For standalone use
if __name__ == "__main__":
    linux_module()

