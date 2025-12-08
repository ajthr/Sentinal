from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from src.scheduler import jobs
from src.utils import logger

log = logger.get_logger(__name__)

def create_scheduler():
    scheduler = BackgroundScheduler()
    
    # Daily Research
    scheduler.add_job(
        jobs.run_research_pipeline,
        CronTrigger(hour=10, minute=15),
        id="daily_research"
    )
    
    scheduler.start()
    return scheduler
