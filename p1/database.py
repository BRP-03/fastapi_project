from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker,declarative_base
url="postgresql://postgres:b_r_p@localhost/projects"
engine=create_engine(url)
SessionLocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)
Base=declarative_base()