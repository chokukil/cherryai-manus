#!/usr/bin/env python3
"""
Universal System Validation Tests
범용 데이터 분석 시스템의 동작 검증 테스트
"""
import os
import sys
import pytest
import tempfile
import pandas as pd
import numpy as np
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.tools.universal_data_processor import UniversalDataProcessor
from src.tools.python_repl import UniversalPythonREPL
from src.utils.request_analyzer import UniversalRequestAnalyzer

class TestUniversalDataProcessor:
    """Universal Data Processor 검증"""
    
    def setup_method(self):
        """테스트 환경 설정"""
        self.temp_dir = tempfile.mkdtemp()
        self.processor = UniversalDataProcessor(working_directory=self.temp_dir)
    
    def test_csv_loading(self):
        """CSV 파일 로딩 테스트"""
        # Create sample CSV
        df = pd.DataFrame({
            'date': pd.date_range('2024-01-01', periods=100),
            'value': np.random.randn(100),
            'category': np.random.choice(['A', 'B', 'C'], 100)
        })
        csv_path = os.path.join(self.temp_dir, 'test.csv')
        df.to_csv(csv_path, index=False)
        
        # Test loading code generation
        code = self.processor.generate_data_reading_code('test.csv')
        assert 'pd.read_csv' in code
        assert 'test.csv' in code
        
    def test_excel_loading(self):
        """Excel 파일 로딩 테스트"""
        # Create sample Excel
        df = pd.DataFrame({'col1': [1, 2, 3], 'col2': [4, 5, 6]})
        excel_path = os.path.join(self.temp_dir, 'test.xlsx')
        df.to_excel(excel_path, index=False)
        
        # Test loading code generation
        code = self.processor.generate_data_reading_code('test.xlsx')
        assert 'pd.read_excel' in code
        assert 'test.xlsx' in code
        
    def test_sample_data_generation(self):
        """샘플 데이터 생성 테스트"""
        domains = ['financial', 'sensor_iot', 'business', 'manufacturing']
        
        for domain in domains:
            code = self.processor.generate_sample_data(domain, 'test_data.csv', 100)
            assert f'# {domain.upper()}' in code
            assert 'pd.DataFrame' in code
            assert 'test_data.csv' in code
            
    def test_result_accumulation(self):
        """결과 누적 코드 생성 테스트"""
        code = self.processor.generate_result_accumulation_code(
            stage='test_stage',
            description='Test description',
            results='Test results',
            tool_input='Test input',
            tool_output='Test output'
        )
        
        assert 'test_stage' in code
        assert 'Test description' in code
        assert './artifacts/all_results.txt' in code

class TestUniversalPythonREPL:
    """Universal Python REPL 검증"""
    
    def setup_method(self):
        """테스트 환경 설정"""
        self.temp_dir = tempfile.mkdtemp()
        self.repl = UniversalPythonREPL(working_directory=self.temp_dir)
    
    def test_basic_execution(self):
        """기본 실행 테스트"""
        code = "print('Hello World')"
        result = self.repl.run(code)
        assert result['success'] is True
        assert 'Hello World' in result['stdout']
        
    def test_session_independence(self):
        """세션 독립성 테스트"""
        # First execution
        code1 = "x = 42"
        result1 = self.repl.run(code1)
        assert result1['success'] is True
        
        # Second execution should not have access to x
        code2 = "print(x)"
        result2 = self.repl.run(code2)
        # Should fail because x is not defined in this session
        assert result2['success'] is False
        assert "NameError" in result2['stderr']
        
    def test_pandas_operations(self):
        """Pandas 작업 테스트"""
        code = """
import pandas as pd
import numpy as np

df = pd.DataFrame({
    'A': [1, 2, 3],
    'B': [4, 5, 6]
})
print(f"Shape: {df.shape}")
print(f"Mean of A: {df['A'].mean()}")
"""
        result = self.repl.run(code)
        assert result['success'] is True
        assert 'Shape: (3, 2)' in result['stdout']
        assert 'Mean of A: 2.0' in result['stdout']
        
    def test_directory_setup(self):
        """작업 디렉토리 설정 테스트"""
        code = """
import os
print(f"Current dir: {os.getcwd()}")
print(f"Artifacts exists: {os.path.exists('./artifacts')}")
"""
        result = self.repl.run(code)
        assert result['success'] is True
        assert self.temp_dir in result['stdout']
        assert 'Artifacts exists: True' in result['stdout']

class TestRequestAnalyzer:
    """Request Analyzer 검증"""
    
    def test_financial_domain_detection(self):
        """금융 도메인 감지 테스트"""
        request = "Analyze quarterly revenue and profit margins"
        analyzer = UniversalRequestAnalyzer()
        analysis = analyzer.analyze_request(request)
        
        assert analysis['primary_domain'] == 'financial'
        assert analysis['domain_confidence'] > 0
        
    def test_sensor_domain_detection(self):
        """센서 도메인 감지 테스트"""  
        request = "Process temperature sensor data and identify anomalies"
        analyzer = UniversalRequestAnalyzer()
        analysis = analyzer.analyze_request(request)
        
        assert analysis['primary_domain'] == 'sensor_iot'
        assert analysis['domain_confidence'] > 0
        
    def test_manufacturing_domain_detection(self):
        """제조업 도메인 감지 테스트"""
        request = "Analyze production quality metrics and defect rates"
        analyzer = UniversalRequestAnalyzer()
        analysis = analyzer.analyze_request(request)
        
        assert analysis['primary_domain'] == 'manufacturing'
        assert analysis['domain_confidence'] > 0
        
    def test_plan_generation(self):
        """계획 생성 테스트"""
        request = "Analyze sales data trends over the past year"
        analyzer = UniversalRequestAnalyzer()
        analysis = analyzer.analyze_request(request)
        
        assert 'recommended_plan' in analysis
        assert analysis['recommended_plan'] is not None
        assert len(analysis['analysis_types']) > 0

class TestSystemIntegration:
    """시스템 통합 테스트"""
    
    def setup_method(self):
        """테스트 환경 설정"""
        self.temp_dir = tempfile.mkdtemp()
        
    def test_end_to_end_workflow(self):
        """End-to-End 워크플로우 테스트"""
        # 1. Request analysis
        request = "Analyze customer satisfaction survey data"
        analyzer = UniversalRequestAnalyzer()
        analysis = analyzer.analyze_request(request)
        assert analysis['primary_domain'] == 'business'
        
        # 2. Data processor setup
        processor = UniversalDataProcessor(working_directory=self.temp_dir)
        
        # 3. Generate sample data code
        data_code = processor.generate_sample_data('business', 'survey_data.csv', 1000)
        assert 'satisfaction' in data_code.lower()
        
        # 4. Execute with REPL
        repl = UniversalPythonREPL(working_directory=self.temp_dir)
        result = repl.run(data_code)
        assert result['success'] is True
        
        # 5. Verify file creation
        csv_file = os.path.join(self.temp_dir, 'survey_data.csv')
        assert os.path.exists(csv_file)
        
        # 6. Load and validate data
        df = pd.read_csv(csv_file)
        assert len(df) == 1000
        assert len(df.columns) >= 3  # Should have multiple columns
        
    def test_multiple_domain_support(self):
        """다중 도메인 지원 테스트"""
        domains = ['financial', 'sensor_iot', 'business', 'manufacturing', 'scientific']
        processor = UniversalDataProcessor(working_directory=self.temp_dir)
        repl = UniversalPythonREPL(working_directory=self.temp_dir)
        
        for domain in domains:
            # Generate domain-specific sample data
            filename = f'{domain}_data.csv'
            code = processor.generate_sample_data(domain, filename, 100)
            
            # Execute generation
            result = repl.run(code)
            assert result['success'] is True, f"Failed for domain: {domain}"
            
            # Verify file exists
            file_path = os.path.join(self.temp_dir, filename)
            assert os.path.exists(file_path), f"File not created for domain: {domain}"
            
            # Verify data quality
            df = pd.read_csv(file_path)
            assert len(df) == 100, f"Wrong data length for domain: {domain}"
            assert len(df.columns) >= 3, f"Insufficient columns for domain: {domain}"

if __name__ == '__main__':
    # Run tests
    pytest.main([__file__, '-v'])