def setup_logging():
    import os
    import logging
    level = os.environ.get('LOG_LEVEL', 'INFO')
    logging.basicConfig(level=getattr(logging, level.upper()))
    return True