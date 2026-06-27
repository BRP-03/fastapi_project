from sqlalchemy import Column , Integer , String , Date
from database import Base

class Expense(Base):
    __tablename__="expense_table_2"
    id=Column(Integer,primary_key=True,index=True)
    title=Column(String)
    amount=Column(Integer)
    category=Column(String)
    exp_date=Column(Date)