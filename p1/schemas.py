from pydantic import BaseModel , Field
from datetime import date

class ExpenseRequest(BaseModel):
    title:str = Field(max_length=100,min_length=3)
    amount:int = Field(gt=0)
    category:str = Field(min_length=3)
    exp_date:date

class ExpenseResponse(BaseModel):
    title:str
    amount:int
    category:str
    id:int
    exp_date:date
    