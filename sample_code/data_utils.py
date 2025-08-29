"""
Data Processing Utilities

This module contains various data processing utilities and demonstrates
different levels of documentation coverage for analysis.
"""

import json
import csv
from typing import Dict, List, Any, Optional
from datetime import datetime
import re


class DataProcessor:
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.processed_items = 0
        self.errors = []
    
    def load_json_file(self, filepath: str) -> Dict[str, Any]:
        """
        Load and parse a JSON file.
        
        Args:
            filepath (str): Path to the JSON file
            
        Returns:
            Dict[str, Any]: Parsed JSON data
            
        Raises:
            FileNotFoundError: If file doesn't exist
            json.JSONDecodeError: If file contains invalid JSON
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.processed_items += 1
                return data
        except FileNotFoundError as e:
            self.errors.append(f"File not found: {filepath}")
            raise
        except json.JSONDecodeError as e:
            self.errors.append(f"Invalid JSON in file: {filepath}")
            raise
    
    def save_json_file(self, data: Dict[str, Any], filepath: str):
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def process_csv_data(self, filepath: str, delimiter: str = ','):
        rows = []
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f, delimiter=delimiter)
                for row in reader:
                    if self._validate_row(row):
                        processed_row = self._clean_row_data(row)
                        rows.append(processed_row)
                        self.processed_items += 1
                    else:
                        self.errors.append(f"Invalid row data: {row}")
        except Exception as e:
            self.errors.append(f"Error processing CSV: {str(e)}")
            
        return rows
    
    def _validate_row(self, row: Dict[str, str]) -> bool:
        """Private method to validate CSV row data."""
        if not row:
            return False
        
        required_fields = self.config.get('required_fields', [])
        for field in required_fields:
            if field not in row or not row[field].strip():
                return False
        
        return True


def calculate_statistics(numbers: List[float]) -> Dict[str, float]:
    if not numbers:
        return {}
    
    sorted_numbers = sorted(numbers)
    n = len(numbers)
    
    mean = sum(numbers) / n
    
    # Median
    if n % 2 == 0:
        median = (sorted_numbers[n//2 - 1] + sorted_numbers[n//2]) / 2
    else:
        median = sorted_numbers[n//2]
    
    return {
        'mean': round(mean, 2),
        'median': round(median, 2),
        'min': min(numbers),
        'max': max(numbers),
        'count': n
    }
