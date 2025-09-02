import streamlit as st
import boto3
import os
import time
import json
import tempfile
from botocore.exceptions import ClientError, NoCredentialsError, BotoCoreError
from datetime import datetime
import threading

# Note: Page configuration is handled in main.py

# Custom CSS for better styling (defer injection until function call)
_AWS_CSS = """
<style>
.main-header {
    font-size: 2.5rem;
    background: linear-gradient(90deg, #FF9500, #FF6B6B);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-align: center;
    margin-bottom: 2rem;
}
.success-box {
    padding: 1rem;
    border-radius: 0.5rem;
    background-color: #d4edda;
    border: 1px solid #c3e6cb;
    color: #155724;
    margin: 1rem 0;
}
.error-box {
    padding: 1rem;
    border-radius: 0.5rem;
    background-color: #f8d7da;
    border: 1px solid #f5c6cb;
    color: #721c24;
    margin: 1rem 0;
}
.info-box {
    padding: 1rem;
    border-radius: 0.5rem;
    background-color: #d1ecf1;
    border: 1px solid #bee5eb;
    color: #0c5460;
    margin: 1rem 0;
}
</style>
"""

# Initialize session state
def initialize_session_state():
    if 'aws_configured' not in st.session_state:
        st.session_state.aws_configured = False
    if 'aws_access_key' not in st.session_state:
        st.session_state.aws_access_key = ""
    if 'aws_secret_key' not in st.session_state:
        st.session_state.aws_secret_key = ""
    if 'aws_region' not in st.session_state:
        st.session_state.aws_region = "us-east-1"
    if 'current_instances' not in st.session_state:
        st.session_state.current_instances = []
    if 'transcription_jobs' not in st.session_state:
        st.session_state.transcription_jobs = []

def validate_aws_credentials(access_key, secret_key, region):
    """Validate AWS credentials by making a test API call"""
    try:
        session = boto3.Session(
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name=region
        )
        sts = session.client('sts')
        identity = sts.get_caller_identity()
        return True, identity
    except Exception as e:
        return False, str(e)

def get_aws_client(service_name, region=None):
    """Get AWS client with current credentials"""
    try:
        if not st.session_state.aws_configured:
            raise Exception("AWS credentials not configured")
        
        return boto3.client(
            service_name,
            aws_access_key_id=st.session_state.aws_access_key,
            aws_secret_access_key=st.session_state.aws_secret_key,
            region_name=region or st.session_state.aws_region
        )
    except Exception as e:
        st.error(f"Failed to create AWS client: {str(e)}")
        return None

def get_aws_resource(service_name, region=None):
    """Get AWS resource with current credentials"""
    try:
        if not st.session_state.aws_configured:
            raise Exception("AWS credentials not configured")
        
        return boto3.resource(
            service_name,
            aws_access_key_id=st.session_state.aws_access_key,
            aws_secret_access_key=st.session_state.aws_secret_key,
            region_name=region or st.session_state.aws_region
        )
    except Exception as e:
        st.error(f"Failed to create AWS resource: {str(e)}")
        return None

def credentials_sidebar():
    """Enhanced credentials sidebar with validation"""
    st.sidebar.header("🔐 AWS Credentials")
    
    if not st.session_state.aws_configured:
        with st.sidebar.form("aws_credentials_form"):
            access_key = st.text_input(
                "AWS Access Key ID",
                value=st.session_state.aws_access_key,
                type="password",
                help="Your IAM user's Access Key ID"
            )
            secret_key = st.text_input(
                "AWS Secret Access Key",
                value=st.session_state.aws_secret_key,
                type="password",
                help="Your IAM user's Secret Access Key"
            )
            region = st.selectbox(
                "Default Region",
                [
                    "us-east-1","us-east-2","us-west-1","us-west-2",
                    "ap-south-1","ap-south-2","ap-southeast-1","ap-southeast-2",
                    "ap-northeast-1","eu-west-1","eu-west-2","eu-central-1"
                ],
                index=0
            )
            submitted = st.form_submit_button("Save Credentials")
            if submitted:
                st.session_state.aws_access_key = access_key.strip()
                st.session_state.aws_secret_key = secret_key.strip()
                st.session_state.aws_region = region
                valid, info = validate_aws_credentials(access_key, secret_key, region)
                if valid:
                    st.session_state.aws_configured = True
                    st.success("✅ Credentials validated and saved.")
                    st.json(info)
                else:
                    st.error(f"❌ Invalid credentials: {info}")
    else:
        st.sidebar.success("✅ AWS Configured")
        if st.sidebar.button("🔄 Reconfigure AWS"):
            st.session_state.aws_configured = False

# Task 1: Enhanced AWS User Case Studies
def aws_case_studies():
    st.header("📚 AWS User Case Studies")
    st.markdown("Real-world examples of how major companies leverage AWS services")
    
    case_studies = {
        "Netflix": {
            "icon": "🎬",
            "industry": "Entertainment/Streaming",
            "use_case": "Global Video Streaming Platform",
            "services": ["EC2", "S3", "CloudFront", "RDS", "Lambda", "ElastiCache"],
            "benefit": "Handles 200+ million subscribers globally with 99.99% uptime",
            "challenge": "Massive scale, global distribution, content delivery",
            "solution": "Multi-region deployment, auto-scaling, CDN optimization"
        },
        "NASA": {
            "icon": "🚀",
            "industry": "Aerospace/Research",
            "use_case": "Mars Rover Data Processing & Analysis",
            "services": ["EC2", "S3", "Lambda", "SageMaker", "Glue", "Redshift"],
            "benefit": "Processes petabytes of space data efficiently and cost-effectively",
            "challenge": "Massive data volumes, complex analysis, mission-critical reliability",
            "solution": "Serverless architecture, machine learning, scalable storage"
        },
        "Airbnb": {
            "icon": "🏠",
            "industry": "Travel/Hospitality",
            "use_case": "Scalable Platform Architecture",
            "services": ["EC2", "RDS", "ElastiCache", "CloudWatch", "ELB", "S3"],
            "benefit": "Supports millions of listings and bookings worldwide",
            "challenge": "Rapid growth, seasonal traffic spikes, global availability",
            "solution": "Auto-scaling groups, load balancing, monitoring"
        },
        "Spotify": {
            "icon": "🎵",
            "industry": "Music/Entertainment",
            "use_case": "Music Streaming & Personalization",
            "services": ["EC2", "S3", "EMR", "Redshift", "Kinesis", "Lambda"],
            "benefit": "Delivers personalized music to 400+ million users",
            "challenge": "Real-time recommendations, massive audio library, global scale",
            "solution": "Big data analytics, streaming data processing, ML-powered recommendations"
        },
        "Capital One": {
            "icon": "🏦",
            "industry": "Financial Services",
            "use_case": "Digital Banking Transformation",
            "services": ["EC2", "RDS", "Lambda", "API Gateway", "KMS", "CloudTrail"],
            "benefit": "Improved security, reduced costs, faster innovation",
            "challenge": "Regulatory compliance, security, legacy system migration",
            "solution": "Cloud-first strategy, microservices, DevSecOps"
        }
    }
    
    # Statistics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Companies Studied", len(case_studies))
    with col2:
        st.metric("Industries Covered", len(set(cs["industry"] for cs in case_studies.values())))
    with col3:
        total_services = sum(len(cs["services"]) for cs in case_studies.values())
        st.metric("AWS Services Used", total_services)
    with col4:
        st.metric("Global Users Served", "1B+")
    
    st.markdown("---")
    
    # Interactive case studies
    for company, details in case_studies.items():
        with st.expander(f"{details['icon']} {company} - {details['use_case']}", expanded=False):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.write(f"**Industry:** {details['industry']}")
                st.write(f"**Challenge:** {details['challenge']}")
                st.write(f"**Solution:** {details['solution']}")
                st.write(f"**Key Benefit:** {details['benefit']}")
            
            with col2:
                st.write("**AWS Services Used:**")
                for service in details['services']:
                    st.write(f"• {service}")
    
    # Architecture diagram placeholder
    st.markdown("---")
    st.subheader("🏗️ Common Architecture Patterns")
    
    patterns = {
        "Three-Tier Web Architecture": "Load Balancer → Web Servers (EC2) → Database (RDS)",
        "Serverless Architecture": "API Gateway → Lambda Functions → DynamoDB",
        "Microservices": "ELB → ECS/EKS Containers → Multiple Databases",
        "Data Lake Architecture": "S3 → Glue → EMR → Redshift → QuickSight"
    }
    
    for pattern, description in patterns.items():
        st.write(f"**{pattern}:** {description}")

# Task 2: Enhanced EC2 Management
def ec2_launch_terminate():
    st.header("🖥️ EC2 Instance Management")
    
    if not st.session_state.aws_configured:
        st.warning("⚠️ Please configure AWS credentials first")
        return
    
    # Instance configuration
    col1, col2, col3 = st.columns(3)
    
    with col1:
        instance_type = st.selectbox(
            "Instance Type", 
            ["t2.micro", "t2.small", "t2.medium", "t3.micro", "t3.small"],
            help="Choose based on your performance needs"
        )
        
    with col2:
        ami_id = st.text_input(
            "AMI ID", 
            value="ami-0c02fb55956c7d316",
            help="Amazon Linux 2 AMI (change if needed)"
        )
        
    with col3:
        key_pair = st.text_input(
            "Key Pair Name", 
            help="Must exist in your AWS account"
        )
    
    # Advanced options
    with st.expander("⚙️ Advanced Options"):
        col1, col2 = st.columns(2)
        with col1:
            security_group = st.text_input(
                "Security Group ID (Optional)", 
                help="Leave blank to use default"
            )
            subnet_id = st.text_input(
                "Subnet ID (Optional)", 
                help="Leave blank for default VPC"
            )
        with col2:
            instance_name = st.text_input(
                "Instance Name Tag", 
                value="StreamlitTest",
                help="Name tag for the instance"
            )
            wait_time = st.slider(
                "Wait time before termination (seconds)", 
                10, 120, 30
            )
    
    # Display current instances
    if st.session_state.current_instances:
        st.subheader("📋 Current Test Instances")
        for instance in st.session_state.current_instances:
            col1, col2, col3 = st.columns([2, 2, 1])
            with col1:
                st.write(f"**ID:** {instance['id']}")
            with col2:
                st.write(f"**Status:** {instance['status']}")
            with col3:
                if st.button(f"Terminate", key=f"term_{instance['id']}"):
                    terminate_instance(instance['id'])
    
    # Launch instance
    if st.button("🚀 Launch Instance", type="primary"):
        if not key_pair:
            st.error("❌ Key Pair name is required!")
            return
        
        launch_instance(instance_type, ami_id, key_pair, security_group, 
                       subnet_id, instance_name, wait_time)

def launch_instance(instance_type, ami_id, key_pair, security_group, 
                   subnet_id, instance_name, wait_time):
    """Launch EC2 instance with proper error handling"""
    try:
        ec2 = get_aws_resource('ec2')
        if not ec2:
            return
        
        # Prepare launch parameters
        launch_params = {
            'ImageId': ami_id,
            'MinCount': 1,
            'MaxCount': 1,
            'InstanceType': instance_type,
            'KeyName': key_pair,
            'TagSpecifications': [{
                'ResourceType': 'instance',
                'Tags': [{'Key': 'Name', 'Value': instance_name}]
            }]
        }
        
        # Add optional parameters
        if security_group:
            launch_params['SecurityGroupIds'] = [security_group]
        if subnet_id:
            launch_params['SubnetId'] = subnet_id
        
        with st.spinner("🚀 Launching EC2 instance..."):
            instances = ec2.create_instances(**launch_params)
            instance = instances[0]
            
            # Add to session state
            st.session_state.current_instances.append({
                'id': instance.id,
                'status': 'pending',
                'launch_time': datetime.now()
            })
            
            st.success(f"✅ Instance launched successfully!")
            st.info(f"**Instance ID:** {instance.id}")
            
            # Wait for running state
            status_placeholder = st.empty()
            with st.spinner("⏳ Waiting for instance to be running..."):
                instance.wait_until_running()
                status_placeholder.success("✅ Instance is now running!")
                
                # Update status in session state
                for i, inst in enumerate(st.session_state.current_instances):
                    if inst['id'] == instance.id:
                        st.session_state.current_instances[i]['status'] = 'running'
                        break
            
            # Auto-termination countdown
            if st.checkbox("Auto-terminate after countdown", value=True):
                countdown_placeholder = st.empty()
                progress_bar = st.progress(0)
                
                for i in range(wait_time):
                    remaining = wait_time - i
                    countdown_placeholder.warning(f"⏰ Auto-terminating in {remaining} seconds...")
                    progress_bar.progress((i + 1) / wait_time)
                    time.sleep(1)
                
                # Terminate
                instance.terminate()
                st.success("✅ Instance terminated automatically!")
                
                # Remove from session state
                st.session_state.current_instances = [
                    inst for inst in st.session_state.current_instances 
                    if inst['id'] != instance.id
                ]
                
                st.rerun()
    
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_msg = e.response['Error']['Message']
        
        if error_code == 'InvalidKeyPair.NotFound':
            st.error(f"❌ Key pair '{key_pair}' not found in region {st.session_state.aws_region}")
        elif error_code == 'InvalidAMIID.NotFound':
            st.error(f"❌ AMI '{ami_id}' not found in region {st.session_state.aws_region}")
        elif error_code == 'UnauthorizedOperation':
            st.error("❌ Insufficient permissions to launch EC2 instances")
        else:
            st.error(f"❌ AWS Error: {error_code} - {error_msg}")
    
    except Exception as e:
        st.error(f"❌ Unexpected error: {str(e)}")

def terminate_instance(instance_id):
    """Terminate specific instance"""
    try:
        ec2 = get_aws_resource('ec2')
        if not ec2:
            return
            
        instance = ec2.Instance(instance_id)
        instance.terminate()
        
        # Remove from session state
        st.session_state.current_instances = [
            inst for inst in st.session_state.current_instances 
            if inst['id'] != instance_id
        ]
        
        st.success(f"✅ Instance {instance_id} terminated!")
        st.rerun()
        
    except Exception as e:
        st.error(f"❌ Error terminating instance: {str(e)}")

# Task 3: Enhanced CloudWatch Logs
def cloudwatch_logs():
    st.header("📊 CloudWatch Log Management")
    
    if not st.session_state.aws_configured:
        st.warning("⚠️ Please configure AWS credentials first")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        limit = st.slider("Number of log groups to fetch", 1, 50, 10)
        log_group_filter = st.text_input("Filter by log group name (optional)")
    
    with col2:
        show_streams = st.checkbox("Show log streams", value=False)
        show_metrics = st.checkbox("Show log group metrics", value=True)
    
    if st.button("🔍 Fetch Log Groups"):
        fetch_cloudwatch_logs(limit, log_group_filter, show_streams, show_metrics)
    
    # Log insights query section
    st.markdown("---")
    st.subheader("🔍 CloudWatch Insights Query")
    
    query = st.text_area(
        "CloudWatch Insights Query",
        value="fields @timestamp, @message\n| sort @timestamp desc\n| limit 20",
        help="Enter your CloudWatch Insights query"
    )
    
    log_group_name = st.text_input("Log Group Name for Query")
    
    if st.button("▶️ Run Insights Query") and log_group_name:
        run_insights_query(log_group_name, query)

def fetch_cloudwatch_logs(limit, log_group_filter, show_streams, show_metrics):
    """Fetch CloudWatch log groups with enhanced information"""
    try:
        logs_client = get_aws_client('logs')
        if not logs_client:
            return
        
        with st.spinner("📊 Fetching CloudWatch log groups..."):
            # Prepare parameters
            params = {'limit': limit}
            if log_group_filter:
                params['logGroupNamePrefix'] = log_group_filter
            
            response = logs_client.describe_log_groups(**params)
            log_groups = response.get('logGroups', [])
            
            if not log_groups:
                st.info("📋 No log groups found matching your criteria")
                return
            
            st.success(f"✅ Found {len(log_groups)} log group(s)")
            
            # Display log groups
            for i, group in enumerate(log_groups, 1):
                with st.expander(f"📋 {group['logGroupName']}", expanded=i <= 3):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Creation Time:** {datetime.fromtimestamp(group['creationTime']/1000)}")
                        st.write(f"**Retention Days:** {group.get('retentionInDays', 'Never expire')}")
                        st.write(f"**Stored Bytes:** {group.get('storedBytes', 0):,}")
                    
                    with col2:
                        if 'metricFilterCount' in group:
                            st.write(f"**Metric Filters:** {group['metricFilterCount']}")
                        if 'kmsKeyId' in group:
                            st.write(f"**Encrypted:** Yes")
                        else:
                            st.write(f"**Encrypted:** No")
                    
                    # Show log streams if requested
                    if show_streams:
                        try:
                            streams_response = logs_client.describe_log_streams(
                                logGroupName=group['logGroupName'],
                                limit=5,
                                orderBy='LastEventTime',
                                descending=True
                            )
                            streams = streams_response.get('logStreams', [])
                            
                            if streams:
                                st.write("**Recent Log Streams:**")
                                for stream in streams:
                                    last_event = datetime.fromtimestamp(stream.get('lastEventTime', 0)/1000)
                                    st.write(f"• {stream['logStreamName']} (Last: {last_event})")
                        except Exception as e:
                            st.write(f"Could not fetch streams: {str(e)}")
    
    except Exception as e:
        st.error(f"❌ Error fetching log groups: {str(e)}")

def run_insights_query(log_group_name, query):
    """Run CloudWatch Insights query"""
    try:
        logs_client = get_aws_client('logs')
        if not logs_client:
            return
        
        with st.spinner("🔍 Running CloudWatch Insights query..."):
            # Start query
            start_time = int((datetime.now().timestamp() - 3600) * 1000)  # 1 hour ago
            end_time = int(datetime.now().timestamp() * 1000)
            
            response = logs_client.start_query(
                logGroupName=log_group_name,
                startTime=start_time,
                endTime=end_time,
                queryString=query
            )
            
            query_id = response['queryId']
            st.info(f"Query started with ID: {query_id}")
            
            # Poll for results
            max_attempts = 30
            for attempt in range(max_attempts):
                result_response = logs_client.get_query_results(queryId=query_id)
                status = result_response['status']
                
                if status == 'Complete':
                    results = result_response.get('results', [])
                    st.success(f"✅ Query completed! Found {len(results)} results")
                    
                    if results:
                        # Convert to displayable format
                        data = []
                        for result in results:
                            row = {}
                            for field in result:
                                row[field['field']] = field['value']
                            data.append(row)
                        
                        st.dataframe(data)
                    else:
                        st.info("No results found")
                    break
                    
                elif status == 'Failed':
                    st.error("❌ Query failed")
                    break
                    
                else:
                    time.sleep(1)
            else:
                st.warning("⏰ Query timeout - check CloudWatch console for results")
    
    except Exception as e:
        st.error(f"❌ Error running insights query: {str(e)}")

# Task 4: Enhanced RHEL AMI Search
def rhel_virtualbox():
    st.header("🐧 RHEL AMI Search & VirtualBox Setup")
    
    if not st.session_state.aws_configured:
        st.warning("⚠️ Please configure AWS credentials first")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        search_filter = st.text_input(
            "AMI Name Filter", 
            value="RHEL*",
            help="Filter AMIs by name pattern"
        )
        architecture = st.selectbox("Architecture", ["x86_64", "arm64"])
    
    with col2:
        max_results = st.slider("Maximum Results", 5, 50, 10)
        include_deprecated = st.checkbox("Include deprecated AMIs", value=False)
    
    if st.button("🔍 Search RHEL AMIs"):
        search_rhel_amis(search_filter, architecture, max_results, include_deprecated)
    
    # VirtualBox installation guide
    st.markdown("---")
    st.subheader("📦 VirtualBox Installation Guide")
    
    virtualbox_script = """
#!/bin/bash
# RHEL VirtualBox Installation Script

# Update system
sudo yum update -y

# Install required packages
sudo yum groupinstall -y "Development Tools"
sudo yum install -y kernel-devel kernel-headers

# Add VirtualBox repository
sudo wget -O /etc/yum.repos.d/virtualbox.repo https://download.virtualbox.org/virtualbox/rpm/rhel/virtualbox.repo

# Import GPG key
sudo rpm --import https://www.virtualbox.org/download/oracle_vbox.asc

# Install VirtualBox
sudo yum install -y VirtualBox-7.0

# Add user to vboxusers group
sudo usermod -aG vboxusers $USER

# Start and enable service
sudo systemctl enable vboxdrv
sudo systemctl start vboxdrv

echo "VirtualBox installation completed!"
echo "Please log out and log back in to apply group changes."
"""
    
    st.code(virtualbox_script, language='bash')
    
    st.info("""
    **Installation Steps:**
    1. Launch a RHEL instance from the AMIs found above
    2. Connect to the instance via SSH
    3. Copy and run the installation script
    4. Reboot the instance after installation
    """)

def search_rhel_amis(search_filter, architecture, max_results, include_deprecated):
    """Search for RHEL AMIs with enhanced filtering"""
    try:
        ec2_client = get_aws_client('ec2')
        if not ec2_client:
            return
        
        with st.spinner("🔍 Searching for RHEL AMIs..."):
            # Prepare filters
            filters = [
                {'Name': 'name', 'Values': [search_filter]},
                {'Name': 'architecture', 'Values': [architecture]},
                {'Name': 'state', 'Values': ['available']}
            ]
            
            if not include_deprecated:
                filters.append({'Name': 'is-public', 'Values': ['true']})
            
            response = ec2_client.describe_images(
                Owners=['309956199498'],  # Red Hat owner ID
                Filters=filters,
                MaxResults=max_results
            )
            
            images = response.get('Images', [])
            
            if not images:
                st.warning("🔍 No RHEL AMIs found matching your criteria")
                return
            
            # Sort by creation date (newest first)
            images.sort(key=lambda x: x.get('CreationDate', ''), reverse=True)
            
            st.success(f"✅ Found {len(images)} RHEL AMI(s)")
            
            # Display results in a more organized way
            for i, img in enumerate(images, 1):
                with st.expander(f"🐧 {img['Name']}", expanded=i <= 3):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.code(f"AMI ID: {img['ImageId']}")
                        st.write(f"**Architecture:** {img.get('Architecture', 'N/A')}")
                        st.write(f"**Virtualization:** {img.get('VirtualizationType', 'N/A')}")
                        st.write(f"**Root Device:** {img.get('RootDeviceType', 'N/A')}")
                    
                    with col2:
                        st.write(f"**Creation Date:** {img.get('CreationDate', 'N/A')}")
                        st.write(f"**State:** {img.get('State', 'N/A')}")
                        st.write(f"**Public:** {img.get('Public', False)}")
                        if 'Description' in img:
                            st.write(f"**Description:** {img['Description'][:100]}...")
                    
                    # Launch instance button
                    if st.button(f"🚀 Launch Instance", key=f"launch_{img['ImageId']}"):
                        st.session_state['selected_ami'] = img['ImageId']
                        st.info(f"Selected AMI: {img['ImageId']} - Use the EC2 Management page to launch")
    
    except Exception as e:
        st.error(f"❌ Error searching AMIs: {str(e)}")

# Task 5: Enhanced S3 Storage Classes
def s3_storage_blog():
    st.header("🗄️ AWS S3 Storage Classes Guide")
    
    storage_classes = {
        "Standard": {
            "icon": "⚡",
            "description": "For frequently accessed data with immediate retrieval",
            "use_case": "Websites, content distribution, big data analytics, mobile applications",
            "durability": "99.999999999% (11 9's)",
            "availability": "99.99%",
            "cost": "Higher storage cost, no retrieval fees",
            "retrieval_time": "Milliseconds"
        },
        "Intelligent-Tiering": {
            "icon": "🧠",
            "description": "Automatically moves objects between access tiers based on usage patterns",
            "use_case": "Data with unknown or changing access patterns, cost optimization",
            "durability": "99.999999999% (11 9's)",
            "availability": "99.9%",
            "cost": "Small monthly monitoring fee, automatic cost optimization",
            "retrieval_time": "Milliseconds to minutes"
        },
        "Standard-IA": {
            "icon": "⏳",
            "description": "For infrequently accessed data that needs rapid access when required",
            "use_case": "Backups, disaster recovery, long-term storage with occasional access",
            "durability": "99.999999999% (11 9's)",
            "availability": "99.9%",
            "cost": "Lower storage cost, retrieval fees apply",
            "retrieval_time": "Milliseconds"
        },
        "One Zone-IA": {
            "icon": "🎯",
            "description": "Lower-cost option for infrequently accessed data in a single AZ",
            "use_case": "Secondary backup copies, re-creatable data",
            "durability": "99.999999999% (11 9's)",
            "availability": "99.5%",
            "cost": "20% less than Standard-IA",
            "retrieval_time": "Milliseconds"
        },
        "Glacier Instant Retrieval": {
            "icon": "🧊",
            "description": "Archive storage with millisecond retrieval for quarterly access",
            "use_case": "Medical images, news media assets, user-generated content archives",
            "durability": "99.999999999% (11 9's)",
            "availability": "99.9%",
            "cost": "Lower storage cost, higher retrieval cost",
            "retrieval_time": "Milliseconds"
        },
        "Glacier Flexible Retrieval": {
            "icon": "❄️",
            "description": "Low-cost storage for archives with flexible retrieval times",
            "use_case": "Long-term backup, data archiving, compliance",
            "durability": "99.999999999% (11 9's)",
            "availability": "99.99% (after restoration)",
            "cost": "Very low storage cost",
            "retrieval_time": "1-5 minutes to 12 hours"
        },
        "Glacier Deep Archive": {
            "icon": "🗃️",
            "description": "Lowest-cost storage for long-term retention and digital preservation",
            "use_case": "Digital preservation, compliance archives, backup for disaster recovery",
            "durability": "99.999999999% (11 9's)",
            "availability": "99.99% (after restoration)",
            "cost": "Lowest storage cost",
            "retrieval_time": "12-48 hours"
        }
    }
    
    # Storage class comparison metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Storage Classes", len(storage_classes))
    with col2:
        st.metric("Durability", "11 9's", help="99.999999999%")
    with col3:
        st.metric("Max Availability", "99.99%")
    with col4:
        st.metric("Retrieval Options", "7 types")
    
    st.markdown("---")
    
    # Interactive storage class explorer
    selected_class = st.selectbox("Select storage class to explore:", list(storage_classes.keys()))
    
    details = storage_classes[selected_class]
    st.subheader(f"{details['icon']} {selected_class}")
    
    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**Description:** {details['description']}")
        st.write(f"**Primary Use Case:** {details['use_case']}")
        st.write(f"**Retrieval Time:** {details['retrieval_time']}")
    with col2:
        st.write(f"**Durability:** {details['durability']}")
        st.write(f"**Availability:** {details['availability']}")
        st.write(f"**Cost Structure:** {details['cost']}")
    
    # Decision tree
    st.markdown("---")
    st.subheader("🌳 Storage Class Decision Tree")
    
    access_frequency = st.radio(
        "How frequently will you access this data?",
        ["Multiple times per day", "Few times per month", "Few times per year", "Rarely (archival)"]
    )
    
    retrieval_speed = st.radio(
        "How quickly do you need to retrieve data?",
        ["Immediately (milliseconds)", "Within minutes", "Within hours", "Can wait days"]
    )
    
    cost_priority = st.radio(
        "What's your priority?",
        ["Minimize storage cost", "Minimize total cost", "Optimize automatically", "Maximize performance"]
    )
    
    # Recommendation logic
    recommendations = {
        ("Multiple times per day", "Immediately (milliseconds)", "Maximize performance"): "Standard",
        ("Few times per month", "Immediately (milliseconds)", "Minimize total cost"): "Standard-IA",
        ("Few times per year", "Immediately (milliseconds)", "Minimize storage cost"): "Glacier Instant Retrieval",
        ("Rarely (archival)", "Within hours", "Minimize storage cost"): "Glacier Flexible Retrieval",
        ("Rarely (archival)", "Can wait days", "Minimize storage cost"): "Glacier Deep Archive"
    }
    
    key = (access_frequency, retrieval_speed, cost_priority)
    recommendation = recommendations.get(key, "Intelligent-Tiering")
    
    if st.button("Get Recommendation"):
        st.success(f"🎯 Recommended Storage Class: **{recommendation}**")
        st.info(f"**Reason:** {storage_classes[recommendation]['description']}")
    
    # Cost calculator
    st.markdown("---")
    st.subheader("💰 Storage Cost Calculator")
    
    data_size_gb = st.number_input("Data size (GB)", min_value=1, value=1000)
    requests_per_month = st.number_input("Requests per month", min_value=0, value=1000)
    
    # Simplified cost calculation (actual costs vary by region)
    cost_per_gb = {
        "Standard": 0.023,
        "Standard-IA": 0.0125,
        "Intelligent-Tiering": 0.023,
        "One Zone-IA": 0.01,
        "Glacier Instant Retrieval": 0.004,
        "Glacier Flexible Retrieval": 0.0036,
        "Glacier Deep Archive": 0.00099
    }
    
    if st.button("Calculate Monthly Costs"):
        st.write("**Estimated Monthly Storage Costs:**")
        for class_name, cost in cost_per_gb.items():
            monthly_cost = data_size_gb * cost
            st.write(f"• {class_name}: ${monthly_cost:.2f}")

# Task 6: Enhanced AWS Q Service
def aws_q_blog():
    st.header("🤖 AWS Q Service - AI-Powered Assistant")
    
    st.write("""
    Amazon Q is a generative AI-powered assistant specifically designed to help developers and 
    IT professionals accelerate their AWS cloud journey.
    """)
    
    # Key features with interactive examples
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🚀 Key Capabilities")
        capabilities = {
            "Code Generation": "Generate CloudFormation templates, Lambda functions, and SDK code",
            "Troubleshooting": "Debug AWS service issues and error messages",
            "Architecture Guidance": "Get best practices and architecture recommendations",
            "Cost Optimization": "Identify cost-saving opportunities and right-sizing",
            "Security Analysis": "Security best practices and compliance guidance",
            "Service Discovery": "Find the right AWS service for your use case"
        }
        
        for capability, description in capabilities.items():
            with st.expander(f"🔧 {capability}"):
                st.write(description)
    
    with col2:
        st.subheader("📊 Service Integration")
        integrations = [
            "AWS Console", "AWS CLI", "VS Code Extension", 
            "JetBrains IDEs", "Amazon CodeCatalyst", "AWS CloudShell"
        ]
        
        for integration in integrations:
            st.write(f"✅ {integration}")
    
    # Interactive Q&A simulator
    st.markdown("---")
    st.subheader("🎯 Try AWS Q (Simulator)")
    
    sample_questions = [
        "How do I create a Lambda function that processes S3 events?",
        "What's the best way to secure my RDS database?",
        "Help me optimize costs for my EC2 instances",
        "Generate a CloudFormation template for a web application",
        "What AWS service should I use for real-time data streaming?"
    ]
    
    selected_question = st.selectbox("Select a sample question:", [""] + sample_questions)
    custom_question = st.text_input("Or ask your own question:")
    
    question = custom_question if custom_question else selected_question
    
    if st.button("Ask AWS Q") and question:
        simulate_aws_q_response(question)

def simulate_aws_q_response(question):
    """Simulate AWS Q responses based on question patterns"""
    responses = {
        "lambda": {
            "answer": """To create a Lambda function that processes S3 events:

1. **Create the Lambda function:**
```python
import json
import boto3

def lambda_handler(event, context):
    s3_client = boto3.client('s3')
    
    for record in event['Records']:
        bucket = record['s3']['bucket']['name']
        key = record['s3']['object']['key']
        
        # Process the S3 object
        response = s3_client.get_object(Bucket=bucket, Key=key)
        
    return {'statusCode': 200}
```

2. **Set up S3 event notification:**
   - Go to S3 bucket properties
   - Add event notification
   - Select Lambda function as destination""",
            "resources": ["Lambda User Guide", "S3 Event Notifications", "IAM Roles for Lambda"]
        },
        "secure": {
            "answer": """To secure your RDS database:

**Network Security:**
- Use VPC with private subnets
- Configure security groups (allow only necessary ports)
- Enable VPC Flow Logs

**Encryption:**
- Enable encryption at rest
- Use SSL/TLS for data in transit
- Manage keys with AWS KMS

**Access Control:**
- Use IAM database authentication
- Create database users with least privilege
- Enable database activity monitoring

**Monitoring:**
- Enable CloudTrail for API calls
- Use RDS Performance Insights
- Set up CloudWatch alarms""",
            "resources": ["RDS Security Guide", "Database Security Best Practices", "VPC Security"]
        },
        "cost": {
            "answer": """EC2 Cost Optimization Strategies:

**Right-sizing:**
- Use AWS Compute Optimizer recommendations
- Monitor CPU and memory utilization
- Consider burstable instances (t3/t4g) for variable workloads

**Purchasing Options:**
- Reserved Instances for predictable workloads (up to 72% savings)
- Spot Instances for fault-tolerant workloads (up to 90% savings)
- Savings Plans for flexible commitments

**Operational Optimization:**
- Schedule instances (stop/start for dev/test)
- Use Auto Scaling groups
- Implement lifecycle policies for EBS snapshots""",
            "resources": ["AWS Cost Explorer", "Trusted Advisor", "EC2 Instance Types Guide"]
        }
    }
    
    # Simple keyword matching for demo
    question_lower = question.lower()
    
    if any(word in question_lower for word in ['lambda', 's3', 'function']):
        response = responses['lambda']
    elif any(word in question_lower for word in ['secure', 'security', 'rds', 'database']):
        response = responses['secure']
    elif any(word in question_lower for word in ['cost', 'optimize', 'ec2', 'save']):
        response = responses['cost']
    else:
        response = {
            "answer": "I'd be happy to help with that question! AWS Q can provide detailed guidance on AWS services, best practices, and troubleshooting. For the most accurate and up-to-date information, please use the actual AWS Q service in the AWS Console.",
            "resources": ["AWS Documentation", "AWS Well-Architected Framework", "AWS Support"]
        }
    
    st.success("🤖 AWS Q Response:")
    st.markdown(response['answer'])
    
    st.subheader("📚 Related Resources:")
    for resource in response['resources']:
        st.write(f"• {resource}")

# Task 7: Enhanced Audio Transcription
def transcribe_audio():
    st.header("🎵 Event-Driven Audio Transcription")
    
    if not st.session_state.aws_configured:
        st.warning("⚠️ Please configure AWS credentials first")
        return
    
    # Job configuration
    col1, col2 = st.columns(2)
    
    with col1:
        job_name = st.text_input(
            "Transcription Job Name", 
            value=f"TranscriptionJob_{int(time.time())}",
            help="Unique name for the transcription job"
        )
        bucket_name = st.text_input(
            "S3 Bucket Name", 
            help="Bucket containing your audio file"
        )
        
    with col2:
        file_name = st.text_input(
            "Audio File Name", 
            help="e.g., audio.mp3, speech.wav, interview.m4a"
        )
        language = st.selectbox(
            "Language", 
            ["en-US", "en-GB", "es-US", "es-ES", "fr-FR", "de-DE", "it-IT", "pt-BR", "ja-JP", "ko-KR"]
        )
    
    # Advanced options
    with st.expander("⚙️ Advanced Transcription Options"):
        col1, col2 = st.columns(2)
        with col1:
            show_speaker_labels = st.checkbox("Enable Speaker Identification", value=False)
            max_speakers = st.slider("Maximum Speakers", 2, 10, 2) if show_speaker_labels else 2
            
        with col2:
            custom_vocabulary = st.text_input("Custom Vocabulary Name (Optional)")
            output_bucket = st.text_input("Output Bucket (Optional)", help="Leave blank to use input bucket")
    
    # File upload option
    st.markdown("---")
    st.subheader("📤 Upload Audio File")
    uploaded_file = st.file_uploader(
        "Choose an audio file", 
        type=['mp3', 'wav', 'm4a', 'flac', 'ogg', 'amr', 'webm']
    )
    
    if uploaded_file and bucket_name:
        if st.button("⬆️ Upload to S3 First"):
            upload_audio_to_s3(uploaded_file, bucket_name)
    
    # Start transcription
    if st.button("🎙️ Start Transcription Job", type="primary"):
        if not all([job_name, bucket_name, file_name]):
            st.error("❌ Please fill in all required fields!")
            return
        
        start_transcription_job(job_name, bucket_name, file_name, language, 
                               show_speaker_labels, max_speakers, custom_vocabulary, output_bucket)
    
    # Show existing jobs
    st.markdown("---")
    st.subheader("📋 Transcription Jobs")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        if st.button("🔄 Refresh Job List"):
            list_transcription_jobs()
    with col2:
        auto_refresh = st.checkbox("Auto-refresh", value=False)
    
    if auto_refresh:
        time.sleep(5)
        st.rerun()
    
    list_transcription_jobs()

def upload_audio_to_s3(uploaded_file, bucket_name):
    """Upload audio file to S3"""
    try:
        s3_client = get_aws_client('s3')
        if not s3_client:
            return
        
        with st.spinner("⬆️ Uploading file to S3..."):
            s3_client.upload_fileobj(uploaded_file, bucket_name, uploaded_file.name)
            st.success(f"✅ Uploaded {uploaded_file.name} to bucket {bucket_name}")
            
    except Exception as e:
        st.error(f"❌ Error uploading file: {str(e)}")

def start_transcription_job(job_name, bucket_name, file_name, language, 
                           show_speaker_labels, max_speakers, custom_vocabulary, output_bucket):
    """Start AWS Transcribe job with enhanced options"""
    try:
        transcribe_client = get_aws_client('transcribe')
        if not transcribe_client:
            return
        
        job_uri = f"s3://{bucket_name}/{file_name}"
        media_format = file_name.split('.')[-1].lower()
        
        # Build job parameters
        job_params = {
            'TranscriptionJobName': job_name,
            'Media': {'MediaFileUri': job_uri},
            'MediaFormat': media_format,
            'LanguageCode': language
        }
        
        # Add optional parameters
        if show_speaker_labels:
            job_params['Settings'] = {
                'ShowSpeakerLabels': True,
                'MaxSpeakerLabels': max_speakers
            }
        
        if custom_vocabulary:
            if 'Settings' not in job_params:
                job_params['Settings'] = {}
            job_params['Settings']['VocabularyName'] = custom_vocabulary
        
        if output_bucket:
            job_params['OutputBucketName'] = output_bucket
        
        with st.spinner("🎙️ Starting transcription job..."):
            response = transcribe_client.start_transcription_job(**job_params)
            
            # Add to session state
            st.session_state.transcription_jobs.append({
                'name': job_name,
                'status': 'IN_PROGRESS',
                'start_time': datetime.now(),
                'language': language,
                'media_uri': job_uri
            })
            
            st.success(f"✅ Transcription job started successfully!")
            st.info(f"**Job Name:** {job_name}")
            st.info(f"**Processing:** {job_uri}")
            st.info(f"**Language:** {language}")
            
            if show_speaker_labels:
                st.info(f"**Speaker Identification:** Enabled (max {max_speakers} speakers)")
            
    except Exception as e:
        st.error(f"❌ Error starting transcription job: {str(e)}")

def list_transcription_jobs():
    """List and manage transcription jobs"""
    try:
        transcribe_client = get_aws_client('transcribe')
        if not transcribe_client:
            return
        
        response = transcribe_client.list_transcription_jobs(MaxResults=20)
        jobs = response.get('TranscriptionJobSummaries', [])
        
        if not jobs:
            st.info("📋 No transcription jobs found")
            return
        
        for job in jobs:
            job_name = job['TranscriptionJobName']
            status = job['TranscriptionJobStatus']
            
            # Status indicator
            if status == 'COMPLETED':
                status_icon = "✅"
            elif status == 'FAILED':
                status_icon = "❌"
            else:
                status_icon = "⏳"
            
            with st.expander(f"{status_icon} {job_name} - {status}"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.write(f"**Language:** {job.get('LanguageCode', 'N/A')}")
                    st.write(f"**Created:** {job.get('CreationTime', 'N/A')}")
                
                with col2:
                    st.write(f"**Status:** {status}")
                    if 'CompletionTime' in job:
                        st.write(f"**Completed:** {job['CompletionTime']}")
                
                with col3:
                    if status == 'COMPLETED':
                        if st.button(f"📄 Get Results", key=f"results_{job_name}"):
                            get_transcription_results(job_name)
                    
                    if st.button(f"🗑️ Delete Job", key=f"delete_{job_name}"):
                        delete_transcription_job(job_name)
                        st.rerun()
    
    except Exception as e:
        st.error(f"❌ Error listing transcription jobs: {str(e)}")

def get_transcription_results(job_name):
    """Get and display transcription results"""
    try:
        transcribe_client = get_aws_client('transcribe')
        if not transcribe_client:
            return
        
        response = transcribe_client.get_transcription_job(TranscriptionJobName=job_name)
        job = response['TranscriptionJob']
        
        if job['TranscriptionJobStatus'] != 'COMPLETED':
            st.warning(f"⏳ Job is not completed yet. Status: {job['TranscriptionJobStatus']}")
            return
        
        # Get the transcript URL
        transcript_uri = job['Transcript']['TranscriptFileUri']
        
        st.success("📄 Transcription Results:")
        st.info(f"**Transcript URL:** {transcript_uri}")
        
        # Note: In a real implementation, you would fetch and parse the transcript
        st.write("""
        **Note:** The transcript is available at the URL above. To view the full results:
        1. Download the JSON file from the S3 URL
        2. Parse the transcript content
        3. If speaker labels were enabled, you'll see speaker segments
        """)
        
    except Exception as e:
        st.error(f"❌ Error getting transcription results: {str(e)}")

def delete_transcription_job(job_name):
    """Delete a transcription job"""
    try:
        transcribe_client = get_aws_client('transcribe')
        if not transcribe_client:
            return
        
        transcribe_client.delete_transcription_job(TranscriptionJobName=job_name)
        st.success(f"✅ Deleted transcription job: {job_name}")
        
    except Exception as e:
        st.error(f"❌ Error deleting transcription job: {str(e)}")

# Task 8: Enhanced MongoDB Lambda Connection
def mongodb_lambda():
    st.header("🍃 Connect Python to MongoDB via AWS Lambda")
    
    st.write("""
    Learn how to create a serverless connection between AWS Lambda and MongoDB 
    for scalable, event-driven applications.
    """)
    
    # Architecture diagram
    st.subheader("🏗️ Architecture Overview")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info("**Trigger**\n• API Gateway\n• S3 Events\n• DynamoDB Streams\n• CloudWatch Events")
    with col2:
        st.success("**AWS Lambda**\n• Python Runtime\n• PyMongo Library\n• Connection Pooling\n• Error Handling")
    with col3:
        st.warning("**MongoDB**\n• Atlas Cloud\n• Self-hosted\n• DocumentDB\n• Connection String")
    
    # Implementation tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📝 Lambda Code", "📦 Deployment", "🔧 Configuration", "🧪 Testing"])
    
    with tab1:
        st.subheader("Lambda Function Implementation")
        
        lambda_code = '''
import json
import pymongo
import os
from pymongo.errors import ConnectionFailure, OperationFailure
import logging

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Global connection (reused across invocations)
client = None

def get_mongo_client():
    """Get MongoDB client with connection reuse"""
    global client
    
    if client is None:
        try:
            # Get connection string from environment variable
            mongo_uri = os.environ['MONGODB_URI']
            
            # Create client with connection pooling
            client = pymongo.MongoClient(
                mongo_uri,
                maxPoolSize=10,
                minPoolSize=1,
                maxIdleTimeMS=30000,
                serverSelectionTimeoutMS=5000,
                socketTimeoutMS=20000
            )
            
            # Test connection
            client.admin.command('ping')
            logger.info("MongoDB connection established")
            
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {str(e)}")
            raise
    
    return client

def lambda_handler(event, context):
    """Main Lambda handler function"""
    
    try:
        # Parse the event
        http_method = event.get('httpMethod', 'POST')
        path_parameters = event.get('pathParameters') or {}
        query_parameters = event.get('queryStringParameters') or {}
        
        # Parse body for POST/PUT requests
        body = {}
        if event.get('body'):
            body = json.loads(event['body'])
        
        # Get MongoDB client and database
        mongo_client = get_mongo_client()
        db = mongo_client[os.environ.get('DATABASE_NAME', 'myapp')]
        collection_name = body.get('collection') or path_parameters.get('collection', 'documents')
        collection = db[collection_name]
        
        # Route based on HTTP method and action
        action = body.get('action') or query_parameters.get('action', 'find')
        
        if http_method == 'GET' or action == 'find':
            result = handle_find(collection, body, query_parameters)
        elif http_method == 'POST' or action == 'insert':
            result = handle_insert(collection, body)
        elif http_method == 'PUT' or action == 'update':
            result = handle_update(collection, body)
        elif http_method == 'DELETE' or action == 'delete':
            result = handle_delete(collection, body, path_parameters)
        else:
            return create_response(400, {'error': 'Unsupported action'})
        
        return create_response(200, result)
        
    except ConnectionFailure:
        logger.error("MongoDB connection failed")
        return create_response(500, {'error': 'Database connection failed'})
    
    except OperationFailure as e:
        logger.error(f"MongoDB operation failed: {str(e)}")
        return create_response(400, {'error': f'Database operation failed: {str(e)}'})
    
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return create_response(500, {'error': 'Internal server error'})

def handle_find(collection, body, query_params):
    """Handle find operations"""
    query = body.get('query', {})
    limit = int(query_params.get('limit', body.get('limit', 100)))
    skip = int(query_params.get('skip', body.get('skip', 0)))
    sort_field = query_params.get('sort', body.get('sort'))
    
    cursor = collection.find(query).limit(limit).skip(skip)
    
    if sort_field:
        sort_order = pymongo.DESCENDING if query_params.get('order') == 'desc' else pymongo.ASCENDING
        cursor = cursor.sort(sort_field, sort_order)
    
    documents = list(cursor)
    
    # Convert ObjectId to string for JSON serialization
    for doc in documents:
        if '_id' in doc:
            doc['_id'] = str(doc['_id'])
    
    return {
        'documents': documents,
        'count': len(documents),
        'total': collection.count_documents(query)
    }

def handle_insert(collection, body):
    """Handle insert operations"""
    documents = body.get('documents', [body.get('document', {})])
    
    if not documents or not any(documents):
        raise ValueError("No documents provided for insertion")
    
    if len(documents) == 1:
        result = collection.insert_one(documents[0])
        return {
            'inserted_id': str(result.inserted_id),
            'acknowledged': result.acknowledged
        }
    else:
        result = collection.insert_many(documents)
        return {
            'inserted_ids': [str(id) for id in result.inserted_ids],
            'acknowledged': result.acknowledged,
            'inserted_count': len(result.inserted_ids)
        }

def handle_update(collection, body):
    """Handle update operations"""
    query = body.get('query', {})
    update = body.get('update', {})
    upsert = body.get('upsert', False)
    multi = body.get('multi', False)
    
    if not query or not update:
        raise ValueError("Query and update parameters are required")
    
    if multi:
        result = collection.update_many(query, update, upsert=upsert)
        return {
            'matched_count': result.matched_count,
            'modified_count': result.modified_count,
            'upserted_id': str(result.upserted_id) if result.upserted_id else None,
            'acknowledged': result.acknowledged
        }
    else:
        result = collection.update_one(query, update, upsert=upsert)
        return {
            'matched_count': result.matched_count,
            'modified_count': result.modified_count,
            'upserted_id': str(result.upserted_id) if result.upserted_id else None,
            'acknowledged': result.acknowledged
        }

def handle_delete(collection, body, path_params):
    """Handle delete operations"""
    query = body.get('query', {})
    multi = body.get('multi', False)
    
    # Allow deletion by ID from path parameters
    if 'id' in path_params:
        query = {'_id': pymongo.ObjectId(path_params['id'])}
    
    if not query:
        raise ValueError("Query parameter is required for deletion")
    
    if multi:
        result = collection.delete_many(query)
        return {
            'deleted_count': result.deleted_count,
            'acknowledged': result.acknowledged
        }
    else:
        result = collection.delete_one(query)
        return {
            'deleted_count': result.deleted_count,
            'acknowledged': result.acknowledged
        }

def create_response(status_code, body):
    """Create HTTP response"""
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE',
            'Access-Control-Allow-Headers': 'Content-Type'
        },
        'body': json.dumps(body, default=str)
    }
'''
        
        st.code(lambda_code, language='python')
        
        st.info("""
        **Key Features of this implementation:**
        • Connection pooling for better performance
        • Comprehensive error handling
        • Support for all CRUD operations
        • RESTful API design
        • Proper logging and monitoring
        • JSON serialization of MongoDB ObjectIds
        """)
    
    with tab2:
        st.subheader("📦 Deployment Guide")
        
        # Requirements file
        st.write("**1. Create requirements.txt:**")
        requirements = '''pymongo==4.6.1
dnspython==2.4.2
certifi==2023.11.17'''
        st.code(requirements, language='text')
        
        # Deployment script
        st.write("**2. Deployment Script:**")
        deployment_script = '''#!/bin/bash

# Create deployment package
mkdir lambda_package
cd lambda_package

# Install dependencies
pip install -r ../requirements.txt -t .

# Copy Lambda function code
cp ../lambda_function.py .

# Create deployment ZIP
zip -r ../mongodb_lambda.zip .

# Clean up
cd ..
rm -rf lambda_package

# Deploy using AWS CLI
aws lambda create-function \\
    --function-name mongodb-connector \\
    --runtime python3.9 \\
    --role arn:aws:iam::YOUR_ACCOUNT:role/lambda-mongodb-role \\
    --handler lambda_function.lambda_handler \\
    --zip-file fileb://mongodb_lambda.zip \\
    --timeout 30 \\
    --memory-size 256 \\
    --environment Variables='{
        "MONGODB_URI":"mongodb+srv://user:pass@cluster.mongodb.net/",
        "DATABASE_NAME":"myapp"
    }'

echo "Lambda function deployed successfully!"'''
        
        st.code(deployment_script, language='bash')
        
        # Terraform option
        st.write("**3. Alternative: Terraform Deployment:**")
        terraform_code = '''resource "aws_lambda_function" "mongodb_connector" {
  filename         = "mongodb_lambda.zip"
  function_name    = "mongodb-connector"
  role            = aws_iam_role.lambda_role.arn
  handler         = "lambda_function.lambda_handler"
  runtime         = "python3.9"
  timeout         = 30
  memory_size     = 256

  environment {
    variables = {
      MONGODB_URI   = var.mongodb_uri
      DATABASE_NAME = var.database_name
    }
  }
}

resource "aws_iam_role" "lambda_role" {
  name = "lambda-mongodb-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      }
    ]
  })
}'''
        st.code(terraform_code, language='hcl')
    
    with tab3:
        st.subheader("🔧 Configuration & Security")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Environment Variables:**")
            env_vars = {
                "MONGODB_URI": "Your MongoDB connection string",
                "DATABASE_NAME": "Default database name",
                "LOG_LEVEL": "INFO (or DEBUG for development)",
                "CONNECTION_TIMEOUT": "5000 (milliseconds)",
                "MAX_POOL_SIZE": "10"
            }
            
            for var, desc in env_vars.items():
                st.write(f"• **{var}:** {desc}")
        
        with col2:
            st.write("**IAM Permissions:**")
            iam_policy = '''{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents"
      ],
      "Resource": "arn:aws:logs:*:*:*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "secretsmanager:GetSecretValue"
      ],
      "Resource": "arn:aws:secretsmanager:*:*:secret:mongodb/*"
    }
  ]
}'''
            st.code(iam_policy, language='json')
        
        st.markdown("---")
        st.write("**Security Best Practices:**")
        security_practices = [
            "Store MongoDB URI in AWS Secrets Manager, not environment variables",
            "Use VPC endpoints for private connectivity",
            "Enable MongoDB authentication and SSL/TLS",
            "Implement proper error handling to avoid information leakage",
            "Use least privilege IAM policies",
            "Enable Lambda function logging and monitoring",
            "Implement rate limiting and input validation",
            "Use MongoDB Atlas IP whitelisting"
        ]
        
        for practice in security_practices:
            st.write(f"✅ {practice}")
    
    with tab4:
        st.subheader("🧪 Testing & Examples")
        
        # API examples
        st.write("**API Gateway Integration Examples:**")
        
        examples = {
            "Insert Document": {
                "method": "POST",
                "path": "/mongodb",
                "body": '''{
  "action": "insert",
  "collection": "users",
  "document": {
    "name": "John Doe",
    "email": "john@example.com",
    "age": 30
  }
}'''
            },
            "Find Documents": {
                "method": "GET",
                "path": "/mongodb?action=find&limit=10",
                "body": '''{
  "collection": "users",
  "query": {
    "age": {"$gte": 18}
  }
}'''
            },
            "Update Document": {
                "method": "PUT",
                "path": "/mongodb",
                "body": '''{
  "action": "update",
  "collection": "users",
  "query": {"email": "john@example.com"},
  "update": {"$set": {"age": 31}}
}'''
            },
            "Delete Document": {
                "method": "DELETE",
                "path": "/mongodb/user/60f1b2b3c4d5e6f7a8b9c0d1",
                "body": "{}"
            }
        }
        
        for title, example in examples.items():
            with st.expander(f"📝 {title}"):
                st.write(f"**Method:** {example['method']}")
                st.write(f"**Path:** {example['path']}")
                if example['body'] != "{}":
                    st.write("**Request Body:**")
                    st.code(example['body'], language='json')
        
        # Testing script
        st.markdown("---")
        st.write("**Local Testing Script:**")
        test_script = '''import json
import boto3
from lambda_function import lambda_handler

def test_lambda_locally():
    """Test Lambda function locally"""
    
    # Test insert
    insert_event = {
        'httpMethod': 'POST',
        'body': json.dumps({
            'action': 'insert',
            'collection': 'test_collection',
            'document': {
                'name': 'Test User',
                'created_at': '2024-01-01T00:00:00Z'
            }
        })
    }
    
    response = lambda_handler(insert_event, {})
    print("Insert Response:", response)
    
    # Test find
    find_event = {
        'httpMethod': 'GET',
        'queryStringParameters': {
            'action': 'find',
            'limit': '10'
        },
        'body': json.dumps({
            'collection': 'test_collection',
            'query': {}
        })
    }
    
    response = lambda_handler(find_event, {})
    print("Find Response:", response)

if __name__ == '__main__':
    test_lambda_locally()'''
        
        st.code(test_script, language='python')

# Task 9: Enhanced S3 Upload
def s3_upload():
    st.header("☁️ Advanced S3 File Upload")
    
    if not st.session_state.aws_configured:
        st.warning("⚠️ Please configure AWS credentials first")
        return
    
    # Upload configuration
    col1, col2 = st.columns(2)
    
    with col1:
        bucket_name = st.text_input(
            "S3 Bucket Name", 
            help="Enter your S3 bucket name"
        )
        folder_path = st.text_input(
            "Folder Path (Optional)", 
            help="e.g., uploads/images/"
        )
    
    with col2:
        storage_class = st.selectbox(
            "Storage Class",
            ["STANDARD", "STANDARD_IA", "INTELLIGENT_TIERING", "GLACIER", "DEEP_ARCHIVE"]
        )
        make_public = st.checkbox("Make files public", value=False)
    
    # File upload options
    st.subheader("📤 Upload Options")
    
    upload_method = st.radio(
        "Choose upload method:",
        ["Single File Upload", "Multiple Files Upload", "Drag & Drop"]
    )
    
    uploaded_files = []
    
    if upload_method == "Single File Upload":
        uploaded_file = st.file_uploader("Choose a file")
        if uploaded_file:
            uploaded_files = [uploaded_file]
    
    elif upload_method == "Multiple Files Upload":
        uploaded_files = st.file_uploader(
            "Choose multiple files", 
            accept_multiple_files=True
        )
    
    else:  # Drag & Drop
        st.info("📁 Drag and drop files using the file uploader below:")
        uploaded_files = st.file_uploader(
            "Drag and drop files here", 
            accept_multiple_files=True
        )
    
    # Advanced options
    with st.expander("⚙️ Advanced Upload Options"):
        col1, col2 = st.columns(2)
        
        with col1:
            custom_metadata = st.text_area(
                "Custom Metadata (JSON)",
                value='{"uploaded_by": "streamlit", "environment": "development"}',
                help="Add custom metadata to uploaded files"
            )
            
        with col2:
            tags = st.text_input(
                "Tags (key=value, comma-separated)",
                value="Environment=dev,Project=demo",
                help="Add tags to uploaded files"
            )
            
            encryption = st.selectbox(
                "Server-Side Encryption",
                ["None", "AES256", "aws:kms"]
            )
    
    # Upload progress and results
    if uploaded_files and bucket_name:
        if st.button("🚀 Upload Files", type="primary"):
            upload_files_to_s3(uploaded_files, bucket_name, folder_path, storage_class, 
                             make_public, custom_metadata, tags, encryption)
    
    # Bucket management
    st.markdown("---")
    st.subheader("🗂️ Bucket Management")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📋 List Bucket Contents"):
            if bucket_name:
                list_bucket_contents(bucket_name)
            else:
                st.error("Please enter a bucket name")
    
    with col2:
        if st.button("📊 Bucket Statistics"):
            if bucket_name:
                get_bucket_statistics(bucket_name)
            else:
                st.error("Please enter a bucket name")

def upload_files_to_s3(uploaded_files, bucket_name, folder_path, storage_class, 
                      make_public, custom_metadata, tags, encryption):
    """Upload multiple files to S3 with advanced options"""
    try:
        s3_client = get_aws_client('s3')
        if not s3_client:
            return
        
        # Parse metadata and tags
        try:
            metadata = json.loads(custom_metadata) if custom_metadata else {}
        except json.JSONDecodeError:
            st.error("❌ Invalid JSON in custom metadata")
            return
        
        tag_dict = {}
        if tags:
            for tag in tags.split(','):
                if '=' in tag:
                    key, value = tag.split('=', 1)
                    tag_dict[key.strip()] = value.strip()
        
        # Upload progress
        progress_bar = st.progress(0)
        status_text = st.empty()
        results = []
        
        for i, uploaded_file in enumerate(uploaded_files):
            # Construct S3 key
            s3_key = uploaded_file.name
            if folder_path:
                folder_path = folder_path.rstrip('/')
                s3_key = f"{folder_path}/{s3_key}"
            
            status_text.text(f"Uploading {uploaded_file.name}...")
            
            try:
                # Prepare upload parameters
                upload_args = {
                    'Bucket': bucket_name,
                    'Key': s3_key,
                    'Body': uploaded_file.getvalue(),
                    'StorageClass': storage_class,
                    'Metadata': metadata
                }
                
                # Add encryption
                if encryption == "AES256":
                    upload_args['ServerSideEncryption'] = 'AES256'
                elif encryption == "aws:kms":
                    upload_args['ServerSideEncryption'] = 'aws:kms'
                
                # Add ACL if public
                if make_public:
                    upload_args['ACL'] = 'public-read'
                
                # Upload file
                s3_client.put_object(**upload_args)
                
                # Add tags if specified
                if tag_dict:
                    tag_set = [{'Key': k, 'Value': v} for k, v in tag_dict.items()]
                    s3_client.put_object_tagging(
                        Bucket=bucket_name,
                        Key=s3_key,
                        Tagging={'TagSet': tag_set}
                    )
                
                # Generate URL
                if make_public:
                    file_url = f"https://{bucket_name}.s3.amazonaws.com/{s3_key}"
                else:
                    file_url = f"s3://{bucket_name}/{s3_key}"
                
                results.append({
                    'name': uploaded_file.name,
                    'key': s3_key,
                    'size': len(uploaded_file.getvalue()),
                    'storage_class': storage_class,
                    'url': file_url,
                    'status': 'Success'
                })
                
            except Exception as e:
                results.append({
                    'name': uploaded_file.name,
                    'status': 'Failed',
                    'error': str(e)
                })
            
            # Update progress
            progress_bar.progress((i + 1) / len(uploaded_files))
        
        # Display results
        status_text.text("Upload completed!")
        
        success_count = len([r for r in results if r['status'] == 'Success'])
        failed_count = len(results) - success_count
        
        if success_count > 0:
            st.success(f"✅ Successfully uploaded {success_count} file(s)")
        
        if failed_count > 0:
            st.error(f"❌ Failed to upload {failed_count} file(s)")
        
        # Detailed results
        st.subheader("📋 Upload Results")
        
        for result in results:
            if result['status'] == 'Success':
                with st.expander(f"✅ {result['name']}"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**S3 Key:** {result['key']}")
                        st.write(f"**Size:** {result['size']:,} bytes")
                    with col2:
                        st.write(f"**Storage Class:** {result['storage_class']}")
                        st.write(f"**URL:** {result['url']}")
            else:
                with st.expander(f"❌ {result['name']} (Failed)"):
                    st.error(f"Error: {result['error']}")
        
    except Exception as e:
        st.error(f"❌ Upload error: {str(e)}")

def list_bucket_contents(bucket_name, max_keys=50):
    """List S3 bucket contents with details"""
    try:
        s3_client = get_aws_client('s3')
        if not s3_client:
            return
        
        with st.spinner(f"📋 Listing contents of bucket '{bucket_name}'..."):
            response = s3_client.list_objects_v2(
                Bucket=bucket_name,
                MaxKeys=max_keys
            )
            
            objects = response.get('Contents', [])
            
            if not objects:
                st.info("📁 Bucket is empty or doesn't exist")
                return
            
            st.success(f"✅ Found {len(objects)} object(s) in bucket")
            
            # Display objects
            for obj in objects:
                with st.expander(f"📄 {obj['Key']}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Size:** {obj['Size']:,} bytes")
                        st.write(f"**Last Modified:** {obj['LastModified']}")
                        st.write(f"**Storage Class:** {obj.get('StorageClass', 'STANDARD')}")
                    
                    with col2:
                        st.write(f"**ETag:** {obj['ETag']}")
                        
                        # Generate presigned URL
                        if st.button(f"🔗 Generate Download URL", key=f"url_{obj['Key']}"):
                            try:
                                url = s3_client.generate_presigned_url(
                                    'get_object',
                                    Params={'Bucket': bucket_name, 'Key': obj['Key']},
                                    ExpiresIn=3600
                                )
                                st.code(url)
                                st.info("⏰ URL expires in 1 hour")
                            except Exception as e:
                                st.error(f"Failed to generate URL: {str(e)}")
                        
                        # Delete button
                        if st.button(f"🗑️ Delete", key=f"del_{obj['Key']}"):
                            delete_s3_object(bucket_name, obj['Key'])
    
    except Exception as e:
        st.error(f"❌ Error listing bucket contents: {str(e)}")

def get_bucket_statistics(bucket_name):
    """Get S3 bucket statistics"""
    try:
        s3_client = get_aws_client('s3')
        cloudwatch = get_aws_client('cloudwatch')
        
        if not s3_client or not cloudwatch:
            return
        
        with st.spinner(f"📊 Getting statistics for bucket '{bucket_name}'..."):
            # Get bucket location
            try:
                location = s3_client.get_bucket_location(Bucket=bucket_name)
                region = location.get('LocationConstraint') or 'us-east-1'
            except:
                region = 'Unknown'
            
            # Get bucket size and object count from CloudWatch
            import datetime
            end_time = datetime.datetime.utcnow()
            start_time = end_time - datetime.timedelta(days=1)
            
            # Bucket size metric
            try:
                size_response = cloudwatch.get_metric_statistics(
                    Namespace='AWS/S3',
                    MetricName='BucketSizeBytes',
                    Dimensions=[
                        {'Name': 'BucketName', 'Value': bucket_name},
                        {'Name': 'StorageType', 'Value': 'StandardStorage'}
                    ],
                    StartTime=start_time,
                    EndTime=end_time,
                    Period=86400,
                    Statistics=['Average']
                )
                
                bucket_size = 0
                if size_response['Datapoints']:
                    bucket_size = size_response['Datapoints'][0]['Average']
                
            except:
                bucket_size = 0
            
            # Object count metric
            try:
                count_response = cloudwatch.get_metric_statistics(
                    Namespace='AWS/S3',
                    MetricName='NumberOfObjects',
                    Dimensions=[
                        {'Name': 'BucketName', 'Value': bucket_name},
                        {'Name': 'StorageType', 'Value': 'AllStorageTypes'}
                    ],
                    StartTime=start_time,
                    EndTime=end_time,
                    Period=86400,
                    Statistics=['Average']
                )
                
                object_count = 0
                if count_response['Datapoints']:
                    object_count = int(count_response['Datapoints'][0]['Average'])
                
            except:
                object_count = 0
            
            # Display statistics
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Bucket Size", f"{bucket_size / 1024 / 1024:.2f} MB" if bucket_size > 0 else "Unknown")
            with col2:
                st.metric("Object Count", object_count if object_count > 0 else "Unknown")
            with col3:
                st.metric("Region", region)
            
            # Bucket configuration
            try:
                # Get bucket versioning
                versioning = s3_client.get_bucket_versioning(Bucket=bucket_name)
                versioning_status = versioning.get('Status', 'Disabled')
                
                # Get bucket encryption
                try:
                    encryption = s3_client.get_bucket_encryption(Bucket=bucket_name)
                    encryption_status = "Enabled"
                except:
                    encryption_status = "Disabled"
                
                # Get bucket policy
                try:
                    s3_client.get_bucket_policy(Bucket=bucket_name)
                    policy_status = "Has Policy"
                except:
                    policy_status = "No Policy"
                
                st.subheader("🔧 Bucket Configuration")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.info(f"**Versioning:** {versioning_status}")
                with col2:
                    st.info(f"**Encryption:** {encryption_status}")
                with col3:
                    st.info(f"**Bucket Policy:** {policy_status}")
                
            except Exception as e:
                st.warning(f"Could not retrieve all bucket configuration: {str(e)}")
    
    except Exception as e:
        st.error(f"❌ Error getting bucket statistics: {str(e)}")

def delete_s3_object(bucket_name, object_key):
    """Delete an S3 object"""
    try:
        s3_client = get_aws_client('s3')
        if not s3_client:
            return
        
        s3_client.delete_object(Bucket=bucket_name, Key=object_key)
        st.success(f"✅ Deleted {object_key}")
        st.rerun()
        
    except Exception as e:
        st.error(f"❌ Error deleting object: {str(e)}")

def hand_gesture_ec2():
    """Hand gesture controlled EC2 launcher"""
    st.markdown("## 🖐️ Hand Gesture Controlled EC2 Launcher")
    st.write("Show an **open palm** to launch an EC2 instance (no key pair).")
    
    if not st.session_state.aws_configured:
        st.error("⚠️ AWS credentials not configured. Please configure them in the sidebar first.")
        return
    
    # Import required libraries
    try:
        import cv2
        import numpy as np
        import time
        from datetime import datetime
    except ImportError as e:
        st.error(f"Required libraries not installed: {e}")
        st.info("Please install opencv-python and numpy: `pip install opencv-python numpy`")
        return
    
    def detect_hand_gesture(frame):
        """Simple skin-color based hand detection. Returns 'open' or 'closed'."""
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        lower_skin = np.array([0, 20, 70], dtype=np.uint8)
        upper_skin = np.array([20, 255, 255], dtype=np.uint8)

        mask = cv2.inRange(hsv, lower_skin, upper_skin)
        mask = cv2.GaussianBlur(mask, (5, 5), 0)

        contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

        if contours and len(contours) > 0:
            cnt = max(contours, key=lambda x: cv2.contourArea(x))
            hull = cv2.convexHull(cnt, returnPoints=False)

            if hull is not None and len(hull) > 3:
                defects = cv2.convexityDefects(cnt, hull)
                if defects is not None:
                    finger_count = 0
                    for i in range(defects.shape[0]):
                        s, e, f, d = defects[i, 0]
                        if d > 10000:
                            finger_count += 1
                    if finger_count >= 4:
                        return "open"
        return "closed"
    
    run_cam = st.checkbox("Start Camera")
    placeholder = st.empty()
    
    if run_cam:
        cap = cv2.VideoCapture(0)
        last_launch_time = None
        
        if not cap.isOpened():
            st.error("❌ Could not open camera. Please check camera permissions.")
            return
        
        st.info("📹 Camera started. Show an open palm to launch an EC2 instance.")
        
        # Create a container for the video feed
        video_container = st.container()
        
        with video_container:
            while run_cam:
                ret, frame = cap.read()
                if not ret:
                    break

                frame = cv2.flip(frame, 1)
                gesture = detect_hand_gesture(frame)

                if gesture == "open":
                    if last_launch_time is None or (time.time() - last_launch_time) > 10:
                        st.write(f"🖐 Open palm detected at {datetime.now()} — Launching EC2 instance...")
                        try:
                            # Use the existing launch_instance function
                            instance_id = launch_instance(
                                instance_type='t2.micro',
                                ami_id='ami-0c02fb55956c7d316',  # Amazon Linux 2 AMI
                                key_pair='',
                                security_group='',
                                subnet_id='',
                                instance_name='Hand-Gesture-Launched',
                                wait_time=0
                            )
                            st.success(f"✅ EC2 instance launched: {instance_id}")
                        except Exception as e:
                            st.error(f"❌ Error launching EC2: {e}")
                        last_launch_time = time.time()

                # Show camera feed in Streamlit
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                placeholder.image(frame_rgb, channels="RGB", caption="Camera Feed")
                
                # Add a small delay to prevent overwhelming the UI
                time.sleep(0.1)

        cap.release()
        st.info("📹 Camera stopped.")

def main():
    st.markdown('<h1 class="main-header">☁️ AWS Project Management Dashboard</h1>', unsafe_allow_html=True)
    
    # Sidebar for credentials and navigation
    credentials_sidebar()
    
    # Main menu
    st.sidebar.header("📋 Project Menu")
    
    menu_options = {
        "🏠 Home": "home",
        "📚 AWS Case Studies": "case_studies",
        "🖥️ EC2 Management": "ec2",
        "📊 CloudWatch Logs": "cloudwatch",
        "🐧 RHEL AMI Search": "rhel",
        "🗄️ S3 Storage Classes": "s3_classes",
        "🤖 AWS Q Service": "aws_q",
        "🎵 Audio Transcription": "transcribe",
        "🍃 MongoDB Lambda": "mongodb",
        "☁️ S3 Upload": "s3_upload",
        "🖐️ Hand Gesture EC2": "hand_gesture"
    }
    
    selected = st.sidebar.selectbox("Select a service:", list(menu_options.keys()))
    
    # Add useful links in sidebar
    st.sidebar.markdown("---")
    st.sidebar.subheader("🔗 Useful Links")
    st.sidebar.markdown("""
    - [AWS Console](https://console.aws.amazon.com)
    - [AWS Documentation](https://docs.aws.amazon.com)
    - [AWS CLI Reference](https://awscli.amazonaws.com/v2/documentation/api/latest/index.html)
    - [Boto3 Documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)
    """)
    
    # Route to appropriate function
    if selected == "🏠 Home":
        st.header("Welcome to AWS Project Dashboard")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🎯 What You Can Do")
            features = [
                "Launch and manage EC2 instances",
                "Monitor CloudWatch logs and metrics",
                "Search for optimal AMIs",
                "Upload and manage S3 files",
                "Transcribe audio files automatically",
                "Connect to databases via Lambda",
                "Learn about AWS services and best practices"
            ]
            
            for feature in features:
                st.write(f"✅ {feature}")
        
        with col2:
            st.subheader("📊 Dashboard Status")
            
            if st.session_state.aws_configured:
                st.success("✅ AWS credentials are configured")
                st.info(f"**Region:** {st.session_state.aws_region}")
                
                # Show current session info
                try:
                    sts = get_aws_client('sts')
                    if sts:
                        identity = sts.get_caller_identity()
                        st.info(f"**Account:** {identity.get('Account', 'Unknown')}")
                except:
                    pass
            else:
                st.warning("⚠️ Please configure your AWS credentials in the sidebar")
                st.info("All AWS service features require valid credentials")
        
        # Quick stats
        if st.session_state.aws_configured:
            st.markdown("---")
            st.subheader("📈 Session Statistics")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("EC2 Instances", len(st.session_state.current_instances))
            with col2:
                st.metric("Transcription Jobs", len(st.session_state.transcription_jobs))
            with col3:
                st.metric("Region", st.session_state.aws_region)
            with col4:
                session_time = datetime.now() - datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
                st.metric("Session Time", f"{session_time.seconds // 3600}h {(session_time.seconds % 3600) // 60}m")
    
    elif menu_options[selected] == "case_studies":
        aws_case_studies()
    elif menu_options[selected] == "ec2":
        ec2_launch_terminate()
    elif menu_options[selected] == "cloudwatch":
        cloudwatch_logs()
    elif menu_options[selected] == "rhel":
        rhel_virtualbox()
    elif menu_options[selected] == "s3_classes":
        s3_storage_blog()
    elif menu_options[selected] == "aws_q":
        aws_q_blog()
    elif menu_options[selected] == "transcribe":
        transcribe_audio()
    elif menu_options[selected] == "mongodb":
        mongodb_lambda()
    elif menu_options[selected] == "s3_upload":
        s3_upload()
    elif menu_options[selected] == "hand_gesture":
        hand_gesture_ec2()

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 20px;">
        <p>🚀 AWS Project Management Dashboard | Built with Streamlit</p>
        <p>⚠️ Remember to terminate resources to avoid charges | 🔒 Keep your credentials secure</p>
    </div>
    """, unsafe_allow_html=True)

def aws_module():
    # Inject CSS and initialize session state now that Streamlit page is configured
    st.markdown(_AWS_CSS, unsafe_allow_html=True)
    initialize_session_state()
    
    main()

if __name__ == "__main__":
    aws_module()
