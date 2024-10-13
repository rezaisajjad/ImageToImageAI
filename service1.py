from crypt import methods
from flask import Flask, request, jsonify
from tools.database import RequestDB
from tools.storage import LiaraS3
from tools.rb_queue import RabbitMQ
from random import Random
from http import HTTPStatus as status
from tools.variables import Variables

vb = Variables()

app = Flask(__name__)
db = RequestDB(vb.DATABASE_URL)
obst = LiaraS3(
    vb.LIARA_ENDPOINT, vb.LIARA_ACCESS_KEY, vb.LIARA_SECRET_KEY, vb.LIARA_BUCKET_NAME
)
rq = RabbitMQ(vb.RABBITMQ_URL)


@app.route("/")
def read_root():
    return "Service1 is running . . ."


@app.route("/image", methods=["POST"])
def get_file():
    _email = request.form.get("email")
    _file = request.files["file"]
    if not _email or not _file:
        return "Email and file are required", status.BAD_REQUEST
    _id = Random().randint(1, 10000000)
    try:
        obst.upload_file_bytes(_file.stream, str(_id))
        rq.push(str(_id))
        db.add_request(_id, _email, RequestDB.Request.Request_Status.pending, "", "")
        return jsonify([_id, _email]), status.ACCEPTED
    except:
        db.add_request(_id, _email, RequestDB.Request.Request_Status.failure, "", "")
        return "Error occured", status.INTERNAL_SERVER_ERROR


@app.route("/status", methods=["GET", "POST"])
def get_status():
    _id = request.args.get("id")
    if not _id:
        return "ID is required", status.BAD_REQUEST
    _req = db.get_request_by_id(_id)
    if _req and _req.Status == RequestDB.Request.Request_Status.done:
        return jsonify(_req.NewImageURL), 200
    return "not done or exist", status.NOT_FOUND


if __name__ == "__main__":
    print("start:: ---------- hahahahahahahah")
    app.run(debug=False, port=443, host="0.0.0.0")

