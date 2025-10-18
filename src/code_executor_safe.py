"""
Safe Code Executor - Enhanced security with import restrictions
"""

import re
import ast
from typing import Optional, Dict, Any, Set
import pandas as pd
from pathlib import Path


class SafeCodeExecutor:
    """Execute Python code with import restrictions"""
    
    # Whitelist of allowed modules
    ALLOWED_IMPORTS = {
        'pandas', 'pd',
        'matplotlib', 'matplotlib.pyplot', 'plt',
        'numpy', 'np',
        'datetime',
        'math',
    }
    
    # Blacklisted dangerous functions
    BLACKLISTED_FUNCTIONS = {
        'exec', 'eval', 'compile',
        '__import__', 'open', 'input',
        'system', 'popen', 'subprocess'
    }
    
    def __init__(self):
        self.allowed_imports = self.ALLOWED_IMPORTS.copy()
        self.blacklisted_functions = self.BLACKLISTED_FUNCTIONS.copy()
    
    def extract_code(self, code_with_tags: str) -> Optional[str]:
        """Extract Python code from <execute_python> tags"""
        match = re.search(r"<execute_python>([\s\S]*?)</execute_python>", code_with_tags)
        if match:
            return match.group(1).strip()
        return None
    
    def validate_imports(self, code: str) -> tuple[bool, str]:
        """
        Validate that code only imports allowed modules
        
        Returns:
            (is_valid, error_message)
        """
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            return False, f"Syntax error: {e}"
        
        for node in ast.walk(tree):
            # Check Import statements (import x, import y)
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name not in self.allowed_imports:
                        return False, f"Import '{alias.name}' is not allowed"
            
            # Check ImportFrom statements (from x import y)
            elif isinstance(node, ast.ImportFrom):
                if node.module and node.module not in self.allowed_imports:
                    return False, f"Import from '{node.module}' is not allowed"
            
            # Check for dangerous function calls
            elif isinstance(node, ast.Name):
                if node.id in self.blacklisted_functions:
                    return False, f"Function '{node.id}' is blacklisted"
        
        return True, ""
    
    def create_safe_globals(self, dataframe: pd.DataFrame) -> Dict[str, Any]:
        """
        Create a restricted global namespace
        
        Only includes:
        - The DataFrame
        - Safe built-in functions
        """
        # Start with minimal builtins
        safe_builtins = {
            'print': print,
            'len': len,
            'range': range,
            'str': str,
            'int': int,
            'float': float,
            'bool': bool,
            'list': list,
            'dict': dict,
            'tuple': tuple,
            'set': set,
            'min': min,
            'max': max,
            'sum': sum,
            'abs': abs,
            'round': round,
            'sorted': sorted,
            'enumerate': enumerate,
            'zip': zip,
            # Add __builtins__ with only safe functions
            '__builtins__': {
                'print': print,
                'len': len,
                'range': range,
            }
        }
        
        return {
            'df': dataframe,
            **safe_builtins
        }
    
    def execute(
        self, 
        code_with_tags: str, 
        dataframe: pd.DataFrame,
        output_path: Optional[str] = None,
        strict_mode: bool = True
    ) -> Dict[str, Any]:
        """
        Execute Python code with security checks
        
        Args:
            code_with_tags: Code wrapped in <execute_python> tags
            dataframe: DataFrame to make available as 'df'
            output_path: Expected output file path
            strict_mode: If True, validate imports before execution
            
        Returns:
            Dict with execution results
        """
        # Extract code
        code = self.extract_code(code_with_tags)
        
        if not code:
            return {
                "success": False,
                "code": None,
                "error": "No code found in <execute_python> tags"
            }
        
        # Validate imports in strict mode
        if strict_mode:
            is_valid, error_msg = self.validate_imports(code)
            if not is_valid:
                return {
                    "success": False,
                    "code": code,
                    "error": f"Security validation failed: {error_msg}",
                    "output_file": None
                }
        
        # Create safe execution environment
        exec_globals = self.create_safe_globals(dataframe)
        
        try:
            # Execute the code
            exec(code, exec_globals)
            
            result = {
                "success": True,
                "code": code,
                "error": None
            }
            
            # Check if output file was created
            if output_path and Path(output_path).exists():
                result["output_file"] = output_path
            
            return result
            
        except Exception as e:
            return {
                "success": False,
                "code": code,
                "error": str(e),
                "output_file": None
            }


# Example usage comparison
if __name__ == "__main__":
    import pandas as pd
    
    # Create sample data
    df = pd.DataFrame({'a': [1, 2, 3], 'b': [4, 5, 6]})
    
    executor = SafeCodeExecutor()
    
    # Test 1: Safe code (should work)
    safe_code = """
<execute_python>
import pandas as pd
import matplotlib.pyplot as plt

result = df['a'].sum()
print(f"Sum: {result}")
</execute_python>
"""
    
    print("Test 1: Safe code")
    result = executor.execute(safe_code, df)
    print(f"  Success: {result['success']}")
    
    # Test 2: Dangerous code (should fail)
    dangerous_code = """
<execute_python>
import os
os.system("echo 'This would be blocked'")
</execute_python>
"""
    
    print("\nTest 2: Dangerous code")
    result = executor.execute(dangerous_code, df)
    print(f"  Success: {result['success']}")
    print(f"  Error: {result['error']}")
    
    # Test 3: Blacklisted function (should fail)
    blacklisted_code = """
<execute_python>
eval("print('This would be blocked')")
</execute_python>
"""
    
    print("\nTest 3: Blacklisted function")
    result = executor.execute(blacklisted_code, df)
    print(f"  Success: {result['success']}")
    print(f"  Error: {result['error']}")

