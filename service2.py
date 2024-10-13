from threading import Thread
from fastapi import FastAPI
from tools.database import RequestDB
from tools.storage import LiaraS3
from tools.rb_queue import RabbitMQ
from tools.image import ImageCaptioning
import requests
from tools.variables import Variables as vb
from a2wsgi import ASGIMiddleware

db = RequestDB(vb.DATABASE_URL)
obst = LiaraS3(
    vb.LIARA_ENDPOINT, vb.LIARA_ACCESS_KEY, vb.LIARA_SECRET_KEY, vb.LIARA_BUCKET_NAME
)
rq = RabbitMQ(vb.RABBITMQ_URL)
ic = ImageCaptioning(vb.IC_KEY, vb.IC_API_URL)


def handler(ch, method, properties, body):
    _id = body.decode()
    print(f"Received ID: {_id}")
    _caption = ic.query(requests.get(obst.get_url(_id)).content)
    _data = db.get_request_by_id(_id)
    _data.ImageCaption = _caption
    _data.Status = RequestDB.Request.Request_Status.ready
    db.commit()
    obst.delete_file(_id)
    print(f"Done ID: {_id}")


Thread(target=rq.pop, args=[handler]).start()

print('here')


app = FastAPI()


@app.get("/")
def read_root():
    return "Service2 is running . . ."


app = ASGIMiddleware(app)
