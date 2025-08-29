import ast
import os
import json
from typing import Dict, List, Any, Optional
from pathlib import Path


class CodeDocumentationParser:
    """
    A comprehensive parser for analyzing Python code documentation and structure.
    Extracts functions, classes, and their documentation to generate visualization data.
    """
    
    def __init__(self):
        self.file_data = {}
        self.total_elements = 0
        self.documented_elements = 0
    
    def get_class_methods(self, class_node: ast.ClassDef) -> List[Dict[str, Any]]:
        """Extract methods from a class node."""
        methods = []
        for node in class_node.body:
            if isinstance(node, ast.FunctionDef):
                doc = ast.get_docstring(node)
                methods.append({
                    'name': node.name,
                    'line': node.lineno,
                    'docstring': doc,
                    'args': [arg.arg for arg in node.args.args],
                    'documented': bool(doc),
                    'is_private': node.name.startswith('_'),
                    'complexity': self.calculate_complexity(node)
                })
        return methods
    
    def calculate_complexity(self, node: ast.FunctionDef) -> int:
        """Calculate cyclomatic complexity of a function."""
        complexity = 1  # Base complexity
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor,
                                ast.Try, ast.With, ast.AsyncWith)):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1
        return complexity
    
    def get_function_calls(self, node: ast.FunctionDef) -> List[str]:
        """Extract function calls from within a function."""
        calls = []
        for child in ast.walk(node):
            if isinstance(child, ast.Call):
                if isinstance(child.func, ast.Name):
                    calls.append(child.func.id)
                elif isinstance(child.func, ast.Attribute):
                    calls.append(child.func.attr)
        return calls
    
    def calculate_coverage(self, elements: List[Dict]) -> float:
        """Calculate documentation coverage percentage."""
        if not elements:
            return 0.0
        documented = sum(1 for elem in elements if elem.get('documented', False))
        return (documented / len(elements)) * 100
    
    def parse_python_file(self, file_path: str) -> Dict[str, Any]:
        """Parse a Python file and extract its structure and documentation."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
        except Exception as e:
            return {
                'file': file_path,
                'error': f"Failed to read file: {str(e)}",
                'functions': [],
                'classes': [],
                'coverage': 0
            }
        
        try:
            tree = ast.parse(content)
        except SyntaxError as e:
            return {
                'file': file_path,
                'error': f"Syntax error: {str(e)}",
                'functions': [],
                'classes': [],
                'coverage': 0
            }
        
        classes = []
        functions = []
        imports = []
        
        # Extract module-level docstring
        module_docstring = ast.get_docstring(tree)
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.col_offset == 0:  # Top-level functions
                doc = ast.get_docstring(node)
                function_calls = self.get_function_calls(node)
                
                functions.append({
                    'name': node.name,
                    'line': node.lineno,
                    'docstring': doc,
                    'args': [arg.arg for arg in node.args.args],
                    'documented': bool(doc),
                    'is_private': node.name.startswith('_'),
                    'complexity': self.calculate_complexity(node),
                    'calls': function_calls,
                    'type': 'function'
                })
                
            elif isinstance(node, ast.ClassDef):
                doc = ast.get_docstring(node)
                methods = self.get_class_methods(node)
                
                classes.append({
                    'name': node.name,
                    'line': node.lineno,
                    'docstring': doc,
                    'methods': methods,
                    'documented': bool(doc),
                    'is_private': node.name.startswith('_'),
                    'method_count': len(methods),
                    'type': 'class'
                })
                
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.append(alias.name)
                else:  # ImportFrom
                    module = node.module or ''
                    for alias in node.names:
                        imports.append(f"{module}.{alias.name}")
        
        # Calculate overall statistics
        all_elements = functions + classes
        for cls in classes:
            all_elements.extend(cls['methods'])
        
        coverage = self.calculate_coverage(all_elements)
        
        # Calculate file statistics
        lines_of_code = len([line for line in content.split('\n') if line.strip()])
        
        return {
            'file': file_path,
            'functions': functions,
            'classes': classes,
            'imports': imports,
            'coverage': coverage,
            'lines_of_code': lines_of_code,
            'module_docstring': module_docstring,
            'total_elements': len(all_elements),
            'documented_elements': len([e for e in all_elements if e.get('documented', False)]),
            'error': None
        }
    
    def analyze_project(self, project_path: str) -> Dict[str, Any]:
        """Analyze an entire project directory."""
        project_path = Path(project_path)
        
        if not project_path.exists():
            return {'error': f"Path {project_path} does not exist"}
        
        python_files = []
        
        # Find all Python files
        if project_path.is_file() and project_path.suffix == '.py':
            python_files = [project_path]
        else:
            for root, dirs, files in os.walk(project_path):
                # Skip common non-source directories
                dirs[:] = [d for d in dirs if d not in ['.git', '__pycache__', '.pytest_cache', 'venv', 'env']]
                
                for file in files:
                    if file.endswith('.py'):
                        python_files.append(Path(root) / file)
        
        if not python_files:
            return {'error': 'No Python files found'}
        
        # Parse all files
        parsed_files = []
        total_coverage = 0
        total_files = 0
        total_functions = 0
        total_classes = 0
        
        for file_path in python_files:
            result = self.parse_python_file(str(file_path))
            if not result.get('error'):
                parsed_files.append(result)
                total_coverage += result['coverage']
                total_files += 1
                total_functions += len(result['functions'])
                total_classes += len(result['classes'])
        
        # Generate visualization data
        visualization_data = self.generate_visualization_data(parsed_files)
        
        return {
            'files': parsed_files,
            'visualization_data': visualization_data,
            'statistics': {
                'total_files': total_files,
                'total_functions': total_functions,
                'total_classes': total_classes,
                'average_coverage': total_coverage / total_files if total_files > 0 else 0,
                'project_path': str(project_path)
            }
        }
    
    def generate_visualization_data(self, parsed_files: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate data structure suitable for D3.js visualization."""
        nodes = []
        links = []
        node_id = 0
        
        # Create nodes for each file, class, and function
        for file_data in parsed_files:
            file_name = os.path.basename(file_data['file'])
            
            # File node
            file_node = {
                'id': f"file_{node_id}",
                'name': file_name,
                'type': 'file',
                'coverage': file_data['coverage'],
                'lines_of_code': file_data['lines_of_code'],
                'documented': file_data['coverage'] > 50,
                'size': file_data['lines_of_code'] / 10,  # Size for visualization
                'group': 1
            }
            nodes.append(file_node)
            file_node_id = file_node['id']
            node_id += 1
            
            # Class nodes
            for cls in file_data['classes']:
                class_node = {
                    'id': f"class_{node_id}",
                    'name': cls['name'],
                    'type': 'class',
                    'documented': cls['documented'],
                    'method_count': cls['method_count'],
                    'size': cls['method_count'] * 2,
                    'group': 2,
                    'file': file_name
                }
                nodes.append(class_node)
                
                # Link class to file
                links.append({
                    'source': file_node_id,
                    'target': class_node['id'],
                    'type': 'contains'
                })
                
                class_node_id = class_node['id']
                node_id += 1
                
                # Method nodes
                for method in cls['methods']:
                    method_node = {
                        'id': f"method_{node_id}",
                        'name': method['name'],
                        'type': 'method',
                        'documented': method['documented'],
                        'complexity': method['complexity'],
                        'size': method['complexity'],
                        'group': 3,
                        'class': cls['name'],
                        'file': file_name
                    }
                    nodes.append(method_node)
                    
                    # Link method to class
                    links.append({
                        'source': class_node_id,
                        'target': method_node['id'],
                        'type': 'contains'
                    })
                    node_id += 1
            
            # Function nodes
            for func in file_data['functions']:
                func_node = {
                    'id': f"function_{node_id}",
                    'name': func['name'],
                    'type': 'function',
                    'documented': func['documented'],
                    'complexity': func['complexity'],
                    'size': func['complexity'],
                    'group': 4,
                    'file': file_name
                }
                nodes.append(func_node)
                
                # Link function to file
                links.append({
                    'source': file_node_id,
                    'target': func_node['id'],
                    'type': 'contains'
                })
                node_id += 1
        
        return {
            'nodes': nodes,
            'links': links,
            'statistics': {
                'total_nodes': len(nodes),
                'total_links': len(links),
                'node_types': {
                    'files': len([n for n in nodes if n['type'] == 'file']),
                    'classes': len([n for n in nodes if n['type'] == 'class']),
                    'methods': len([n for n in nodes if n['type'] == 'method']),
                    'functions': len([n for n in nodes if n['type'] == 'function'])
                }
            }
        }
