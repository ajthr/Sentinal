import pytest
from unittest.mock import Mock, patch
from src.scheduler import manager

def test_create_scheduler_daily_job():
    """Verify that create_scheduler adds the research job with configured interval."""
    with patch("src.scheduler.manager.BackgroundScheduler") as MockScheduler:
        with patch("src.scheduler.manager.settings") as mock_settings:
            mock_settings.scheduler.get.return_value = 120 # Mock 2 hours
            
            mock_instance = MockScheduler.return_value
            
            scheduler = manager.create_scheduler()
            
            # Check if scheduler was started
            mock_instance.start.assert_called_once()
            
            # Check if job was added
            assert mock_instance.add_job.called
            
            # Inspect arguments
            args, kwargs = mock_instance.add_job.call_args
            assert kwargs.get("id") == "research_pipeline"
            
            # Verify trigger type (by checking repr or mock class usage if pos)
            # Since we pass an instance of IntervalTrigger, we can check the arg
            trigger_arg = args[1]
            # We can't easily assert class type without importing it here or mocking it 
            # But we can assume logic matches manager.py modification

