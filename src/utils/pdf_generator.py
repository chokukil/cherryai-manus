"""
Enhanced PDF Report Generator for CherryAI
Integrates all_results.txt content into comprehensive PDF reports
"""
import os
import re
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path

try:
    import weasyprint
    from weasyprint import HTML, CSS
    WEASYPRINT_AVAILABLE = True
except ImportError:
    WEASYPRINT_AVAILABLE = False
    print("⚠️  WeasyPrint not available. PDF generation will be limited.")

class PDFReportGenerator:
    """
    Generates comprehensive PDF reports from accumulated analysis results
    Based on AWS manus patterns for enterprise reporting
    """
    
    def __init__(self):
        """Initialize PDF report generator"""
        self.template_css = self._get_default_css()
        
    def _get_default_css(self) -> str:
        """Get default CSS styling for PDF reports"""
        return """
        @page {
            size: A4;
            margin: 2cm;
            @top-center {
                content: "CherryAI Analysis Report";
                font-size: 12px;
                color: #666;
            }
            @bottom-center {
                content: counter(page) " / " counter(pages);
                font-size: 10px;
                color: #666;
            }
        }
        
        body {
            font-family: 'Helvetica', 'Arial', sans-serif;
            line-height: 1.6;
            color: #333;
            font-size: 11px;
        }
        
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            margin-bottom: 20px;
            border-radius: 8px;
        }
        
        .header h1 {
            margin: 0;
            font-size: 24px;
            font-weight: bold;
        }
        
        .header .subtitle {
            margin: 5px 0 0 0;
            font-size: 14px;
            opacity: 0.9;
        }
        
        .section {
            margin-bottom: 25px;
            page-break-inside: avoid;
        }
        
        .section h2 {
            color: #2c3e50;
            border-bottom: 2px solid #3498db;
            padding-bottom: 5px;
            margin-bottom: 15px;
            font-size: 18px;
        }
        
        .section h3 {
            color: #34495e;
            margin-bottom: 10px;
            font-size: 14px;
            font-weight: bold;
        }
        
        .agent-result {
            background: #f8f9fa;
            border-left: 4px solid #3498db;
            margin-bottom: 20px;
            padding: 15px;
            border-radius: 4px;
        }
        
        .agent-result.coder {
            border-left-color: #e74c3c;
        }
        
        .agent-result.reporter {
            border-left-color: #27ae60;
        }
        
        .agent-result.researcher {
            border-left-color: #f39c12;
        }
        
        .agent-result.browser {
            border-left-color: #9b59b6;
        }
        
        .agent-header {
            font-weight: bold;
            color: #2c3e50;
            margin-bottom: 8px;
            display: flex;
            justify-content: space-between;
        }
        
        .timestamp {
            color: #7f8c8d;
            font-size: 10px;
            font-weight: normal;
        }
        
        .content {
            margin-bottom: 10px;
        }
        
        .tool-section {
            background: white;
            border: 1px solid #ddd;
            padding: 10px;
            margin-top: 10px;
            border-radius: 3px;
        }
        
        .tool-input {
            background: #2c3e50;
            color: #ecf0f1;
            padding: 8px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
            font-size: 9px;
            overflow-wrap: break-word;
            margin-bottom: 8px;
        }
        
        .tool-output {
            background: #ecf0f1;
            color: #2c3e50;
            padding: 8px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
            font-size: 9px;
            overflow-wrap: break-word;
            border: 1px solid #bdc3c7;
        }
        
        .file-list {
            background: #e8f5e8;
            border: 1px solid #27ae60;
            padding: 8px;
            margin-top: 8px;
            border-radius: 3px;
        }
        
        .file-list ul {
            margin: 5px 0;
            padding-left: 20px;
        }
        
        .summary-table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
        }
        
        .summary-table th,
        .summary-table td {
            border: 1px solid #ddd;
            padding: 8px;
            text-align: left;
        }
        
        .summary-table th {
            background: #34495e;
            color: white;
            font-weight: bold;
        }
        
        .summary-table tr:nth-child(even) {
            background: #f9f9f9;
        }
        
        .metadata {
            background: #f4f4f4;
            border: 1px solid #ddd;
            padding: 10px;
            font-size: 10px;
            color: #666;
            margin-top: 20px;
        }
        
        .page-break {
            page-break-before: always;
        }
        
        pre {
            white-space: pre-wrap;
            word-wrap: break-word;
            font-size: 9px;
        }
        """
    
    def parse_results_file(self, results_file_path: str) -> List[Dict[str, Any]]:
        """
        Parse all_results.txt file and extract structured data
        
        Args:
            results_file_path: Path to the all_results.txt file
            
        Returns:
            List of parsed result entries
        """
        results = []
        
        try:
            with open(results_file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Split by section separators
            sections = re.split(r'={80}', content)
            
            for section in sections:
                section = section.strip()
                if not section or section.startswith('CherryAI Analysis Results'):
                    continue
                
                # Parse each section
                result = self._parse_section(section)
                if result:
                    results.append(result)
                    
        except Exception as e:
            print(f"Error parsing results file: {e}")
            
        return results
    
    def _parse_section(self, section: str) -> Optional[Dict[str, Any]]:
        """Parse individual section from results file"""
        try:
            lines = section.split('\n')
            result = {}
            current_key = None
            current_content = []
            
            for line in lines:
                if line.startswith('## '):
                    # Save previous content
                    if current_key and current_content:
                        result[current_key] = '\n'.join(current_content).strip()
                        current_content = []
                    
                    # Parse header
                    if 'Analysis Stage:' in line:
                        result['stage'] = line.replace('## Analysis Stage:', '').strip()
                    elif 'Agent:' in line:
                        result['agent'] = line.replace('## Agent:', '').strip()
                    elif 'Execution Time:' in line:
                        result['timestamp'] = line.replace('## Execution Time:', '').strip()
                
                elif line.startswith('### '):
                    # Save previous content
                    if current_key and current_content:
                        result[current_key] = '\n'.join(current_content).strip()
                        current_content = []
                    
                    # Set new key
                    if 'Result Description:' in line:
                        current_key = 'content'
                    elif 'Tool Input Used:' in line:
                        current_key = 'tool_input'
                    elif 'Tool Output Generated:' in line:
                        current_key = 'tool_output'
                    elif 'Generated Files:' in line:
                        current_key = 'files_generated'
                
                else:
                    if current_key:
                        # Remove code block markers
                        clean_line = line
                        if clean_line.startswith('```'):
                            clean_line = ''
                        current_content.append(clean_line)
            
            # Save last content
            if current_key and current_content:
                result[current_key] = '\n'.join(current_content).strip()
            
            return result if result.get('agent') else None
            
        except Exception as e:
            print(f"Error parsing section: {e}")
            return None
    
    def generate_html_report(self, results: List[Dict[str, Any]], 
                           session_info: Optional[Dict[str, Any]] = None,
                           artifact_manager=None) -> str:
        """
        Generate HTML content for PDF report with auto-embedded images
        
        Args:
            results: List of parsed results
            session_info: Optional session information
            artifact_manager: Optional artifact manager for accessing session folder
            
        Returns:
            HTML content string
        """
        # Generate session summary
        agents = list(set(r.get('agent', 'unknown') for r in results))
        stages = list(set(r.get('stage', 'unknown') for r in results))
        
        # Collect image files from session folder
        embedded_images = []
        if artifact_manager and hasattr(artifact_manager, 'session_folder'):
            session_folder = Path(artifact_manager.session_folder)
            if session_folder.exists():
                # Find all image files in session folder
                image_extensions = ['.png', '.jpg', '.jpeg', '.gif', '.svg']
                for ext in image_extensions:
                    for img_file in session_folder.glob(f'*{ext}'):
                        if img_file.is_file():
                            embedded_images.append(img_file)
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>CherryAI Analysis Report</title>
        </head>
        <body>
            <div class="header">
                <h1>🍒 CherryAI Analysis Report</h1>
                <div class="subtitle">Multi-Agent System Analysis Results</div>
                <div class="subtitle">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
            </div>
            
            <div class="section">
                <h2>📊 Executive Summary</h2>
                <table class="summary-table">
                    <tr><th>Metric</th><th>Value</th></tr>
                    <tr><td>Total Analysis Stages</td><td>{len(results)}</td></tr>
                    <tr><td>Agents Involved</td><td>{', '.join(agents)}</td></tr>
                    <tr><td>Analysis Stages</td><td>{', '.join(stages[:5])}{' ...' if len(stages) > 5 else ''}</td></tr>
                    <tr><td>Report Generated</td><td>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</td></tr>
                </table>
            </div>
        """
        
        if session_info:
            html_content += f"""
            <div class="section">
                <h2>🗂️ Session Information</h2>
                <div class="metadata">
                    <strong>Session ID:</strong> {session_info.get('session_id', 'N/A')}<br>
                    <strong>Artifacts Directory:</strong> {session_info.get('session_dir', 'N/A')}<br>
                    <strong>Total Artifacts:</strong> {session_info.get('artifacts_count', 0)}<br>
                    <strong>Status:</strong> {session_info.get('status', 'active')}
                </div>
            </div>
            """
        
        # Add visualizations section if images found
        if embedded_images:
            html_content += '''
            <div class="section">
                <h2>📈 Visualizations and Charts</h2>
            '''
            
            for img_file in embedded_images:
                # Convert image to base64 for embedding
                try:
                    import base64
                    with open(img_file, 'rb') as f:
                        img_data = base64.b64encode(f.read()).decode('utf-8')
                    
                    # Determine image type
                    img_ext = img_file.suffix.lower().replace('.', '')
                    if img_ext == 'svg':
                        mime_type = 'svg+xml'
                    else:
                        mime_type = img_ext if img_ext != 'jpg' else 'jpeg'
                    
                    html_content += f'''
                    <div style="margin: 15px 0; text-align: center;">
                        <h3>{img_file.name}</h3>
                        <img src="data:image/{mime_type};base64,{img_data}" 
                             style="max-width: 100%; height: auto; border: 1px solid #ddd; padding: 10px; background: white;">
                    </div>
                    '''
                except Exception as e:
                    print(f"Warning: Could not embed image {img_file.name}: {e}")
            
            html_content += '</div>'
        
        # Add detailed results
        html_content += '<div class="section"><h2>🔍 Detailed Analysis Results</h2>'
        
        for i, result in enumerate(results, 1):
            agent = result.get('agent', 'unknown')
            stage = result.get('stage', 'Unknown Stage')
            content = result.get('content', 'No content available')
            tool_input = result.get('tool_input', '')
            tool_output = result.get('tool_output', '')
            files = result.get('files_generated', '')
            timestamp = result.get('timestamp', '')
            
            html_content += f"""
            <div class="agent-result {agent}">
                <div class="agent-header">
                    <span>🤖 {agent.upper()}: {stage}</span>
                    <span class="timestamp">{timestamp}</span>
                </div>
                <div class="content">
                    {self._format_content_for_html(content)}
                </div>
            """
            
            if tool_input:
                html_content += f"""
                <div class="tool-section">
                    <h3>🔧 Tool Input</h3>
                    <div class="tool-input">{self._escape_html(tool_input[:1000])}</div>
                </div>
                """
            
            if tool_output:
                html_content += f"""
                <div class="tool-section">
                    <h3>📤 Tool Output</h3>
                    <div class="tool-output">{self._escape_html(tool_output[:2000])}</div>
                </div>
                """
            
            if files:
                html_content += f"""
                <div class="file-list">
                    <h3>📁 Generated Files</h3>
                    <pre>{self._escape_html(files)}</pre>
                </div>
                """
            
            html_content += "</div>"
            
            # Add page break every 3 results
            if i % 3 == 0 and i < len(results):
                html_content += '<div class="page-break"></div>'
        
        html_content += """
            </div>
            <div class="metadata">
                <strong>Generated by:</strong> CherryAI Multi-Agent System<br>
                <strong>Version:</strong> Enhanced with AWS manus patterns<br>
                <strong>Contact:</strong> CherryAI Development Team
            </div>
        </body>
        </html>
        """
        
        return html_content
    
    def _format_content_for_html(self, content: str) -> str:
        """Format content for HTML display"""
        content = self._escape_html(content)
        
        # Convert line breaks
        content = content.replace('\n', '<br>')
        
        # Add basic formatting for common patterns
        content = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', content)
        content = re.sub(r'\*(.*?)\*', r'<em>\1</em>', content)
        
        return content
    
    def _escape_html(self, text: str) -> str:
        """Escape HTML characters"""
        text = str(text)
        text = text.replace('&', '&amp;')
        text = text.replace('<', '&lt;')
        text = text.replace('>', '&gt;')
        text = text.replace('"', '&quot;')
        text = text.replace("'", '&#x27;')
        return text
    
    def generate_pdf_report(self, 
                           results_file_path: str,
                           output_filename: str = "analysis_report.pdf",
                           artifact_manager=None) -> Optional[Path]:
        """
        Generate PDF report from all_results.txt
        
        Args:
            results_file_path: Path to all_results.txt file
            output_filename: Output PDF filename
            artifact_manager: Artifact manager instance
            
        Returns:
            Path to generated PDF or None if failed
        """
        if not WEASYPRINT_AVAILABLE:
            print("❌ WeasyPrint not available. Cannot generate PDF.")
            return self._generate_fallback_report(results_file_path, output_filename, artifact_manager)
        
        try:
            # Parse results
            results = self.parse_results_file(results_file_path)
            if not results:
                print("⚠️  No results found to generate PDF")
                return None
            
            # Get session info if available
            session_info = None
            if artifact_manager:
                session_info = artifact_manager.get_session_info()
            
            # Generate HTML with embedded images
            html_content = self.generate_html_report(results, session_info, artifact_manager)
            
            # Get output path
            if artifact_manager:
                output_path = artifact_manager.get_artifact_path(output_filename)
            else:
                from src.config.paths import get_timestamped_artifact_path
                output_path = Path(get_timestamped_artifact_path(output_filename))
            
            # Generate PDF
            HTML(string=html_content).write_pdf(
                str(output_path),
                stylesheets=[CSS(string=self.template_css)]
            )
            
            print(f"✅ PDF report generated: {output_path.name}")
            return output_path
            
        except Exception as e:
            print(f"❌ Error generating PDF report: {e}")
            return self._generate_fallback_report(results_file_path, output_filename, artifact_manager)
    
    def _generate_fallback_report(self, 
                                 results_file_path: str, 
                                 output_filename: str,
                                 artifact_manager=None) -> Optional[Path]:
        """Generate fallback HTML report when PDF generation fails"""
        try:
            results = self.parse_results_file(results_file_path)
            if not results:
                return None
            
            session_info = None
            if artifact_manager:
                session_info = artifact_manager.get_session_info()
            
            html_content = self.generate_html_report(results, session_info, artifact_manager)
            
            # Save as HTML instead
            html_filename = output_filename.replace('.pdf', '.html')
            if artifact_manager:
                output_path = artifact_manager.get_artifact_path(html_filename)
            else:
                from src.config.paths import get_timestamped_artifact_path
                output_path = Path(get_timestamped_artifact_path(html_filename))
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            print(f"📄 Fallback HTML report generated: {output_path.name}")
            return output_path
            
        except Exception as e:
            print(f"❌ Error generating fallback report: {e}")
            return None

# Global PDF generator instance
_pdf_generator = None

def get_pdf_generator() -> PDFReportGenerator:
    """Get or create the global PDF generator"""
    global _pdf_generator
    if _pdf_generator is None:
        _pdf_generator = PDFReportGenerator()
    return _pdf_generator

def generate_final_report(results_file_path: str, **kwargs) -> Optional[Path]:
    """Convenience function to generate final PDF report"""
    generator = get_pdf_generator()
    return generator.generate_pdf_report(results_file_path, **kwargs)