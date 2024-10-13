from fastapi import FastAPI, Form, Response, status, UploadFile
from pydantic import EmailStr
from random import Random
from tools.database import RequestDB
from tools.storage import LiaraS3
from tools.rb_queue import RabbitMQ
from tools.variables import Variables
from a2wsgi import ASGIMiddleware

vb = Variables()

app = FastAPI()

db = RequestDB(vb.DATABASE_URL)
obst = LiaraS3(
    vb.LIARA_ENDPOINT, vb.LIARA_ACCESS_KEY, vb.LIARA_SECRET_KEY, vb.LIARA_BUCKET_NAME
)
rq = RabbitMQ(vb.RABBITMQ_URL)


@app.get("/")
def read_root():
    return "Service1 is running . . ."


@app.post("/image", status_code=status.HTTP_201_CREATED)
def get_file(
    response: Response, email: EmailStr = Form(...), file: UploadFile = Form(...)
):
    _id = Random().randint(1, 10000000)
    _id = str(_id)
    try:
        obst.upload_file_bytes(file.file, _id)
        rq.push(_id)
        db.add_request(_id, email, RequestDB.Request.Request_Status.pending, "", "")
        return {"ID": _id, "Email": email}
    except:
        db.add_request(_id, email, RequestDB.Request.Request_Status.failure, "", "")
        response.status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
        return 'error !!!'


@app.post("/status", status_code=status.HTTP_200_OK)
def get_status(response: Response, id: int = Form(...)):
    _req = db.get_request_by_id(id)
    if _req and _req.Status == RequestDB.Request.Request_Status.done:
        return {"URL": _req.NewImageURL}
    response.status_code = status.HTTP_404_NOT_FOUND
    return 'id is invalid ofr not Ready'


print("Here is Called 1 . . .")

app = ASGIMiddleware(app)

# def wrapper(*arg, **arg_list):
#     print("Here is Called 2 . . .")
#     print(len(arg))
#     print(len(arg_list))
#     raise Exception('sajjad called it')
#     #return FastAPI.__call__(app, scope, receive, send)
