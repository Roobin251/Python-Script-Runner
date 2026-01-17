import time
import threading
from db import get_pending_tasks, update_task_status, log_execution
from runner import execute_script
import logging

logger = logging.getLogger("UniversalRunner")

class Scheduler:
    def __init__(self):
        self.running = False
        self.thread = None

    def start(self):
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._run_loop, daemon=True)
            self.thread.start()
            logger.info("Scheduler started.")

    def _run_loop(self):
        while self.running:
            try:
                self._check_and_run_tasks()
            except Exception as e:
                logger.error(f"Scheduler Error: {e}")
            time.sleep(10) # Check every 10 seconds

    def _check_and_run_tasks(self):
        pending_tasks = get_pending_tasks()
        
        for task in pending_tasks:
            task_id = task['id']
            script = task['script']
            
            logger.info(f"Scheduler: Starting Task {task_id} - {task['title']}")
            
            # Update status to Running
            update_task_status(task_id, 'Running')
            
            # Execute in a separate thread to not block the scheduler loop 
            # (allowing multiple tasks to start if needed)
            threading.Thread(target=self._execute_wrapper, args=(task_id, script)).start()

    def _execute_wrapper(self, task_id, script):
        try:
            result = execute_script(script, task_id=task_id)
            
            status = 'Completed' if result['return_code'] == 0 else 'Failed'
            output = result['stdout']
            error = result['stderr']
            
            # Log result to DB
            log_execution(task_id, status, output, error)
            
            # Update Task Status (Mark as Completed or optionally reset for recurring?)
            # For now, one-time tasks stay Completed.
            update_task_status(task_id, status)
            logger.info(f"Scheduler: Task {task_id} finished as {status}")
            
        except Exception as e:
            logger.error(f"Scheduler Execution Error for Task {task_id}: {e}")
            update_task_status(task_id, 'Failed')

scheduler_instance = Scheduler()

def start_scheduler():
    scheduler_instance.start()
