from fastapi import FastAPI,Depends,HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc ,func
from database import SessionLocal,Base,engine
from models import Expense
from schemas import ExpenseRequest,ExpenseResponse
from datetime import date

Base.metadata.create_all(bind=engine)
app=FastAPI()
def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()  

@app.post("/expense",response_model=ExpenseResponse)
def create_expense(exp:ExpenseRequest,db:Session =Depends(get_db)):
    if exp.category.lower() in ["food","education","travel"]:
        add_exp=Expense(title=exp.title,amount=exp.amount,category=exp.category,exp_date=exp.exp_date)
        db.add(add_exp)
        db.commit()
        db.refresh(add_exp)
        return add_exp
    else:
        return {"Error":"Please enter correct category"}

@app.get("/expense",response_model=list[ExpenseResponse])
def get_expenses(category:str|None=None,min_amt:int|None=None,max_amt:int|None=None,exp_date:date|None=None
                ,db:Session = Depends(get_db)):
    if category:
        exp=db.query(Expense).filter(Expense.category==category).all()
        if len(exp)==0:
            raise HTTPException(status_code=404,detail="Category not found")
        return exp
    if max_amt and min_amt:
        exp=db.query(Expense).filter((Expense.amount>=min_amt) & (Expense.amount<=max_amt)).all()
        if len(exp)==0:
            raise HTTPException(status_code=404,detail="No data found")
        return exp
    if min_amt:
        exp=db.query(Expense).filter(Expense.amount>=min_amt).all()
        if len(exp)==0:
            raise HTTPException(status_code=404,detail="No data found")
        return exp
    if max_amt:
        exp=db.query(Expense).filter(Expense.amount<=max_amt).all()
        if len(exp)==0:
            raise HTTPException(status_code=404,detail="No data found")
        return exp
    if exp_date:
        exp=db.query(Expense).filter(Expense.exp_date==exp_date).all()
        if len(exp)==0:
            raise HTTPException(status_code=404,detail="No data found")
        return exp
    
    return db.query(Expense).all()

@app.get("/expense/sort",response_model=list[ExpenseResponse])
def get_exp_sorted(sot:str,order:str,db:Session = Depends(get_db)):
    if sot=="amt":
        if order=="desc":
            return db.query(Expense).order_by(desc(Expense.amount)).all()
        elif order=="aesc":
            return db.query(Expense).order_by(Expense.amount).all()
        else:
            raise HTTPException(status_code=404,detail="Wrong order")
    if sot=="date":
        if order=="desc":
            return db.query(Expense).order_by(desc(Expense.exp_date)).all()
        elif order=="aesc":
            return db.query(Expense).order_by(Expense.exp_date).all()
        else:
           raise HTTPException(status_code=404,detail="Wrong order")
     
    return {"Error":"Pls select sorting value"}

@app.get("/expense/search",response_model=list[ExpenseResponse])
def get_exp_by_title(title:str,db:Session = Depends(get_db)):
    exp= db.query(Expense).filter(Expense.title==title).all()
    if len(exp)==0:
        raise HTTPException(status_code=404,detail="Please enter title")
    return exp

@app.get("/expense/total")
def get_total(db:Session = Depends(get_db)):
    total = db.query(func.sum(Expense.amount)).scalar()
    return {"Total Amonut":total}

@app.get("/expense/summary")
def get_exp_summary(db:Session = Depends(get_db)):
    summary={}
    exp_list=db.query(Expense.category).distinct().all()
    for i in exp_list:
        total=db.query(func.sum(Expense.amount)).filter(Expense.category==i[0]).scalar()
        summary[i[0]]=total
    return summary

@app.get("/expense/last_five",response_model=list[ExpenseResponse])
def get_last_five_expense(db:Session = Depends(get_db)):
    exp=db.query(Expense).order_by(desc(Expense.id)).all()
    return exp[0:5]

@app.get("/expense/today",response_model=list[ExpenseResponse])
def get_today_exp(db:Session = Depends(get_db)):
    dt=date.today()
    exp=db.query(Expense).filter(Expense.exp_date==dt).all()
    return exp

@app.get("/expense/{id}",response_model=ExpenseResponse)
def get_one_exp(id:int,db:Session = Depends(get_db)):
    exp=db.query(Expense).filter(Expense.id==id).first()
    if exp is None:
        raise HTTPException(status_code=404,detail="Expense id not found")
    return exp

@app.put("/expense/{id}",response_model=ExpenseResponse)
def update_exp(id:int,exp:ExpenseRequest,db:Session = Depends(get_db)):
    exp_update=db.query(Expense).filter(Expense.id==id).first()
    if exp_update is None:
        raise HTTPException(status_code=404,detail="Expense id is not fount...")
    exp_update.title=exp.title
    exp_update.amount=exp.amount
    exp_update.category=exp.category
    exp_update.exp_date=exp.exp_date
    db.commit()
    db.refresh(exp_update)
    return exp_update

@app.delete("/expense/{id}")
def delete_exp(id:int , db:Session = Depends(get_db)):
    exp=db.query(Expense).filter(Expense.id==id).first()
    if exp is None:
        raise HTTPException(status_code=404,detail="Expense id is not fount...")
    db.delete(exp)
    db.commit()
    return {"message":"Expense is deleted"}
    