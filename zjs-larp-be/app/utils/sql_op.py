from sqlmodel import create_engine
from app.utils.tools import get_config
from sqlalchemy.pool import QueuePool


app_config = get_config()
db_config = app_config['database']
host = db_config['host']
username = db_config['username']
password = db_config['password']
database = db_config['larp']
port = db_config.get('port', 3306)
mysql_url = f"mysql+mysqlconnector://{username}:{password}@{host}:{port}/{database}"
engine = create_engine(mysql_url, echo=False, pool_size=10, max_overflow=10, pool_recycle=3600, pool_pre_ping=True)


def get_engine():
    return engine





if __name__ == '__main__':
    #use sqlmodel to query the database
    
    pass

