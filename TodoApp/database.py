from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

SQLALCHEMY_DATABASE_URL="mysql+pymysql://root:manoj@127.0.0.1:3306/TodoApplicationsDatabase"

engine=create_engine(SQLALCHEMY_DATABASE_URL)#changed

SessionLocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)

Base=declarative_base()
