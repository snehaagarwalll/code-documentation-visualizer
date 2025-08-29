#!/usr/bin/env python3
"""
Sample Calculator Module

This module provides basic arithmetic operations and demonstrates
various Python programming concepts for documentation analysis.
"""

import math
from typing import Union, Optional


class Calculator:
    """
    A comprehensive calculator class that performs basic arithmetic operations.
    
    This class demonstrates proper documentation practices and includes
    various types of methods for testing the documentation visualizer.
    """
    
    def __init__(self, precision: int = 2):
        """
        Initialize the calculator with specified precision.
        
        Args:
            precision (int): Number of decimal places for results
        """
        self.precision = precision
        self.history = []
    
    def add(self, a: float, b: float) -> float:
        """
        Add two numbers together.
        
        Args:
            a (float): First number
            b (float): Second number
            
        Returns:
            float: Sum of a and b
            
        Example:
            >>> calc = Calculator()
            >>> calc.add(5, 3)
            8.0
        """
        result = round(a + b, self.precision)
        self.history.append(f"{a} + {b} = {result}")
        return result
    
    def subtract(self, a: float, b: float) -> float:
        """
        Subtract second number from first number.
        
        Args:
            a (float): Number to subtract from
            b (float): Number to subtract
            
        Returns:
            float: Difference of a and b
        """
        result = round(a - b, self.precision)
        self.history.append(f"{a} - {b} = {result}")
        return result
    
    def multiply(self, a: float, b: float) -> float:
        """Multiply two numbers together."""
        result = round(a * b, self.precision)
        self.history.append(f"{a} * {b} = {result}")
        return result
    
    def divide(self, a: float, b: float) -> float:
        """
        Divide first number by second number.
        
        Args:
            a (float): Dividend
            b (float): Divisor
            
        Returns:
            float: Quotient of a and b
            
        Raises:
            ZeroDivisionError: If b is zero
        """
        if b == 0:
            raise ZeroDivisionError("Cannot divide by zero")
        
        result = round(a / b, self.precision)
        self.history.append(f"{a} / {b} = {result}")
        return result
    
    def get_history(self) -> list:
        """
        Get calculation history.
        
        Returns:
            list: List of previous calculations
        """
        return self.history.copy()
    
    def clear_history(self):
        """Clear the calculation history."""
        self.history.clear()


def quick_calculate(operation: str, a: float, b: float = None) -> float:
    """
    Quick calculation function for simple operations.
    
    Args:
        operation (str): Operation to perform ('add', 'subtract', etc.)
        a (float): First operand
        b (float): Second operand (optional for some operations)
        
    Returns:
        float: Result of the operation
    """
    calc = Calculator()
    
    if operation == 'add' and b is not None:
        return calc.add(a, b)
    elif operation == 'subtract' and b is not None:
        return calc.subtract(a, b)
    elif operation == 'multiply' and b is not None:
        return calc.multiply(a, b)
    elif operation == 'divide' and b is not None:
        return calc.divide(a, b)
    else:
        raise ValueError(f"Invalid operation: {operation}")


if __name__ == "__main__":
    # Example usage
    calc = Calculator(precision=3)
    
    print("Basic Calculator Demo:")
    print(f"5 + 3 = {calc.add(5, 3)}")
    print(f"10 - 4 = {calc.subtract(10, 4)}")
    print(f"6 * 7 = {calc.multiply(6, 7)}")
    print(f"15 / 3 = {calc.divide(15, 3)}")
    
    print("\nCalculation History:")
    for calculation in calc.get_history():
        print(calculation)
