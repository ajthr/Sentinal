import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.scheduler import jobs
from src.utils import logger

if __name__ == "__main__":
    log = logger.get_logger("force_trigger")
    log.info("Force triggering research pipeline...")
    
    try:
        jobs.run_research_pipeline()
        log.info("Research pipeline execution completed.")
    except Exception as e:
        log.error(f"Execution failed: {e}")
        sys.exit(1)
