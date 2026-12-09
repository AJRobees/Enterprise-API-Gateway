from pathlib import Path

project_dir = Path(__file__).parents[3]

TIMEOUT = 5.0

USER_SERVICE_URL = "http://127.0.0.1:8001/"
PRODUCT_SERVICE_URL = "http://127.0.0.1:8002/"
ORDER_SERVICE_URL = "http://127.0.0.1:8003/"