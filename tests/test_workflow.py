"""
Basic tests for the workflow
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.workflow import ChartWorkflow
from src.agents import DataLoader
from src.code_executor import CodeExecutor


def test_data_loading():
    """Test data loading"""
    print("Testing data loading...")
    
    df = DataLoader.load_csv("data/coffee_sales.csv")
    
    assert df is not None, "DataFrame should not be None"
    assert len(df) > 0, "DataFrame should have rows"
    assert "date" in df.columns, "Should have 'date' column"
    
    # Check derived columns
    assert "year" in df.columns, "Should have 'year' column"
    assert "quarter" in df.columns, "Should have 'quarter' column"
    assert "month" in df.columns, "Should have 'month' column"
    
    print("✓ Data loading test passed")


def test_code_extraction():
    """Test code extraction from tags"""
    print("Testing code extraction...")
    
    executor = CodeExecutor()
    
    code_with_tags = """
<execute_python>
import matplotlib.pyplot as plt
print("Hello")
</execute_python>
"""
    
    extracted = executor.extract_code(code_with_tags)
    
    assert extracted is not None, "Should extract code"
    assert "matplotlib" in extracted, "Should contain matplotlib import"
    assert "<execute_python>" not in extracted, "Should not contain tags"
    
    print("✓ Code extraction test passed")


def test_code_validation():
    """Test code validation"""
    print("Testing code validation...")
    
    executor = CodeExecutor()
    
    # Valid code
    valid_code = "x = 1 + 2"
    assert executor.validate_code(valid_code), "Valid code should pass"
    
    # Invalid code
    invalid_code = "x = 1 +"
    assert not executor.validate_code(invalid_code), "Invalid code should fail"
    
    print("✓ Code validation test passed")


def test_workflow_initialization():
    """Test workflow initialization"""
    print("Testing workflow initialization...")
    
    workflow = ChartWorkflow(
        data_path="data/coffee_sales.csv",
        generation_model="gpt-4o-mini",
        reflection_model="gpt-4o"
    )
    
    assert workflow.df is not None, "Should load data"
    assert workflow.generator is not None, "Should initialize generator"
    assert workflow.reflector is not None, "Should initialize reflector"
    assert workflow.executor is not None, "Should initialize executor"
    
    info = workflow.get_dataframe_info()
    assert "shape" in info, "Should return shape info"
    assert "columns" in info, "Should return columns info"
    
    print("✓ Workflow initialization test passed")


def run_all_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print("Running Tests")
    print("="*60 + "\n")
    
    tests = [
        test_data_loading,
        test_code_extraction,
        test_code_validation,
        test_workflow_initialization
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"✗ {test.__name__} failed: {e}")
            failed += 1
    
    print("\n" + "="*60)
    print(f"Results: {passed} passed, {failed} failed")
    print("="*60 + "\n")
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)

