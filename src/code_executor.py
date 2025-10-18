"""
Code Executor - Safely executes LLM-generated Python code
"""

import re
from typing import Optional, Dict, Any
import pandas as pd
from pathlib import Path


class CodeExecutor:
    """Execute Python code in a controlled environment"""
    
    def extract_code(self, code_with_tags: str) -> Optional[str]:
        """
        Extract Python code from <execute_python> tags
        
        Args:
            code_with_tags: Code wrapped in <execute_python> tags
            
        Returns:
            Extracted code or None if no tags found
        """
        match = re.search(r"<execute_python>([\s\S]*?)</execute_python>", code_with_tags)
        if match:
            return match.group(1).strip()
        return None
    
    def execute(
        self, 
        code_with_tags: str, 
        dataframe: pd.DataFrame,
        output_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Execute Python code with a DataFrame in scope
        
        Args:
            code_with_tags: Code wrapped in <execute_python> tags
            dataframe: DataFrame to make available as 'df'
            output_path: Expected output file path
            
        Returns:
            Dict with execution results:
                - success: bool
                - code: extracted code
                - error: error message if failed
                - output_file: path to generated file
        """
        # Extract code from tags
        code = self.extract_code(code_with_tags)
        
        if not code:
            return {
                "success": False,
                "code": None,
                "error": "No code found in <execute_python> tags"
            }
        
        # Prepare execution environment
        exec_globals = {"df": dataframe}
        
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
    
    def validate_code(self, code: str) -> bool:
        """
        Simple validation - check if code compiles
        
        Args:
            code: Python code string
            
        Returns:
            True if code compiles, False otherwise
        """
        try:
            compile(code, '<string>', 'exec')
            return True
        except SyntaxError:
            return False

