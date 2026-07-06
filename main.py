from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

app=FastAPI()

tasks_db=[
{"id":1,"title":"Thiet ke database Shop AI","description":"Xay dung bang va toi uu index","assignee":"QuyDev","priority":1,"status":"todo","created_at":"2026-07-01T09:00:00Z"},
{"id":2,"title":"Code bo API Authen","description":"Trien khai filter verify JWT token","assignee":"FixerQ","priority":2,"status":"done","created_at":"2026-07-01T10:00:00Z"}
]

class TaskCreateSchema(BaseModel):
    title:str=Field(min_length=3,max_length=100)
    description:str=Field(min_length=1)
    assignee:str=Field(min_length=1)
    priority:int=Field(ge=1,le=5)

class TaskStatusUpdateSchema(BaseModel):
    status:str

def now():
    return datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")

@app.exception_handler(HTTPException)
async def h(request:Request,exc:HTTPException):
    d=exc.detail if isinstance(exc.detail,dict) else {"message":"Lỗi!","error":str(exc.detail)}
    return JSONResponse(status_code=exc.status_code,content={"statusCode":exc.status_code,"message":d["message"],"data":None,"error":d["error"],"timestamp":now(),"path":request.url.path})

@app.exception_handler(RequestValidationError)
async def v(request:Request,exc:RequestValidationError):
    return JSONResponse(status_code=422,content={"statusCode":422,"message":"Lỗi: Dữ liệu đầu vào không hợp lệ hoặc sai định dạng quy định!","data":None,"error":"ERR-VAL-422: Validation error at Request Body fields constraint layout.","timestamp":now(),"path":request.url.path})

@app.exception_handler(Exception)
async def g(request:Request,exc:Exception):
    return JSONResponse(status_code=500,content={"statusCode":500,"message":"Lỗi hệ thống!","data":None,"error":"ERR-500: Internal Server Error.","timestamp":now(),"path":request.url.path})

@app.get("/tasks")
def get_all_tasks(status:Optional[str]=None):
    data=tasks_db if status is None else [t for t in tasks_db if t["status"]==status]
    return {"statusCode":200,"message":"Lấy danh sách công việc thành công!","data":data,"error":None,"timestamp":now(),"path":"/tasks"}

@app.post("/tasks",status_code=201)
def create_task(task_in:TaskCreateSchema):
    for t in tasks_db:
        if t["title"].lower()==task_in.title.lower():
            raise HTTPException(400,{"message":"Lỗi: Tiêu đề công việc này đã tồn tại trong nhóm!","error":"ERR-TASK-01: Task conflict: Title field duplicates an existing record."})
    task={"id":max(x["id"] for x in tasks_db)+1 if tasks_db else 1,"title":task_in.title,"description":task_in.description,"assignee":task_in.assignee,"priority":task_in.priority,"status":"todo","created_at":now()}
    tasks_db.append(task)
    return {"statusCode":201,"message":"Khởi tạo công việc mới thành công!","data":task,"error":None,"timestamp":now(),"path":"/tasks"}

@app.put("/tasks/{task_id}")
def update_task_status(task_id:int,status_in:TaskStatusUpdateSchema):
    for t in tasks_db:
        if t["id"]==task_id:
            if t["status"]=="done":
                raise HTTPException(400,{"message":"Lỗi: Công việc đã hoàn thành, không thể cập nhật!","error":"ERR-TASK-04: Completed task cannot be updated."})
            t["status"]=status_in.status
            return {"statusCode":200,"message":"Cập nhật tiến độ công việc thành công!","data":t,"error":None,"timestamp":now(),"path":f"/tasks/{task_id}"}
    raise HTTPException(404,{"message":"Lỗi: Không tìm thấy công việc!","error":"ERR-TASK-03: Task ID not found."})

def calculate_team_metrics():
    total=len(tasks_db)
    completed=sum(1 for t in tasks_db if t["status"]=="done")
    rate=0 if total==0 else round(completed/total*100,2)
    return total,completed,rate

@app.get("/tasks/analytics/dashboard")
def get_dashboard_analytics():
    total,completed,rate=calculate_team_metrics()
    return {"statusCode":200,"message":"Lấy số liệu thống kê hiệu suất nhóm thành công!","data":{"total_tasks":total,"completed_tasks":completed,"completion_rate_percentage":rate},"error":None,"timestamp":now(),"path":"/tasks/analytics/dashboard"}
