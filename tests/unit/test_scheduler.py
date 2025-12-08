import pytest
from unittest.mock import Mock, patch
from src.scheduler import manager

def test_create_scheduler_daily_job():
    """Verify that create_scheduler adds the daily research job."""
    with patch("src.scheduler.manager.BackgroundScheduler") as MockScheduler:
        mock_instance = MockScheduler.return_value
        
        scheduler = manager.create_scheduler()
        
        # Check if scheduler was started
        mock_instance.start.assert_called_once()
        
        # Check if job was added
        # We expect add_job to be called at least once
        assert mock_instance.add_job.called
        
        # Inspect arguments of the first add_job call
        args, kwargs = mock_instance.add_job.call_args
        assert kwargs.get("id") == "daily_research"
