#!/usr/bin/env python3
"""
Environment verification script for CherryAI.
Checks all dependencies and configurations are properly set up.
"""

import sys
import os
import importlib
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

class SetupVerifier:
    def __init__(self):
        self.checks_passed = 0
        self.checks_failed = 0
        self.warnings = []
        
    def print_header(self, text):
        print("\n" + "=" * 60)
        print(f" {text}")
        print("=" * 60)
        
    def check_result(self, success, message):
        if success:
            print(f"✅ {message}")
            self.checks_passed += 1
        else:
            print(f"❌ {message}")
            self.checks_failed += 1
            
    def warn(self, message):
        print(f"⚠️  {message}")
        self.warnings.append(message)
    
    def check_python_version(self):
        """Check Python version is 3.12 or higher"""
        self.print_header("Python Version Check")
        version = sys.version_info
        success = version.major == 3 and version.minor >= 12
        self.check_result(
            success,
            f"Python {version.major}.{version.minor}.{version.micro} " +
            ("(meets requirement >= 3.12)" if success else "(requires >= 3.12)")
        )
        return success
    
    def check_core_packages(self):
        """Check core package imports"""
        self.print_header("Core Package Imports")
        
        packages = [
            ('langchain', 'LangChain'),
            ('langchain_core', 'LangChain Core'),
            ('langchain_openai', 'LangChain OpenAI'),
            ('langgraph', 'LangGraph'),
            ('duckduckgo_search', 'DuckDuckGo Search'),
            ('trafilatura', 'Trafilatura'),
            ('streamlit', 'Streamlit'),
            ('pandas', 'Pandas'),
            ('numpy', 'NumPy'),
            ('matplotlib', 'Matplotlib'),
        ]
        
        all_success = True
        for module_name, display_name in packages:
            try:
                importlib.import_module(module_name)
                self.check_result(True, f"{display_name} imported successfully")
            except ImportError as e:
                self.check_result(False, f"{display_name} import failed: {e}")
                all_success = False
                
        return all_success
    
    def check_project_structure(self):
        """Check project structure and files"""
        self.print_header("Project Structure")
        
        required_files = [
            'pyproject.toml',
            'main.py',
            'src/agents/llm.py',
            'src/agents/llm_st.py',
            'src/tools/search.py',
            'src/crawler/jina_client.py',
            'src/config/env.py',
            'app/app.py',
            'data/Amazon_Sale_Report.csv',
        ]
        
        all_exist = True
        for file_path in required_files:
            full_path = Path(file_path)
            exists = full_path.exists()
            self.check_result(exists, f"{file_path} exists")
            if not exists:
                all_exist = False
                
        return all_exist
    
    def check_env_variables(self):
        """Check environment variables"""
        self.print_header("Environment Variables")
        
        from dotenv import load_dotenv
        load_dotenv()
        
        # Check OpenAI-compatible settings
        openai_base = os.getenv("OPENAI_API_BASE")
        openai_key = os.getenv("OPENAI_API_KEY")
        openai_model = os.getenv("OPENAI_MODEL")
        
        self.check_result(
            bool(openai_base),
            f"OPENAI_API_BASE: {openai_base if openai_base else 'NOT SET'}"
        )
        self.check_result(
            bool(openai_key),
            f"OPENAI_API_KEY: {'***' if openai_key else 'NOT SET'}"
        )
        self.check_result(
            bool(openai_model),
            f"OPENAI_MODEL: {openai_model if openai_model else 'NOT SET'}"
        )
        
        return bool(openai_base and openai_key and openai_model)
    
    def check_llm_connection(self):
        """Test local LLM connection"""
        self.print_header("Local LLM Connection Test")
        
        try:
            from src.agents.llm import basic_llm
            
            print("Testing LLM connection...")
            response = basic_llm.invoke("Say 'Hello' in one word")
            
            if response and hasattr(response, 'content'):
                self.check_result(True, f"LLM responded: {response.content[:50]}...")
                return True
            else:
                self.check_result(False, "LLM returned empty response")
                return False
                
        except Exception as e:
            self.check_result(False, f"LLM connection failed: {str(e)}")
            self.warn("Make sure your local LLM server is running at http://127.0.0.1:1234/v1")
            return False
    
    def check_search_functionality(self):
        """Test DuckDuckGo search"""
        self.print_header("Search Functionality Test")
        
        try:
            from src.tools.search import handle_ddgs_search
            
            print("Testing DuckDuckGo search...")
            result = handle_ddgs_search("Python programming")
            
            if result and "Search Results" in result:
                self.check_result(True, "DuckDuckGo search is working")
                return True
            else:
                self.check_result(False, "Search returned no results")
                return False
                
        except Exception as e:
            self.check_result(False, f"Search test failed: {str(e)}")
            return False
    
    def check_web_scraping(self):
        """Test Trafilatura web scraping"""
        self.print_header("Web Scraping Test")
        
        try:
            from src.crawler.jina_client import JinaClient
            
            client = JinaClient()
            print("Testing web scraping with example.com...")
            
            content = client.crawl("https://example.com", return_format="markdown")
            
            if content:
                self.check_result(True, f"Web scraping working (fetched {len(content)} chars)")
                return True
            else:
                self.warn("Web scraping returned empty content (might be network issue)")
                return True  # Don't fail for network issues
                
        except Exception as e:
            self.check_result(False, f"Web scraping test failed: {str(e)}")
            return False
    
    def check_data_files(self):
        """Check test data files"""
        self.print_header("Test Data Files")
        
        data_files = [
            ('data/Amazon_Sale_Report.csv', 'Amazon Sales Data'),
            ('data/Stock_Market_Data.csv', 'Stock Market Data'),
        ]
        
        all_exist = True
        for file_path, description in data_files:
            path = Path(file_path)
            if path.exists():
                import pandas as pd
                df = pd.read_csv(path)
                self.check_result(True, f"{description}: {len(df)} records")
            else:
                self.check_result(False, f"{description}: File not found")
                all_exist = False
                
        return all_exist
    
    def run_all_checks(self):
        """Run all verification checks"""
        print("=" * 60)
        print(" CherryAI Environment Verification")
        print("=" * 60)
        
        # Run checks
        checks = [
            self.check_python_version(),
            self.check_core_packages(),
            self.check_project_structure(),
            self.check_env_variables(),
            self.check_llm_connection(),
            self.check_search_functionality(),
            self.check_web_scraping(),
            self.check_data_files(),
        ]
        
        # Summary
        self.print_header("Verification Summary")
        
        total_checks = self.checks_passed + self.checks_failed
        success_rate = (self.checks_passed / total_checks * 100) if total_checks > 0 else 0
        
        print(f"\n📊 Results:")
        print(f"  ✅ Passed: {self.checks_passed}/{total_checks}")
        print(f"  ❌ Failed: {self.checks_failed}/{total_checks}")
        print(f"  📈 Success Rate: {success_rate:.1f}%")
        
        if self.warnings:
            print(f"\n⚠️  Warnings ({len(self.warnings)}):")
            for warning in self.warnings:
                print(f"  - {warning}")
        
        if self.checks_failed == 0:
            print("\n🎉 All checks passed! Environment is ready.")
            print("\nNext steps:")
            print("1. Run basic test: python main.py 'Hello'")
            print("2. Run complex test: python test_complex_scenarios.py")
            print("3. Run Streamlit UI: cd app/ && streamlit run app.py")
        else:
            print("\n❌ Some checks failed. Please fix the issues above.")
            print("\nCommon fixes:")
            print("1. Install packages: uv pip install -e .")
            print("2. Start LLM server: Make sure local LLM is running")
            print("3. Set environment: Check .env file")
        
        return self.checks_failed == 0

def main():
    verifier = SetupVerifier()
    success = verifier.run_all_checks()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()