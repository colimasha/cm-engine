import streamlit as st
import subprocess
import json
import os
from pathlib import Path
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="CM-Engine Dashboard",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #FF6B6B;
    }
    .stTabs [data-baseweb="tab-list"] button {
        font-size: 1.2rem;
    }
    .result-box {
        padding: 20px;
        border-radius: 8px;
        background-color: #f0f2f6;
        border-left: 4px solid #FF6B6B;
    }
    .success {
        color: #27ae60;
        font-weight: bold;
    }
    .error {
        color: #e74c3c;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Get the venv path
VENV_PATH = Path(__file__).parent.parent / ".venv" / "Scripts" / "cm-engine.exe"

def run_command(cmd_args):
    """Run CM-Engine command and return parsed output"""
    try:
        result = subprocess.run(
            [str(VENV_PATH)] + cmd_args,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            try:
                return json.loads(result.stdout), None
            except json.JSONDecodeError:
                return None, result.stdout
        else:
            return None, result.stderr or "Command failed"
    except subprocess.TimeoutExpired:
        return None, "Command timed out (30 seconds)"
    except Exception as e:
        return None, str(e)

# Sidebar
with st.sidebar:
    st.markdown("# ⚙️ CM-Engine Settings")
    st.markdown("---")
    
    # Check if CLI is available
    if VENV_PATH.exists():
        st.success("✅ CLI Environment Ready")
    else:
        st.error("❌ CLI Environment Not Found")
        st.info("Please ensure .venv is properly configured")
    
    st.markdown("---")
    st.markdown("### 📚 Documentation")
    st.markdown("""
    - [Quick Reference](../QUICK_REFERENCE.md)
    - [Architecture](../ARCHITECTURE.md)
    - [API Reference](../API_REFERENCE.md)
    - [Development](../DEVELOPMENT.md)
    """)
    
    st.markdown("---")
    st.markdown("### 🔧 Advanced Options")
    
    verbose = st.checkbox("Verbose Output", value=False)
    export_results = st.checkbox("Export Results", value=False)

# Main header
st.markdown('<div class="main-header">🔐 CM-Engine Dashboard</div>', unsafe_allow_html=True)
st.markdown("**Intelligence-driven security reconnaissance and vulnerability assessment**")
st.markdown("---")

# Create tabs
tab1, tab2, tab3, tab4 = st.tabs(["🔍 OSINT Recon", "🔐 Vulnerability Scan", "🔗 Intelligence Correlation", "📊 Reports"])

# ========================
# TAB 1: OSINT RECONNAISSANCE
# ========================
with tab1:
    st.subheader("🔍 Open Source Intelligence Reconnaissance")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        recon_type = st.radio(
            "Select Reconnaissance Type:",
            ["User Search", "Domain Recon", "Email Intelligence", "Email to Domain"],
            key="recon_type"
        )
    
    with col2:
        if recon_type == "User Search":
            st.info("🔎 Search for a username across 300+ platforms (Sherlock/Maigret)")
            target = st.text_input("Enter username:", key="user_input")
            cmd_type = "user"
            
        elif recon_type == "Domain Recon":
            st.info("🌐 Discover subdomains and live hosts (Subfinder, Amass, httpx)")
            target = st.text_input("Enter domain:", placeholder="example.com", key="domain_input")
            full_recon = st.checkbox("Full reconnaissance (slower, more comprehensive)", value=False)
            cmd_type = "domain"
            
        elif recon_type == "Email Intelligence":
            st.info("📧 Check email presence on 120+ platforms (holehe, h8mail)")
            target = st.text_input("Enter email:", placeholder="user@example.com", key="email_input")
            cmd_type = "email"
            
        elif recon_type == "Email to Domain":
            st.info("🔗 Find domain registrations from email addresses (theHarvester)")
            target = st.text_input("Enter email:", placeholder="user@example.com", key="email_domain_input")
            cmd_type = "emails-domain"
    
    # Execute button
    if st.button("▶️ Start Reconnaissance", key="recon_btn"):
        if not target:
            st.error("Please enter a target value")
        else:
            with st.spinner(f"Searching {recon_type.lower()}..."):
                args = ["recon", cmd_type, target]
                if recon_type == "Domain Recon" and full_recon:
                    args.append("--full")
                
                result_data, error = run_command(args)
                
                if error:
                    st.error(f"❌ Error: {error}")
                else:
                    st.success("✅ Reconnaissance completed!")
                    
                    # Display results
                    st.json(result_data)
                    
                    # Export option
                    if export_results:
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        filename = f"recon_{cmd_type}_{timestamp}.json"
                        with open(f"results/{filename}", "w") as f:
                            json.dump(result_data, f, indent=2)
                        st.success(f"✅ Results exported to: {filename}")

# ========================
# TAB 2: VULNERABILITY SCANNING
# ========================
with tab2:
    st.subheader("🔐 Vulnerability Scanning & Analysis")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        scan_type = st.radio(
            "Select Scan Type:",
            ["JWT Analysis", "API Scanning", "API Endpoints", "Business Logic"],
            key="scan_type"
        )
    
    with col2:
        if scan_type == "JWT Analysis":
            st.info("🔑 Analyze JWT tokens for vulnerabilities (jwt_tool integration)")
            target = st.text_area(
                "Paste JWT Token:",
                placeholder="eyJhbGc...",
                height=100,
                key="jwt_input"
            )
            cmd_type = "jwt"
            
        elif scan_type == "API Scanning":
            st.info("🔌 Scan API endpoints for common vulnerabilities (FFuf, Kiterunner)")
            target = st.text_input("Enter API URL:", placeholder="https://api.example.com", key="api_url")
            cmd_type = "api"
            
        elif scan_type == "API Endpoints":
            st.info("📍 Discover API endpoints via fuzzing (FFuf)")
            target = st.text_input("Enter target domain:", placeholder="example.com", key="api_target")
            wordlist = st.selectbox(
                "Wordlist:",
                ["common", "extended", "aggressive"],
                key="wordlist"
            )
            cmd_type = "endpoints"
            
        elif scan_type == "Business Logic":
            st.info("🎯 Test custom business logic vulnerabilities (IDOR, price manipulation)")
            target = st.text_input("Enter test target:", placeholder="https://example.com", key="logic_target")
            test_type = st.multiselect(
                "Test Types:",
                ["idor", "price_manipulation", "workflow_bypass"],
                key="logic_tests"
            )
            cmd_type = "business-logic"
    
    # Execute button
    if st.button("▶️ Start Scanning", key="scan_btn"):
        if not target:
            st.error("Please enter a target value")
        else:
            with st.spinner(f"Running {scan_type.lower()}..."):
                args = ["scan", cmd_type, target]
                
                if scan_type == "API Endpoints" and wordlist:
                    args.extend(["--wordlist", wordlist])
                
                if scan_type == "Business Logic" and test_type:
                    args.extend(["--tests"] + test_type)
                
                result_data, error = run_command(args)
                
                if error:
                    st.error(f"❌ Error: {error}")
                else:
                    st.success("✅ Scanning completed!")
                    st.json(result_data)
                    
                    if export_results:
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        filename = f"scan_{cmd_type}_{timestamp}.json"
                        os.makedirs("results", exist_ok=True)
                        with open(f"results/{filename}", "w") as f:
                            json.dump(result_data, f, indent=2)
                        st.success(f"✅ Results exported to: {filename}")

# ========================
# TAB 3: INTELLIGENCE CORRELATION
# ========================
with tab3:
    st.subheader("🔗 Intelligence Correlation & Attack Chain Analysis")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        correlation_type = st.radio(
            "Select Correlation Workflow:",
            ["Employee Profile", "Email Analysis", "JWT Analysis", "Full Correlation", "Attack Chains"],
            key="correlation_type"
        )
    
    with col2:
        if correlation_type == "Employee Profile":
            st.info("👤 Map employee info to company infrastructure")
            target = st.text_input("Enter employee name:", placeholder="John Doe", key="emp_name")
            company = st.text_input("Enter company name:", placeholder="Acme Corp", key="company")
            cmd_type = "employee"
            
        elif correlation_type == "Email Analysis":
            st.info("📧 Correlate email registrations to infrastructure")
            target = st.text_input("Enter email:", placeholder="john@acme.com", key="corr_email")
            cmd_type = "email"
            
        elif correlation_type == "JWT Analysis":
            st.info("🔑 Extract and correlate JWT token data")
            target = st.text_area("Paste JWT Token:", placeholder="eyJhbGc...", height=100, key="corr_jwt")
            cmd_type = "jwt"
            
        elif correlation_type == "Full Correlation":
            st.info("🌐 Full multi-source intelligence correlation")
            target = st.text_input("Enter primary target:", placeholder="example.com", key="full_target")
            cmd_type = "full"
            
        elif correlation_type == "Attack Chains":
            st.info("⚔️ Generate attack chains from discovered vulnerabilities")
            target = st.text_input("Enter domain:", placeholder="example.com", key="chain_domain")
            cmd_type = "chains"
    
    if st.button("▶️ Correlate Intelligence", key="correlation_btn"):
        if not target:
            st.error("Please enter a target value")
        else:
            with st.spinner("Correlating intelligence..."):
                args = ["correlate", cmd_type, target]
                
                if correlation_type == "Employee Profile" and 'company' in locals():
                    args.extend(["--company", company])
                
                result_data, error = run_command(args)
                
                if error:
                    st.error(f"❌ Error: {error}")
                else:
                    st.success("✅ Correlation completed!")
                    
                    # Display in a formatted way
                    st.json(result_data)
                    
                    if export_results:
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        filename = f"correlation_{cmd_type}_{timestamp}.json"
                        os.makedirs("results", exist_ok=True)
                        with open(f"results/{filename}", "w") as f:
                            json.dump(result_data, f, indent=2)
                        st.success(f"✅ Results exported to: {filename}")

# ========================
# TAB 4: REPORTS
# ========================
with tab4:
    st.subheader("📊 Assessment Reports & Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📈 Quick Stats")
        
        # Try to get recent results
        results_dir = Path("results")
        if results_dir.exists():
            result_files = list(results_dir.glob("*.json"))
            st.metric("Total Reports", len(result_files))
            
            if result_files:
                latest = max(result_files, key=lambda p: p.stat().st_mtime)
                st.metric("Latest Report", latest.name)
                st.caption(f"Generated: {datetime.fromtimestamp(latest.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S')}")
        else:
            st.info("No reports generated yet. Run some scans to generate reports!")
    
    with col2:
        st.markdown("### 🎯 Quick Actions")
        
        if st.button("📂 View All Results", key="view_results"):
            results_dir = Path("results")
            if results_dir.exists():
                result_files = sorted(results_dir.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
                
                if result_files:
                    st.success(f"Found {len(result_files)} result files")
                    for file in result_files[:10]:  # Show last 10
                        if st.button(f"📄 {file.name}", key=f"file_{file.name}"):
                            with open(file) as f:
                                data = json.load(f)
                                st.json(data)
                else:
                    st.warning("No result files found")
            else:
                st.warning("Results directory not found")
        
        if st.button("🗑️ Clear Results", key="clear_results"):
            results_dir = Path("results")
            if results_dir.exists():
                for file in results_dir.glob("*.json"):
                    file.unlink()
                st.success("✅ All results cleared!")
            else:
                st.info("No results to clear")
    
    st.markdown("---")
    
    st.markdown("### 📋 Report Types")
    st.markdown("""
    **Reconnaissance Reports**
    - Username enumeration results
    - Domain mapping with live hosts
    - Email intelligence findings
    
    **Vulnerability Reports**
    - JWT vulnerability analysis
    - API endpoint discovery & testing
    - Business logic vulnerabilities
    
    **Intelligence Reports**
    - Employee-to-infrastructure mapping
    - Attack chains and vectors
    - Risk assessment summaries
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #7f8c8d; font-size: 0.9rem;">
    <p>CM-Engine Dashboard v1.0.0 | 🚀 Built with Streamlit</p>
    <p>📚 Documentation: <a href="../QUICK_REFERENCE.md">Quick Ref</a> | <a href="../ARCHITECTURE.md">Architecture</a> | <a href="../API_REFERENCE.md">API Docs</a></p>
</div>
""", unsafe_allow_html=True)
