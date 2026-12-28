from fastapi import FastAPI,HTTPException,status,Query,Path
from fastapi.responses import JSONResponse
from pydantic import BaseModel,Field
from typing import Literal,Annotated,Optional,List,Dict
import sqlite3 as sq
from datetime import date,datetime
from contextlib import asynccontextmanager

class CheckPost(BaseModel):

    Title : Annotated[str,Field(...,min_length=3,max_length=49)]
    Expenditure : Annotated[int,Field(...,gt=0,lt=9999999,strict=True)]
    Category : Annotated[Literal["Food & Dining", "Groceries","Transport & Fuel","Bills & Utilities","Shopping & Clothing","Health & Medical", "Entertainment","Education","Others"],Field(...)]
    Payment_Method : Annotated[Literal['UPI', 'Cash', 'Card', 'NetBanking'],Field(...)]
    Date : date = Field(default_factory=date.today)
    Is_recurring : Annotated[Literal[True,False],Field(...)]

class CheckPut(BaseModel):

    Title : Annotated[Optional[str],Field(min_length=3,max_length=49)] = None
    Expenditure : Annotated[Optional[int],Field(gt=0,lt=9999999,strict=True)] = None
    Category : Optional[Literal["Food & Dining", "Groceries","Transport & Fuel","Bills & Utilities","Shopping & Clothing","Health & Medical", "Entertainment","Education","Others"]] = None
    Payment_Method : Optional[Literal['UPI', 'Cash', 'Card', 'NetBanking']] = None
    Date : Optional[date] = None
    Is_recurring : Optional[Literal[True,False]] =None

link = r"MyFirstDb.db"
def createTable():
# print(dir(sq))
    try:
        with sq.connect(link) as connect:
            cursor = connect.cursor()
            cursor.execute(""" 
            CREATE TABLE IF NOT EXISTS Expense_Tracker (Id INTEGER PRIMARY KEY ,
            Title TEXT NOT NULL ,
            Expenditure INTEGER NOT NULL CHECK(Expenditure > 0) ,
            Category TEXT NOT NULL CHECK(Category IN("Food & Dining", "Groceries","Transport & Fuel","Bills & Utilities","Shopping & Clothing","Health & Medical", "Entertainment","Education","Others") ),
            Payment_Method TEXT NOT NULL CHECK(Payment_Method IN('UPI', 'Cash', 'Card', 'NetBanking')),
            Date TEXT NOT NULL ,
            Created_At TEXT NOT NULL ,
            Is_Recurring INTEGER NOT NULL CHECK( Is_Recurring IN (0,1) ))
            """)
    
    except sq.DatabaseError as dberr:
        print(f"Error Occured {dberr}")
        raise

    except Exception as e:
        print(f"Error Occured : {e}")
        raise

    else:
        print(f"database created ")

@asynccontextmanager
async def start(app: FastAPI):
    createTable()
    yield
    print(f"the server with table Expense_Track is eliminated")

app = FastAPI(lifespan = start)

def read_data(for_one = None, to_filter = None ):

    with sq.connect(link) as conn:
        conn.row_factory = sq.Row
        try:
            cur = conn.cursor()       
            if to_filter is None:
                if for_one is None :
                    data = cur.execute(""" SELECT * FROM Expense_Tracker """)
                    result = data.fetchall()
                    if not result:
                        raise HTTPException(status_code=404,detail=" The Table you are looking for is Empty")
                
                else:
                    data = cur.execute(""" SELECT * FROM Expense_Tracker WHERE Id=?; """,[for_one])
                    result = data.fetchone()
                    if not result:
                        raise HTTPException(status_code=404,detail="No result found for corresponding id")
            else:
                data = cur.execute(f"SELECT * FROM Expense_Tracker WHERE {to_filter[0]} = ?",[to_filter[1]])
                result = data.fetchall()
                if not result:
                    raise HTTPException(status_code=404,detail="No Row could be Selecetd for given Category and Value")

        except sq.DatabaseError as dberr:
            raise HTTPException(detail=f"err{dberr}",status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        except HTTPException :
            raise 
                
        except Exception as e:
            raise HTTPException(detail=f"Error Occured : {e}",status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        return result


def save_data(new_data : Dict):
    with sq.connect(link) as conn:
            try:
                cur = conn.cursor()
                cur.execute(f""" INSERT INTO Expense_tracker (Title,Expenditure,Category,Payment_Method,Date,Is_recurring,Created_At) VALUES(?,?,?,?,?,?,?)""",[new_data["Title"],new_data["Expenditure"],new_data["Category"],new_data["Payment_Method"],new_data["Date"],new_data["Is_recurring"],datetime.now().isoformat()])
            except HTTPException :
                raise
            except Exception as e:
                raise HTTPException(detail=f"Error occured : {e}",status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            return cur.lastrowid
            
def update_data(id : int ,data : Dict ,col : List[str]):
    with sq.connect(link) as conn:
        try:
            cur = conn.cursor()
            for individual in col:
                cur.execute(f""" UPDATE Expense_tracker SET {individual}= ? WHERE Id = ?""",[data[individual],id])
        except Exception as e:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail=f"Error occured : {e}")
        
        return f"data updated at {id} id"

def delete_data(id : int ):
    with sq.connect(link) as conn:
            try:
                cur = conn.cursor()
                res = cur.execute(f""" DELETE FROM Expense_tracker WHERE Id = ?""",[id])
            except Exception as e:
                raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail=f"Error occured : {e}")
            
            return f"data deleted for {id} id "
    
            
@app.get("/")
def root():
    return {"message":"this is home page of backend project"}

@app.get("/wholedata")
def alldata():
    data = read_data()
    # print(data)
    return data

@app.get("/onedata/{id}")
def onedata(id : Annotated[int,Path(gt=0)]):
    data = read_data(for_one=id)

    return data

@app.post("/adddata")
def adddata(data : CheckPost):
    data = data.model_dump(mode="json")
    # print(data)
    saved_id = save_data(data)

    return JSONResponse(status_code=201,content=f"new record created at id {saved_id}")

@app.put("/changedata/{id}")
def changedata(id : Annotated[int,Path(gt=0)] , updated : CheckPut ):
    updated = updated.model_dump(mode="json")
    changedcol = [ col for col in updated if updated[col] != None]
    if not changedcol:
        raise HTTPException(status_code=400,detail=f"no new content to update")
    
    read_data(for_one=id)
    result = update_data(id,updated,changedcol)

    return JSONResponse(content=result,status_code=status.HTTP_200_OK)

@app.delete("/deletedata/{id}")
def deletedata(id : Annotated[int,Path(gt=0)]):
    read_data(for_one=id)        
    res = delete_data(id)

    return JSONResponse(status_code=status.HTTP_200_OK,content=res)

@app.get("/filterdata")
def filterdata(filter_by : Annotated[str,Query()],value : Annotated[str,Query()]):
    filter_cols = ["Category","Payment_Method"]
    if filter_by not in filter_cols:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=f"INVALID!! choose the filter by from {filter_cols}")
    value_cols=[["Food & Dining", "Groceries","Transport & Fuel","Bills & Utilities","Shopping & Clothing","Health & Medical", "Entertainment","Education","Others"],['UPI', 'Cash', 'Card', 'NetBanking']]
    if filter_by == filter_cols[0]:
        if value not in value_cols[0]:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=f"INVALID!! choose the values from {value_cols[0]}")
    else:
        if value not in value_cols[1]:
            raise HTTPException(detail=f"INVALID!! choose the value from {value_cols[1]}",status_code=status.HTTP_400_BAD_REQUEST)
    data = read_data(to_filter=[filter_by,value])
    return data
# save_data()
# try:
#     for i in range(6):
#         with sq.connect(link) as conn:
#             cur = conn.cursor()
#             cur.execute(f""" DELETE FROM EXPENSE_TRACKER """)
#             cur.execute(f""" DELETE FROM sqlite_sequence WHERE name = 'Expense_Tracker' """)
#             print(cur.lastrowid)
# except Exception as e:
#     print(e)
# else:
#     print("done",cur.rowcount)

# adddata(CheckPost(Title= "Grocery Shopping",
#     Expenditure= 1200,
#     Category= "Food",
#     Payment_Method= "UPI",
#     Date= "2026-12-28",
#     Is_recurring= False))