from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from src.core.config import settings
from src.scheduler import jobs
from src.utils import logger

log = logger.get_logger(__name__)

def create_scheduler():
    scheduler = BackgroundScheduler()
    
    # Configurable Interval Research
    interval = settings.scheduler.get('interval_minutes', 60)
    scheduler.add_job(
        jobs.run_research_pipeline,
        IntervalTrigger(minutes=interval),
        id="research_pipeline"
    )
    
    scheduler.start()
    return scheduler
