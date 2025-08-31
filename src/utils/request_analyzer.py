"""
Universal User Request Analysis Engine
Automatically detects analysis domain and generates appropriate plans
"""
import re
from typing import Dict, List, Tuple, Optional
from datetime import datetime

class UniversalRequestAnalyzer:
    """
    Analyzes user requests to determine:
    1. Analysis domain (financial, business, sensor, manufacturing, etc.)
    2. Required analysis types (statistical, predictive, diagnostic, etc.)  
    3. Expected data formats and sources
    4. Appropriate analysis techniques and tools
    """
    
    # Domain detection patterns
    DOMAIN_PATTERNS = {
        'financial': [
            'stock', 'price', 'market', 'trading', 'investment', 'portfolio', 
            'return', 'profit', 'loss', 'dividend', 'earnings', 'valuation',
            'financial', 'finance', 'money', 'capital', 'asset', 'equity',
            'bond', 'futures', 'options', 'risk', 'volatility', 'beta'
        ],
        'business': [
            'sales', 'revenue', 'customer', 'marketing', 'business', 'growth',
            'conversion', 'retention', 'churn', 'acquisition', 'segment',
            'campaign', 'roi', 'kpi', 'metric', 'performance', 'dashboard',
            'analytics', 'funnel', 'pipeline', 'lead', 'opportunity'
        ],
        'sensor_iot': [
            'sensor', 'iot', 'temperature', 'humidity', 'pressure', 'monitoring',
            'device', 'telemetry', 'measurement', 'threshold', 'alert',
            'environmental', 'ambient', 'reading', 'calibration', 'baseline',
            'anomaly', 'drift', 'maintenance', 'uptime', 'connectivity'
        ],
        'manufacturing': [
            'production', 'manufacturing', 'process', 'quality', 'defect',
            'batch', 'line', 'efficiency', 'throughput', 'yield', 'waste',
            'control', 'parameter', 'specification', 'tolerance', 'inspection',
            'assembly', 'component', 'material', 'supplier', 'spc', 'cpk'
        ],
        'healthcare': [
            'patient', 'medical', 'clinical', 'diagnosis', 'treatment', 'hospital',
            'health', 'disease', 'symptom', 'medication', 'therapy', 'outcome',
            'epidemiology', 'biomarker', 'trial', 'efficacy', 'safety', 'adverse'
        ],
        'scientific': [
            'research', 'experiment', 'hypothesis', 'variable', 'correlation',
            'regression', 'statistical', 'significance', 'sample', 'population',
            'distribution', 'analysis', 'study', 'observation', 'measurement'
        ]
    }
    
    # Analysis type detection patterns
    ANALYSIS_PATTERNS = {
        'descriptive': [
            'describe', 'summarize', 'overview', 'profile', 'characterize',
            'statistics', 'distribution', 'frequency', 'summary', 'basic'
        ],
        'diagnostic': [
            'why', 'cause', 'reason', 'root cause', 'investigate', 'analyze',
            'troubleshoot', 'diagnose', 'identify', 'determine', 'explain'
        ],
        'predictive': [
            'predict', 'forecast', 'future', 'trend', 'model', 'machine learning',
            'regression', 'classification', 'algorithm', 'projection', 'estimate'
        ],
        'prescriptive': [
            'recommend', 'optimize', 'improve', 'suggest', 'action', 'decision',
            'strategy', 'plan', 'solution', 'best', 'should', 'what if'
        ]
    }
    
    # Data format detection patterns  
    DATA_FORMAT_PATTERNS = {
        'csv': ['csv', 'comma separated', 'spreadsheet'],
        'json': ['json', 'api', 'rest', 'web service'],
        'database': ['database', 'sql', 'table', 'query'],
        'excel': ['excel', 'xlsx', 'xls', 'spreadsheet'],
        'log': ['log', 'logging', 'events', 'trace'],
        'time_series': ['time series', 'temporal', 'chronological', 'over time']
    }
    
    @classmethod
    def analyze_request(cls, user_request: str) -> Dict:
        """
        Comprehensive analysis of user request to determine:
        - Primary domain
        - Analysis types needed
        - Data format expectations
        - Complexity level
        - Recommended approach
        """
        request_lower = user_request.lower()
        
        # Detect domain
        domain_scores = {}
        for domain, keywords in cls.DOMAIN_PATTERNS.items():
            score = sum(1 for keyword in keywords if keyword in request_lower)
            if score > 0:
                domain_scores[domain] = score
        
        primary_domain = max(domain_scores, key=domain_scores.get) if domain_scores else 'general'
        
        # Detect analysis types
        analysis_types = []
        for analysis_type, keywords in cls.ANALYSIS_PATTERNS.items():
            if any(keyword in request_lower for keyword in keywords):
                analysis_types.append(analysis_type)
        
        if not analysis_types:
            analysis_types = ['descriptive']  # Default
        
        # Detect expected data formats
        data_formats = []
        for format_type, keywords in cls.DATA_FORMAT_PATTERNS.items():
            if any(keyword in request_lower for keyword in keywords):
                data_formats.append(format_type)
        
        # Assess complexity
        complexity_indicators = [
            'complex', 'comprehensive', 'detailed', 'advanced', 'deep',
            'multiple', 'various', 'different', 'compare', 'correlation',
            'regression', 'model', 'algorithm', 'machine learning', 'ai'
        ]
        
        complexity_score = sum(1 for indicator in complexity_indicators if indicator in request_lower)
        
        if complexity_score >= 3:
            complexity = 'high'
        elif complexity_score >= 1:
            complexity = 'medium'
        else:
            complexity = 'low'
            
        # Generate analysis plan
        plan = cls.generate_analysis_plan(primary_domain, analysis_types, complexity, user_request)
        
        return {
            'primary_domain': primary_domain,
            'domain_confidence': domain_scores.get(primary_domain, 0),
            'analysis_types': analysis_types,
            'expected_data_formats': data_formats if data_formats else ['csv'],
            'complexity': complexity,
            'complexity_score': complexity_score,
            'recommended_plan': plan,
            'timestamp': datetime.now().isoformat()
        }
    
    @classmethod
    def generate_analysis_plan(cls, domain: str, analysis_types: List[str], complexity: str, request: str) -> Dict:
        """
        Generate domain-specific analysis plan based on detected requirements
        """
        # Base plan structure
        plan = {
            'coordinator': {
                'description': 'Initial request processing and workflow coordination',
                'duration': '2-5 minutes',
                'deliverables': ['Request understanding', 'Domain identification', 'Resource planning']
            },
            'planner': {
                'description': 'Detailed analysis strategy development',
                'duration': '5-10 minutes', 
                'deliverables': ['Analysis roadmap', 'Method selection', 'Success criteria']
            },
            'coder': {
                'description': f'Universal data analysis for {domain} domain',
                'duration': '10-20 minutes',
                'deliverables': [],
                'analysis_steps': []
            },
            'reporter': {
                'description': f'Professional {domain} analysis report generation',
                'duration': '5-10 minutes',
                'deliverables': ['Comprehensive report', 'Executive summary', 'Action recommendations']
            }
        }
        
        # Customize coder section based on domain and analysis types
        if domain == 'financial':
            plan['coder']['analysis_steps'] = [
                'Load and validate financial data',
                'Calculate key financial metrics (returns, volatility, ratios)',
                'Perform risk analysis and correlation studies',
                'Generate financial visualizations (price charts, returns distribution)',
                'Identify market trends and patterns'
            ]
            plan['coder']['deliverables'] = [
                'Financial data analysis results',
                'Risk assessment metrics', 
                'Price/return visualizations',
                'Performance benchmarking'
            ]
            
        elif domain == 'business':
            plan['coder']['analysis_steps'] = [
                'Load and clean business performance data',
                'Calculate key business metrics (growth, conversion, retention)',
                'Perform customer segmentation and cohort analysis',
                'Generate business visualizations (trends, segments, funnels)',
                'Identify growth opportunities and bottlenecks'
            ]
            plan['coder']['deliverables'] = [
                'Business performance analysis',
                'Customer analytics insights',
                'Growth opportunity identification',
                'Performance trend visualizations'
            ]
            
        elif domain == 'sensor_iot':
            plan['coder']['analysis_steps'] = [
                'Load and validate sensor data streams',
                'Calculate sensor performance metrics (uptime, accuracy, drift)',
                'Perform anomaly detection and threshold analysis',
                'Generate monitoring visualizations (time series, alerts, patterns)',
                'Identify maintenance needs and optimization opportunities'
            ]
            plan['coder']['deliverables'] = [
                'Sensor performance analysis',
                'Anomaly detection results',
                'Monitoring visualizations',
                'Maintenance recommendations'
            ]
            
        elif domain == 'manufacturing':
            plan['coder']['analysis_steps'] = [
                'Load and validate production data',
                'Calculate quality metrics (yield, defect rates, process capability)',
                'Perform statistical process control analysis', 
                'Generate quality visualizations (control charts, pareto analysis)',
                'Identify process improvement opportunities'
            ]
            plan['coder']['deliverables'] = [
                'Quality performance analysis',
                'Process capability studies',
                'Control chart analysis',
                'Process improvement recommendations'
            ]
            
        else:  # general domain
            plan['coder']['analysis_steps'] = [
                'Load and explore dataset structure',
                'Perform descriptive statistical analysis',
                'Generate comprehensive data visualizations',
                'Identify patterns, trends, and outliers',
                'Provide data-driven insights and recommendations'
            ]
            plan['coder']['deliverables'] = [
                'Comprehensive data analysis',
                'Statistical summaries',
                'Data visualizations',
                'Key insights and patterns'
            ]
        
        # Adjust based on analysis types
        if 'predictive' in analysis_types:
            plan['coder']['analysis_steps'].append('Build predictive models and forecasts')
            plan['coder']['deliverables'].append('Predictive model results')
            
        if 'prescriptive' in analysis_types:
            plan['coder']['analysis_steps'].append('Generate optimization recommendations')
            plan['coder']['deliverables'].append('Optimization strategies')
        
        # Adjust duration based on complexity
        if complexity == 'high':
            plan['coder']['duration'] = '20-40 minutes'
            plan['reporter']['duration'] = '10-15 minutes'
        elif complexity == 'low':
            plan['coder']['duration'] = '5-15 minutes'
            plan['reporter']['duration'] = '3-8 minutes'
            
        return plan
    
    @classmethod
    def generate_dod_criteria(cls, domain: str, analysis_types: List[str]) -> List[str]:
        """
        Generate Definition of Done criteria specific to domain and analysis types
        """
        base_criteria = [
            "All analysis results successfully saved to ./artifacts/all_results.txt",
            "Data quality assessment completed and documented",
            "Key findings and insights clearly documented",
            "All generated visualizations properly saved and referenced"
        ]
        
        # Add domain-specific criteria
        domain_criteria = {
            'financial': [
                "Financial metrics calculated and validated",
                "Risk analysis completed with confidence intervals", 
                "Market performance benchmarking included"
            ],
            'business': [
                "Business KPIs calculated and trend analysis completed",
                "Customer segmentation analysis performed",
                "Growth opportunities identified and quantified"
            ],
            'sensor_iot': [
                "Sensor performance metrics calculated",
                "Anomaly detection analysis completed",
                "Threshold analysis and alerting recommendations provided"
            ],
            'manufacturing': [
                "Quality metrics and process capability calculated",
                "Statistical process control analysis completed",
                "Process improvement recommendations documented"
            ]
        }
        
        if domain in domain_criteria:
            base_criteria.extend(domain_criteria[domain])
            
        # Add analysis type specific criteria
        if 'predictive' in analysis_types:
            base_criteria.append("Predictive models trained and validated")
            base_criteria.append("Forecast accuracy metrics documented")
            
        if 'prescriptive' in analysis_types:
            base_criteria.append("Optimization recommendations provided")
            base_criteria.append("Expected impact of recommendations quantified")
            
        return base_criteria