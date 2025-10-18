"""
Agents for Chart Generation and Reflection
"""

import json
import re
from typing import Tuple, Optional
import pandas as pd
from .llm_client import LLMClient


class CodeGeneratorAgent:
    """Agent that generates matplotlib code from natural language instructions"""
    
    def __init__(self, model: str = "gpt-4o-mini"):
        """
        Initialize code generator
        
        Args:
            model: LLM model to use
        """
        self.model = model
        self.client = LLMClient()
    
    def generate(
        self, 
        instruction: str, 
        dataframe: pd.DataFrame,
        output_path: str = "chart.png"
    ) -> str:
        """
        Generate matplotlib code based on instruction
        
        Args:
            instruction: Natural language instruction for chart
            dataframe: DataFrame to visualize
            output_path: Path where chart should be saved
            
        Returns:
            Generated code wrapped in <execute_python> tags
        """
        # Get schema information
        schema = self._get_schema_description(dataframe)
        
        # Build prompt
        prompt = f"""
You are a data visualization expert.

Return your answer *strictly* in this format:

<execute_python>
# valid python code here
</execute_python>

Do not add explanations, only the tags and the code.

The code should create a visualization from a DataFrame 'df' with these columns:
{schema}

User instruction: {instruction}

Requirements for the code:
1. Assume the DataFrame is already loaded as 'df'.
2. Use matplotlib for plotting.
3. Add clear title, axis labels, and legend if needed.
4. Save the figure as '{output_path}' with dpi=300.
5. Do not call plt.show().
6. Close all plots with plt.close().
7. Add all necessary import statements (matplotlib, pandas, etc.)

Return ONLY the code wrapped in <execute_python> tags.
"""
        
        # Context label for token tracking: generation
        response = self.client.call_text(self.model, prompt, context="generation")
        return response
    
    def _get_schema_description(self, df: pd.DataFrame) -> str:
        """Generate human-readable schema description"""
        schema_lines = []
        for col, dtype in df.dtypes.items():
            schema_lines.append(f"- {col}: {dtype}")
        return "\n".join(schema_lines)


class ReflectorAgent:
    """Agent that reflects on charts and suggests improvements"""
    
    def __init__(self, model: str = "gpt-4o"):
        """
        Initialize reflector
        
        Args:
            model: LLM model to use (should support vision)
        """
        self.model = model
        self.client = LLMClient()
    
    def reflect(
        self,
        chart_path: str,
        original_code: str,
        instruction: str,
        dataframe: pd.DataFrame,
        output_path: str = "chart_improved.png"
    ) -> Tuple[str, str]:
        """
        Reflect on chart and generate improved code
        
        Args:
            chart_path: Path to current chart image
            original_code: Original code that generated the chart
            instruction: Original user instruction
            dataframe: DataFrame being visualized
            output_path: Path for improved chart
            
        Returns:
            Tuple of (feedback_text, improved_code_with_tags)
        """
        # Get schema information
        schema = self._get_schema_description(dataframe)
        
        # Build prompt
        prompt = f"""
You are a data visualization expert.
Your task: critique the attached chart and the original code against the given instruction,
then return improved matplotlib code.

Original code (for context):
{original_code}

OUTPUT FORMAT (STRICT!):
1) First line: a valid JSON object with ONLY the "feedback" field.
Example: {{"feedback": "The legend is unclear and the axis labels overlap."}}

2) After a newline, output ONLY the refined Python code wrapped in:
<execute_python>
...
</execute_python>

3) Import all necessary libraries in the code. Don't assume any imports from the original code.

HARD CONSTRAINTS:
- Do NOT include Markdown, backticks, or any extra prose outside the two parts above.
- Use pandas/matplotlib only (no seaborn).
- Assume df already exists; do not read from files.
- Save to '{output_path}' with dpi=300.
- Always call plt.close() at the end (no plt.show()).
- Include all necessary import statements.

Schema (columns available in df):
{schema}

Instruction:
{instruction}
"""
        
        # Call LLM with image
        response = self.client.call_with_image(
            model=self.model,
            prompt=prompt,
            image_path=chart_path,
            context="reflection"
        )
        
        # Parse response
        feedback, refined_code = self._parse_response(response)
        
        return feedback, refined_code
    
    def _parse_response(self, response: str) -> Tuple[str, str]:
        """
        Parse LLM response to extract feedback and code
        
        Args:
            response: Raw LLM response
            
        Returns:
            Tuple of (feedback, code_with_tags)
        """
        # Extract feedback from first JSON line
        lines = response.strip().splitlines()
        json_line = lines[0].strip() if lines else ""
        
        feedback = ""
        try:
            obj = json.loads(json_line)
            feedback = str(obj.get("feedback", "")).strip()
        except Exception:
            # Fallback: try to find JSON anywhere in response
            match = re.search(r"\{.*?\}", response, flags=re.DOTALL)
            if match:
                try:
                    obj = json.loads(match.group(0))
                    feedback = str(obj.get("feedback", "")).strip()
                except Exception:
                    feedback = "Unable to parse feedback"
        
        # Extract code from <execute_python> tags
        code_match = re.search(r"<execute_python>([\s\S]*?)</execute_python>", response)
        if code_match:
            code_body = code_match.group(1).strip()
            refined_code = f"<execute_python>\n{code_body}\n</execute_python>"
        else:
            refined_code = "<execute_python>\n# No code generated\n</execute_python>"
        
        return feedback, refined_code
    
    def _get_schema_description(self, df: pd.DataFrame) -> str:
        """Generate human-readable schema description"""
        schema_lines = []
        for col, dtype in df.dtypes.items():
            schema_lines.append(f"- {col}: {dtype}")
        return "\n".join(schema_lines)


class DataLoader:
    """Simple data loader with basic preprocessing"""
    
    @staticmethod
    def load_csv(file_path: str) -> pd.DataFrame:
        """
        Load CSV and derive date-related features
        
        Args:
            file_path: Path to CSV file
            
        Returns:
            Loaded and processed DataFrame
        """
        df = pd.read_csv(file_path)
        
        # Derive date features if 'date' column exists
        if "date" in df.columns:
            df["date"] = pd.to_datetime(df["date"], errors="coerce")
            df["quarter"] = df["date"].dt.quarter
            df["month"] = df["date"].dt.month
            df["year"] = df["date"].dt.year
        
        return df

