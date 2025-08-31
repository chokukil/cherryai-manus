#!/usr/bin/env python3
"""
Complex scenario testing for CherryAI.
Reproduces the original Bedrock Manus demo scenarios.
"""

import sys
import os
import time
import json
from pathlib import Path
from typing import Dict, List, Any

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from main import execution

class ComplexScenarioTester:
    """Test complex, real-world scenarios"""
    
    def __init__(self):
        self.results = []
        self.start_time = None
        self.artifacts_dir = Path("artifacts")
        
    def print_header(self, text):
        print("\n" + "=" * 80)
        print(f" {text}")
        print("=" * 80)
        
    def print_subheader(self, text):
        print("\n" + "-" * 60)
        print(f" {text}")
        print("-" * 60)
    
    def test_scenario_1_data_analysis(self):
        """
        Scenario 1: Complete Amazon Sales Data Analysis
        This reproduces the original demo from the YouTube video
        """
        self.print_header("SCENARIO 1: Amazon Sales Data Analysis")
        
        prompt = """
        I would like to analyze Amazon product sales data. The target for analysis is the 
        './data/Amazon_Sale_Report.csv' file. Please conduct an analysis to extract marketing 
        insights based on this data. 
        
        Please perform various analytical techniques starting from:
        1. Basic data attribute exploration
        2. Product sales trends analysis
        3. Variable relationships analysis
        4. Variable combinations analysis
        5. Customer segmentation
        6. Regional performance analysis
        7. Time-series forecasting
        8. Anomaly detection
        
        If there are any additional analyses needed to extract insights after the data analysis, 
        please perform those as well. 
        
        Please include detailed analysis in the report along with supporting images and charts. 
        Please save the final report in PDF format with the name 'Amazon_Sales_Analysis_Report.pdf'.
        """
        
        print("\n📝 Input Prompt:")
        print(prompt[:200] + "...")
        
        print("\n🔄 Executing analysis workflow...")
        start_time = time.time()
        
        try:
            result = execution(prompt)
            elapsed_time = time.time() - start_time
            
            # Analyze results
            checks = self._analyze_data_analysis_results(result)
            
            # Print results
            self.print_subheader("Execution Results")
            print(f"⏱️  Execution Time: {elapsed_time:.2f} seconds")
            print(f"📊 Agents Involved: {self._get_agents_involved(result)}")
            
            print("\n✅ Verification Checklist:")
            for check_name, check_result in checks.items():
                status = "✅" if check_result else "❌"
                print(f"  {status} {check_name}")
            
            # Check for generated artifacts
            self._check_artifacts()
            
            success = all(checks.values())
            
            self.results.append({
                'scenario': 'Amazon Sales Data Analysis',
                'elapsed_time': elapsed_time,
                'checks': checks,
                'success': success
            })
            
            return success
            
        except Exception as e:
            print(f"\n❌ Error during execution: {str(e)}")
            self.results.append({
                'scenario': 'Amazon Sales Data Analysis',
                'elapsed_time': 0,
                'error': str(e),
                'success': False
            })
            return False
    
    def test_scenario_2_market_research(self):
        """
        Scenario 2: AI Market Research and Competitive Analysis
        """
        self.print_header("SCENARIO 2: AI Market Research")
        
        prompt = """
        Please conduct a comprehensive market research on the AI industry. 
        
        Research the following:
        1. Search for the latest news and developments about OpenAI, Anthropic, and Google DeepMind
        2. Analyze each company's strengths and weaknesses
        3. Identify current market trends in AI
        4. Evaluate market opportunities
        5. Suggest a market entry strategy for a new AI startup
        
        Create a detailed market research report with:
        - Executive summary
        - Market overview
        - Competitive analysis (SWOT for each company)
        - Market trends and opportunities
        - Strategic recommendations
        
        Save the report as 'AI_Market_Research_Report.pdf'.
        """
        
        print("\n📝 Input Prompt:")
        print(prompt[:200] + "...")
        
        print("\n🔄 Executing research workflow...")
        start_time = time.time()
        
        try:
            result = execution(prompt)
            elapsed_time = time.time() - start_time
            
            checks = self._analyze_research_results(result)
            
            self.print_subheader("Execution Results")
            print(f"⏱️  Execution Time: {elapsed_time:.2f} seconds")
            print(f"📊 Agents Involved: {self._get_agents_involved(result)}")
            
            print("\n✅ Verification Checklist:")
            for check_name, check_result in checks.items():
                status = "✅" if check_result else "❌"
                print(f"  {status} {check_name}")
            
            success = len([c for c in checks.values() if c]) >= len(checks) * 0.7
            
            self.results.append({
                'scenario': 'AI Market Research',
                'elapsed_time': elapsed_time,
                'checks': checks,
                'success': success
            })
            
            return success
            
        except Exception as e:
            print(f"\n❌ Error during execution: {str(e)}")
            self.results.append({
                'scenario': 'AI Market Research',
                'elapsed_time': 0,
                'error': str(e),
                'success': False
            })
            return False
    
    def test_scenario_3_code_generation(self):
        """
        Scenario 3: Complex Code Generation and Execution
        """
        self.print_header("SCENARIO 3: ML Model Development")
        
        prompt = """
        Please develop a machine learning model for customer churn prediction using the 
        Amazon sales data.
        
        Requirements:
        1. Load the data from './data/Amazon_Sale_Report.csv'
        2. Perform feature engineering (create relevant features for churn prediction)
        3. Split data into training and testing sets
        4. Try multiple algorithms: RandomForest, XGBoost, and LogisticRegression
        5. Perform hyperparameter tuning for the best model
        6. Evaluate models using appropriate metrics
        7. Create visualizations showing:
           - Feature importance
           - ROC curves
           - Confusion matrices
        8. Generate a model performance report
        
        Save all code, visualizations, and the final model.
        """
        
        print("\n📝 Input Prompt:")
        print(prompt[:200] + "...")
        
        print("\n🔄 Executing ML workflow...")
        start_time = time.time()
        
        try:
            result = execution(prompt)
            elapsed_time = time.time() - start_time
            
            checks = self._analyze_ml_results(result)
            
            self.print_subheader("Execution Results")
            print(f"⏱️  Execution Time: {elapsed_time:.2f} seconds")
            print(f"📊 Agents Involved: {self._get_agents_involved(result)}")
            
            print("\n✅ Verification Checklist:")
            for check_name, check_result in checks.items():
                status = "✅" if check_result else "❌"
                print(f"  {status} {check_name}")
            
            success = len([c for c in checks.values() if c]) >= len(checks) * 0.6
            
            self.results.append({
                'scenario': 'ML Model Development',
                'elapsed_time': elapsed_time,
                'checks': checks,
                'success': success
            })
            
            return success
            
        except Exception as e:
            print(f"\n❌ Error during execution: {str(e)}")
            self.results.append({
                'scenario': 'ML Model Development',
                'elapsed_time': 0,
                'error': str(e),
                'success': False
            })
            return False
    
    def _analyze_data_analysis_results(self, result: Dict) -> Dict[str, bool]:
        """Analyze results from data analysis scenario"""
        checks = {
            'Data Loaded': False,
            'Statistics Calculated': False,
            'Visualizations Created': False,
            'Trends Analyzed': False,
            'Insights Generated': False,
            'Report Generated': False,
            'Multi-Agent Coordination': False
        }
        
        if not result or 'history' not in result:
            return checks
        
        # Analyze conversation history
        for entry in result['history']:
            agent = entry.get('agent', '').lower()
            message = entry.get('message', '').lower()
            
            # Check for data loading
            if 'csv' in message and ('load' in message or 'read' in message):
                checks['Data Loaded'] = True
            
            # Check for statistics
            if any(term in message for term in ['mean', 'median', 'std', 'correlation']):
                checks['Statistics Calculated'] = True
            
            # Check for visualizations
            if any(term in message for term in ['plot', 'chart', 'graph', 'visualization']):
                checks['Visualizations Created'] = True
            
            # Check for trend analysis
            if any(term in message for term in ['trend', 'pattern', 'seasonal', 'growth']):
                checks['Trends Analyzed'] = True
            
            # Check for insights
            if any(term in message for term in ['insight', 'finding', 'recommendation', 'suggest']):
                checks['Insights Generated'] = True
            
            # Check for report
            if 'pdf' in message or 'report' in message:
                checks['Report Generated'] = True
        
        # Check multi-agent coordination
        agents_involved = set(entry.get('agent', '') for entry in result['history'])
        if len(agents_involved) >= 3:
            checks['Multi-Agent Coordination'] = True
        
        return checks
    
    def _analyze_research_results(self, result: Dict) -> Dict[str, bool]:
        """Analyze results from market research scenario"""
        checks = {
            'Web Search Performed': False,
            'Information Gathered': False,
            'Analysis Conducted': False,
            'Report Created': False
        }
        
        if not result or 'history' not in result:
            return checks
        
        for entry in result['history']:
            message = entry.get('message', '').lower()
            
            if any(term in message for term in ['search', 'ddgs', 'duckduckgo']):
                checks['Web Search Performed'] = True
            
            if any(term in message for term in ['openai', 'anthropic', 'google', 'deepmind']):
                checks['Information Gathered'] = True
            
            if any(term in message for term in ['swot', 'strength', 'weakness', 'analysis']):
                checks['Analysis Conducted'] = True
            
            if 'report' in message or 'pdf' in message:
                checks['Report Created'] = True
        
        return checks
    
    def _analyze_ml_results(self, result: Dict) -> Dict[str, bool]:
        """Analyze results from ML scenario"""
        checks = {
            'Data Loaded': False,
            'Feature Engineering': False,
            'Models Trained': False,
            'Evaluation Performed': False,
            'Visualizations Created': False
        }
        
        if not result or 'history' not in result:
            return checks
        
        for entry in result['history']:
            message = entry.get('message', '').lower()
            
            if 'csv' in message and 'load' in message:
                checks['Data Loaded'] = True
            
            if 'feature' in message:
                checks['Feature Engineering'] = True
            
            if any(term in message for term in ['randomforest', 'xgboost', 'logistic']):
                checks['Models Trained'] = True
            
            if any(term in message for term in ['accuracy', 'precision', 'recall', 'roc']):
                checks['Evaluation Performed'] = True
            
            if any(term in message for term in ['plot', 'chart', 'visualiz']):
                checks['Visualizations Created'] = True
        
        return checks
    
    def _get_agents_involved(self, result: Dict) -> str:
        """Get list of agents involved in the workflow"""
        if not result or 'history' not in result:
            return "None"
        
        agents = list(set(entry.get('agent', 'unknown') for entry in result['history']))
        return ", ".join(agents)
    
    def _check_artifacts(self):
        """Check for generated artifacts"""
        print("\n📁 Checking for generated artifacts:")
        
        artifacts_to_check = [
            'artifacts/*.pdf',
            'artifacts/*.png',
            'artifacts/*.csv',
            'artifacts/*.py'
        ]
        
        found_artifacts = []
        for pattern in artifacts_to_check:
            files = list(Path('.').glob(pattern))
            if files:
                for file in files:
                    found_artifacts.append(file)
                    print(f"  ✅ Found: {file}")
        
        if not found_artifacts:
            print("  ⚠️  No artifacts found in artifacts/ directory")
    
    def run_all_scenarios(self):
        """Run all test scenarios"""
        self.print_header("CHERRYAI COMPLEX SCENARIO TESTING")
        print("\nThis test suite reproduces the original Bedrock Manus demo scenarios")
        print("to verify the free/local implementation works correctly.\n")
        
        scenarios = [
            self.test_scenario_1_data_analysis,
            self.test_scenario_2_market_research,
            self.test_scenario_3_code_generation,
        ]
        
        for i, scenario in enumerate(scenarios, 1):
            print(f"\n{'='*80}")
            print(f" Running Scenario {i} of {len(scenarios)}")
            print(f"{'='*80}")
            
            try:
                scenario()
            except Exception as e:
                print(f"\n❌ Scenario failed with error: {str(e)}")
        
        # Print final summary
        self.print_summary()
    
    def print_summary(self):
        """Print test summary"""
        self.print_header("TEST SUMMARY")
        
        total_scenarios = len(self.results)
        successful_scenarios = sum(1 for r in self.results if r.get('success', False))
        
        print(f"\n📊 Overall Results:")
        print(f"  Total Scenarios: {total_scenarios}")
        print(f"  Successful: {successful_scenarios}")
        print(f"  Failed: {total_scenarios - successful_scenarios}")
        print(f"  Success Rate: {(successful_scenarios/total_scenarios*100):.1f}%")
        
        print(f"\n⏱️  Execution Times:")
        for result in self.results:
            scenario = result.get('scenario', 'Unknown')
            elapsed = result.get('elapsed_time', 0)
            success = "✅" if result.get('success', False) else "❌"
            print(f"  {success} {scenario}: {elapsed:.2f}s")
        
        total_time = sum(r.get('elapsed_time', 0) for r in self.results)
        print(f"\n  Total Execution Time: {total_time:.2f}s")
        
        if successful_scenarios == total_scenarios:
            print("\n🎉 All scenarios passed successfully!")
            print("The CherryAI system is working correctly with free/local alternatives.")
        else:
            print("\n⚠️  Some scenarios failed. Please check the detailed output above.")
            print("\nCommon issues to check:")
            print("1. Is the local LLM server running?")
            print("2. Are all dependencies installed? (run: uv pip install -e .)")
            print("3. Is the test data available? (run: python scripts/generate_test_data.py)")

def main():
    """Main entry point"""
    print("Starting CherryAI Complex Scenario Testing...")
    print("Make sure your local LLM server is running at http://127.0.0.1:1234/v1")
    print("")
    
    tester = ComplexScenarioTester()
    tester.run_all_scenarios()

if __name__ == "__main__":
    main()