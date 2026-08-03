import logging
import json
from pythonjsonlogger import jsonlogger

# Configure structured logging
logHandler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter(
    '%(timestamp)s %(level)s %(name)s %(message)s'
)
logHandler.setFormatter(formatter)

logger = logging.getLogger()
logger.addHandler(logHandler)
logger.setLevel(logging.INFO)

# Example usage in application
def log_event(event_type: str, details: dict):
    """Log structured event"""
    logger.info(
        "Event logged",
        extra={
            "event_type": event_type,
            "details": json.dumps(details),
            "timestamp": datetime.utcnow().isoformat()
        }
    )

# Error logging
def log_error(error: Exception, context: dict):
    """Log error with context"""
    logger.error(
        str(error),
        extra={
            "error_type": type(error).__name__,
            "context": json.dumps(context),
            "traceback": traceback.format_exc()
        }
    )
