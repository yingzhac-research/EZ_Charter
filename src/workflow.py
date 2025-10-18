"""
Chart Generation Workflow with Reflection Pattern
"""

import logging
from pathlib import Path
from typing import Dict, Any, Optional
import pandas as pd

from .agents import CodeGeneratorAgent, ReflectorAgent, DataLoader
from .code_executor import CodeExecutor
from .token_tracker import get_token_tracker

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ChartWorkflow:
    """
    End-to-end workflow for chart generation with reflection
    
    Implements the pattern:
    1. Generate V1 code
    2. Execute V1 -> produce chart_v1
    3. Reflect on V1 (image + code)
    4. Generate V2 code
    5. Execute V2 -> produce chart_v2
    """
    
    def __init__(
        self,
        data_path: str,
        generation_model: str = "gpt-4o-mini",
        reflection_model: str = "gpt-4o",
        output_dir: str = "outputs/charts"
    ):
        """
        Initialize workflow
        
        Args:
            data_path: Path to data file (CSV)
            generation_model: Model for code generation
            reflection_model: Model for reflection (should support vision)
            output_dir: Directory to save output charts
        """
        self.data_path = data_path
        self.generation_model = generation_model
        self.reflection_model = reflection_model
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Load data
        logger.info(f"Loading data from {data_path}")
        self.df = DataLoader.load_csv(data_path)
        logger.info(f"Loaded {len(self.df)} rows, {len(self.df.columns)} columns")
        
        # Initialize components
        self.generator = CodeGeneratorAgent(model=generation_model)
        self.reflector = ReflectorAgent(model=reflection_model)
        self.executor = CodeExecutor()
    
    def run(
        self, 
        instruction: str,
        image_basename: str = "chart"
    ) -> Dict[str, Any]:
        """
        Run the complete workflow
        
        Args:
            instruction: Natural language instruction for chart
            image_basename: Base name for output files
            
        Returns:
            Dictionary with all workflow results:
                - code_v1: Initial generated code
                - chart_v1: Path to initial chart
                - feedback: Reflection feedback
                - code_v2: Improved code
                - chart_v2: Path to improved chart
                - execution_v1: V1 execution details
                - execution_v2: V2 execution details
        """
        logger.info(f"Starting workflow with instruction: {instruction}")
        
        # Reset token tracker for this run
        try:
            get_token_tracker().reset()
        except Exception:
            pass
        
        # Define output paths
        chart_v1_path = str(self.output_dir / f"{image_basename}_v1.png")
        chart_v2_path = str(self.output_dir / f"{image_basename}_v2.png")
        
        # Step 1: Generate V1 code
        logger.info("Step 1: Generating initial code (V1)")
        code_v1 = self.generator.generate(
            instruction=instruction,
            dataframe=self.df,
            output_path=chart_v1_path
        )
        logger.info("V1 code generated")
        
        # Step 2: Execute V1
        logger.info("Step 2: Executing V1 code")
        execution_v1 = self.executor.execute(
            code_with_tags=code_v1,
            dataframe=self.df,
            output_path=chart_v1_path
        )
        
        if not execution_v1["success"]:
            logger.error(f"V1 execution failed: {execution_v1['error']}")
            return {
                "success": False,
                "error": "V1 execution failed",
                "details": execution_v1
            }
        
        logger.info(f"V1 chart saved to: {chart_v1_path}")
        
        # Step 3: Reflect on V1
        logger.info("Step 3: Reflecting on V1 chart and code")
        feedback, code_v2 = self.reflector.reflect(
            chart_path=chart_v1_path,
            original_code=code_v1,
            instruction=instruction,
            dataframe=self.df,
            output_path=chart_v2_path
        )
        logger.info(f"Feedback received: {feedback}")
        
        # Step 4: Execute V2
        logger.info("Step 4: Executing improved code (V2)")
        execution_v2 = self.executor.execute(
            code_with_tags=code_v2,
            dataframe=self.df,
            output_path=chart_v2_path
        )
        
        if not execution_v2["success"]:
            logger.warning(f"V2 execution failed: {execution_v2['error']}")
        else:
            logger.info(f"V2 chart saved to: {chart_v2_path}")
        
        # Compile results
        results = {
            "success": True,
            "code_v1": code_v1,
            "chart_v1": chart_v1_path,
            "execution_v1": execution_v1,
            "feedback": feedback,
            "code_v2": code_v2,
            "chart_v2": chart_v2_path if execution_v2["success"] else None,
            "execution_v2": execution_v2
        }
        
        # Write token usage summary
        try:
            tracker = get_token_tracker()
            summary_path = tracker.write_summary(logs_dir="outputs/logs")
            logger.info(f"[INFO] Token usage summary saved: {summary_path}")
        except Exception as _:
            # Do not fail workflow if summary writing fails
            logger.warning("[WARNING] Failed to write token usage summary")

        logger.info("Workflow completed successfully")
        return results
    
    def get_dataframe_info(self) -> Dict[str, Any]:
        """Get information about the loaded DataFrame"""
        return {
            "shape": self.df.shape,
            "columns": list(self.df.columns),
            "dtypes": {col: str(dtype) for col, dtype in self.df.dtypes.items()},
            "sample": self.df.head().to_dict()
        }

