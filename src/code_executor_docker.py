"""
Docker-based Code Executor - Maximum security with container isolation

This provides true sandboxing by executing code in isolated Docker containers.

Requirements:
    - Docker installed and running
    - docker-py: pip install docker
"""

import re
import tempfile
from typing import Optional, Dict, Any
from pathlib import Path
import pandas as pd


class DockerCodeExecutor:
    """
    Execute Python code in isolated Docker containers
    
    Security features:
    - Complete process isolation
    - No access to host filesystem (except mounted data)
    - Network disabled
    - Resource limits (CPU, memory)
    - Automatic cleanup
    """
    
    def __init__(
        self,
        image: str = "python:3.11-slim",
        timeout: int = 30,
        memory_limit: str = "512m",
        cpu_limit: float = 1.0
    ):
        """
        Initialize Docker executor
        
        Args:
            image: Docker image to use
            timeout: Maximum execution time in seconds
            memory_limit: Memory limit (e.g., "512m", "1g")
            cpu_limit: CPU limit (e.g., 1.0 = 1 core)
        """
        self.image = image
        self.timeout = timeout
        self.memory_limit = memory_limit
        self.cpu_limit = cpu_limit
        
        try:
            import docker
            self.docker_client = docker.from_env()
            self.docker_available = True
        except Exception as e:
            print(f"Warning: Docker not available: {e}")
            self.docker_available = False
    
    def extract_code(self, code_with_tags: str) -> Optional[str]:
        """Extract Python code from tags"""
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
        Execute code in Docker container
        
        Process:
        1. Save DataFrame to temporary CSV
        2. Save code to temporary file
        3. Run Docker container with mounted volumes
        4. Capture output
        5. Retrieve generated files
        6. Cleanup
        """
        if not self.docker_available:
            return {
                "success": False,
                "code": None,
                "error": "Docker is not available. Install: pip install docker"
            }
        
        # Extract code
        code = self.extract_code(code_with_tags)
        if not code:
            return {
                "success": False,
                "code": None,
                "error": "No code found in <execute_python> tags"
            }
        
        # Create temporary directory for execution
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = Path(tmpdir)
            
            # 1. Save DataFrame
            data_csv = tmpdir_path / "data.csv"
            dataframe.to_csv(data_csv, index=False)
            
            # 2. Create Python script
            script = tmpdir_path / "script.py"
            full_code = f"""
import pandas as pd
import sys

# Load data
df = pd.read_csv('/workspace/data.csv')

# User code
{code}
"""
            script.write_text(full_code)
            
            # 3. Run in Docker container
            try:
                container = self.docker_client.containers.run(
                    image=self.image,
                    command=["python", "/workspace/script.py"],
                    volumes={
                        str(tmpdir_path): {
                            'bind': '/workspace',
                            'mode': 'rw'
                        }
                    },
                    network_disabled=True,  # No network access
                    mem_limit=self.memory_limit,
                    cpu_quota=int(self.cpu_limit * 100000),
                    remove=True,  # Auto cleanup
                    detach=False,
                    stdout=True,
                    stderr=True,
                    timeout=self.timeout
                )
                
                # Get output
                output = container.decode('utf-8') if isinstance(container, bytes) else str(container)
                
                # Check for generated files
                result = {
                    "success": True,
                    "code": code,
                    "error": None,
                    "output": output
                }
                
                # Check if chart was generated
                if output_path:
                    chart_name = Path(output_path).name
                    generated_chart = tmpdir_path / chart_name
                    if generated_chart.exists():
                        # Copy to output location
                        import shutil
                        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy(generated_chart, output_path)
                        result["output_file"] = output_path
                
                return result
                
            except Exception as e:
                return {
                    "success": False,
                    "code": code,
                    "error": f"Docker execution failed: {str(e)}",
                    "output_file": None
                }


# Comparison of all three approaches
class SecurityComparison:
    """
    Security Level Comparison
    
    Level 1: Basic (Current Implementation)
    - Namespace isolation only
    - Fast and simple
    - Security: Low
    - Use: Development only
    
    Level 2: Safe Executor
    - Import whitelist
    - Function blacklist
    - AST validation
    - Security: Medium
    - Use: Trusted environments
    
    Level 3: Docker Executor
    - Complete isolation
    - Resource limits
    - Network disabled
    - Security: High
    - Use: Production with untrusted code
    """
    
    @staticmethod
    def get_comparison_table():
        return """
╔════════════════════╦═══════════╦══════════════╦═══════════════╗
║ Feature            ║ Level 1   ║ Level 2      ║ Level 3       ║
╠════════════════════╬═══════════╬══════════════╬═══════════════╣
║ Namespace Isolation║ ✓         ║ ✓            ║ ✓             ║
║ Import Control     ║ ✗         ║ ✓            ║ ✓             ║
║ Function Blacklist ║ ✗         ║ ✓            ║ ✓             ║
║ Process Isolation  ║ ✗         ║ ✗            ║ ✓             ║
║ Filesystem Limits  ║ ✗         ║ ✗            ║ ✓             ║
║ Network Disabled   ║ ✗         ║ ✗            ║ ✓             ║
║ Resource Limits    ║ ✗         ║ ✗            ║ ✓             ║
║ Performance        ║ Fast      ║ Fast         ║ Slow (100ms+) ║
║ Setup Complexity   ║ None      ║ Low          ║ High (Docker) ║
║ Security Level     ║ Low       ║ Medium       ║ High          ║
╚════════════════════╩═══════════╩══════════════╩═══════════════╝
        """


# Example usage
if __name__ == "__main__":
    print(SecurityComparison.get_comparison_table())
    
    print("\nLevel 1 (Current): src/code_executor.py")
    print("  - exec(code, {'df': dataframe})")
    print("  - Simple and fast")
    print("  - Not secure for untrusted code")
    
    print("\nLevel 2 (Safe): src/code_executor_safe.py")
    print("  - AST parsing + whitelist")
    print("  - Blocks dangerous imports/functions")
    print("  - Good for trusted AI models")
    
    print("\nLevel 3 (Docker): src/code_executor_docker.py")
    print("  - Docker container isolation")
    print("  - Maximum security")
    print("  - Required for production")

