import subprocess
import json
from loguru import logger
from typing import Dict, Any, Optional, Union
import os

class KubectlExecutor:
    """
    A utility to safely execute kubectl commands.
    """
    
    @staticmethod
    def run(command: str, namespace: Optional[str] = None, context: Optional[str] = None) -> Dict[str, Any]:
        """
        Runs a kubectl command and returns the output.
        Expects commands to be passed without 'kubectl ' prefix.
        E.g., run('get pods -o json')
        """
        full_command = f"kubectl {command}"
        if namespace:
            full_command += f" -n {namespace}"
        if context:
            full_command += f" --context={context}"
            
        env = os.environ.copy()
        env["PATH"] = f"/opt/homebrew/bin:/usr/local/bin:{env.get('PATH', '')}"

        logger.info(f"Executing: {full_command}")
        
        try:
            result = subprocess.run(
                full_command,
                shell=True,
                check=False,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                env=env
            )
            
            if result.returncode != 0:
                logger.error(f"Command failed: {full_command}")
                logger.error(f"Error: {result.stderr}")
                return {
                    "success": False,
                    "error": result.stderr.strip(),
                    "output": None
                }
                
            output = result.stdout.strip()
            
            # Try to parse as JSON if possible, otherwise return raw string
            parsed_output = output
            if "-o json" in command or "-o=json" in command:
                try:
                    parsed_output = json.loads(output)
                except json.JSONDecodeError:
                    pass
                    
            return {
                "success": True,
                "error": None,
                "output": parsed_output
            }
            
        except Exception as e:
            logger.exception(f"Exception executing command: {full_command}")
            return {
                "success": False,
                "error": str(e),
                "output": None
            }
