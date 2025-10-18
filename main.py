"""
Chart Generation CLI - Simple command-line interface

Usage:
    uv run main.py data.csv
    uv run main.py data.csv --instruction "Create a bar chart"
    uv run main.py data.csv --gen-model gpt-4o-mini --ref-model gpt-4o
"""

import sys
from pathlib import Path
from datetime import datetime

from src.cli import parse_args
from src.workflow import ChartWorkflow
from src.utils import generate_default_instruction
from src.logging_config import get_logger


def main():
    """Main entry point"""
    args = parse_args()
    
    # Initialize logger
    logger = get_logger()
    
    # Validate data file
    data_file = Path(args.data_file)
    if not data_file.exists():
        logger.error(f"Data file not found: {data_file}")
        sys.exit(1)
    
    # Create timestamp for unique filenames
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    try:
        # Print header
        logger.header("Chart Generation with AI Reflection")
        logger.data(f"Loading: {data_file}")
        logger.time(f"Timestamp: {timestamp}")
        logger.model(f"Generation: {args.gen_model}")
        logger.model(f"Reflection: {args.ref_model}")
        logger.info(f"Output: {args.output_dir}")
        
        # Initialize workflow
        workflow = ChartWorkflow(
            data_path=str(data_file),
            generation_model=args.gen_model,
            reflection_model=args.ref_model,
            output_dir=args.output_dir
        )
        
        # Print data info
        info = workflow.get_dataframe_info()
        logger.info(f"Dataset: {info['shape'][0]} rows x {info['shape'][1]} columns")
        logger.info(f"Columns: {', '.join(info['columns'][:8])}")
        if len(info['columns']) > 8:
            logger.info(f"         ... and {len(info['columns']) - 8} more")
        
        # Get or generate instruction
        if args.instruction:
            instruction = args.instruction
            is_auto_generated = False
        else:
            instruction = generate_default_instruction(workflow.df)
            is_auto_generated = True
        
        logger.instruction(instruction, is_auto=is_auto_generated)
        
        # Run workflow
        logger.section("Starting workflow (this may take 30-60 seconds)...")
        
        result = workflow.run(
            instruction=instruction,
            image_basename=f"chart_{timestamp}"
        )
        
        # Display results
        logger.section("RESULTS")
        
        if result.get('success'):
            logger.success("Workflow completed successfully!")
            
            logger.result("V1", f"Initial chart: {result['chart_v1']}")
            logger.feedback(result['feedback'])
            logger.result("V2", f"Improved chart: {result['chart_v2']}")
            
            logger.section("SUCCESS! Charts saved with timestamp:")
            logger.info(f"  - chart_{timestamp}_v1.png")
            logger.info(f"  - chart_{timestamp}_v2.png")
            logger.info("")
            
        else:
            logger.failure(f"Workflow failed: {result.get('error')}")
            sys.exit(1)
        
    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        import traceback
        logger.debug(traceback.format_exc())
        sys.exit(1)


if __name__ == "__main__":
    main()
