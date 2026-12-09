from pathlib import Path
from sqlalchemy import URL

service_dir = Path(__file__).parent
src_dir = service_dir.parent
project_dir = src_dir.parent

DATABASE_DIR = src_dir/"data"
PRODUCT_DATABASE_DIR = DATABASE_DIR/"products.db"
USER_DATABASE_DIR = DATABASE_DIR/"users.db"
ORDER_DATABASE_DIR = DATABASE_DIR/"orders.db"

DATABASE_DIR.mkdir(parents=True, exist_ok=True)
PRODUCTS_DATABASE_URL = URL.create(drivername="sqlite+aiosqlite", database=str(PRODUCT_DATABASE_DIR))
USERS_DATABASE_URL = URL.create(drivername="sqlite+aiosqlite", database=str(USER_DATABASE_DIR))
ORDERS_DATABASE_URL = URL.create(drivername="sqlite+aiosqlite", database=str(ORDER_DATABASE_DIR))