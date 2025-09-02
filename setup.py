#!/usr/bin/env python3
"""
Setup script for Multi-Module Streamlit Platform
"""

import subprocess
import sys
import os

def install_requirements():
    """Install required packages"""
    print("📦 Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ All packages installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing packages: {e}")
        return False

def check_streamlit():
    """Check if Streamlit is available"""
    try:
        import streamlit
        print(f"✅ Streamlit {streamlit.__version__} is available")
        return True
    except ImportError:
        print("❌ Streamlit is not installed")
        return False

def create_config_file():
    """Create a sample configuration file"""
    config_content = """# Configuration file for Multi-Module Streamlit Platform
# Copy this file to .env and fill in your credentials

# AWS Configuration (optional - for AWS features)
AWS_ACCESS_KEY_ID=your_aws_access_key_here
AWS_SECRET_ACCESS_KEY=your_aws_secret_key_here
AWS_DEFAULT_REGION=us-east-1

# Email Configuration (optional - for email features)
GMAIL_ADDRESS=your_gmail_address@gmail.com
GMAIL_APP_PASSWORD=your_gmail_app_password_here

# Twilio Configuration (optional - for SMS features)
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=your_twilio_phone_number
"""
    
    if not os.path.exists("config.env.example"):
        with open("config.env.example", "w") as f:
            f.write(config_content)
        print("📝 Created config.env.example file")
        print("💡 Copy this file to .env and fill in your credentials")

def main():
    """Main setup function"""
    print("🚀 Setting up Multi-Module Streamlit Platform...")
    print("=" * 50)
    
    # Install requirements
    if not install_requirements():
        print("❌ Setup failed. Please check the error messages above.")
        return False
    
    # Check Streamlit
    if not check_streamlit():
        print("❌ Streamlit installation failed.")
        return False
    
    # Create config file
    create_config_file()
    
    print("\n" + "=" * 50)
    print("✅ Setup completed successfully!")
    print("\n🎯 Next steps:")
    print("1. Run the application: streamlit run main.py")
    print("2. Open your browser to the URL shown")
    print("3. Configure AWS credentials in the AWS Tools module (optional)")
    print("4. Configure email settings in the Python Hub module (optional)")
    print("\n📚 For more information, see README.md")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
