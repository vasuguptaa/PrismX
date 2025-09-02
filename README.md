# 🚀 Multi-Module Streamlit Platform

A comprehensive modular platform built with Streamlit that provides various tools and functionalities organized into different modules.

## 📦 Available Modules

### ☁️ AWS Tools
- **EC2 Management**: Launch, terminate, and manage EC2 instances
- **CloudWatch Logs**: Monitor and analyze CloudWatch logs and metrics
- **S3 Operations**: Upload, manage, and organize files in S3 buckets
- **Audio Transcription**: Transcribe audio files using AWS Transcribe
- **RHEL AMI Search**: Search for optimal RHEL AMIs
- **MongoDB Lambda**: Connect to databases via Lambda functions
- **AWS Q Service**: Interactive AWS Q&A and learning

### 🐧 Linux Commands
- **Command Executor**: Execute common Linux commands interactively
- **System Monitor**: Real-time system monitoring and information
- **Custom Commands**: Execute custom Linux commands
- **File Operations**: File management and manipulation tools

### 🐍 Python Hub
- **Email & Messaging**: Send emails via Gmail SMTP and WhatsApp integration
- **Maps & Location**: Interactive maps with geocoding and distance calculations
- **System Tools**: System monitoring, process management, and utilities
- **Web Tools**: Web scraping, search functionality, and web utilities
- **Creative Tools**: Image generation and Python concept demonstrations

## 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd kiran
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   streamlit run main.py
   ```

## 🔧 Configuration

### AWS Configuration
For AWS features, you'll need to configure your AWS credentials:
1. Go to the AWS Tools module
2. Enter your AWS Access Key ID and Secret Access Key in the sidebar
3. Select your preferred AWS region
4. Click "Validate & Save Credentials"

### Email Configuration
For email features:
1. Use Gmail with App Passwords (not regular passwords)
2. Enable 2-factor authentication on your Gmail account
3. Generate an App Password for this application

## 🚀 Features

- **Modular Design**: Each module is independent and can be used separately
- **Interactive UI**: Beautiful Streamlit interface with modern styling
- **Error Handling**: Comprehensive error handling and user feedback
- **Real-time Updates**: Live system monitoring and status updates
- **File Management**: Upload, download, and manage files across platforms
- **Security**: Secure credential management and validation

## 📋 Requirements

- Python 3.7+
- Internet connection for web features
- AWS account (for AWS features)
- Gmail account with App Password (for email features)
- Linux system (for Linux command features)

## 🔒 Security Notes

- Never commit AWS credentials or sensitive information
- Use environment variables for production deployments
- Regularly rotate your AWS access keys
- Keep your Gmail App Passwords secure

## 🐛 Troubleshooting

### Common Issues

1. **Import Errors**: Make sure all dependencies are installed with `pip install -r requirements.txt`
2. **AWS Credentials**: Ensure your AWS credentials are valid and have appropriate permissions
3. **Camera Access**: For hand gesture features, ensure camera permissions are granted
4. **Linux Commands**: Some commands may require sudo privileges

### Getting Help

If you encounter issues:
1. Check the error messages in the Streamlit interface
2. Verify all dependencies are installed correctly
3. Ensure your credentials are properly configured
4. Check the console output for detailed error information

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.

---

**Built with ❤️ using Streamlit and Python**
"# end-internship-proj" 
