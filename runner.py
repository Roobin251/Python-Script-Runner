import subprocess
import sys
import os
import uuid
from logger import setup_logger

logger = setup_logger()

def execute_script(script_content, task_id=None):
    """
    Executes the provided python script content.
    Captures stdout and stderr.
    Thread-safe implementation using unique temp files.
    """
    context = f"[Task {task_id}] " if task_id else ""
    logger.info(f"{context}Starting script execution...")
    
    # Generate unique temp filename to allow concurrent execution
    temp_script_name = f"temp_exec_{uuid.uuid4().hex}.py"
    
    try:
        with open(temp_script_name, "w", encoding="utf-8") as f:
            f.write(script_content)
            
        logger.info(f"{context}Script written to {temp_script_name}")

        # Run the script as a subprocess
        process = subprocess.Popen(
            [sys.executable, temp_script_name],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=os.getcwd() # Ensure it runs in the project root so it can access 'data/'
        )

        stdout, stderr = process.communicate()
        
        if stdout:
            logger.info(f"{context}Output:\n{stdout}")
        
        if stderr:
             logger.error(f"{context}Error:\n{stderr}")
             
        logger.info(f"{context}Finished with return code: {process.returncode}")
        
        return {
            "stdout": stdout,
            "stderr": stderr,
            "return_code": process.returncode
        }

    except Exception as e:
        error_msg = f"{context}System Error: {str(e)}"
        logger.critical(error_msg)
        return {
            "stdout": "",
            "stderr": error_msg,
            "return_code": -1
        }
    finally:
        # Cleanup unique temp file
        if os.path.exists(temp_script_name):
            try:
                os.remove(temp_script_name)
            except:
                pass
