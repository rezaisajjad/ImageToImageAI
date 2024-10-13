from time import sleep
from tools.database import RequestDB
from tools.storage import LiaraS3
from tools.rb_queue import RabbitMQ
from tools.image import CaptionToImage
from tools.mail import Email
import tools.variables as vb

db = RequestDB(vb.DATABASE_URL)
obst = LiaraS3(
    vb.LIARA_ENDPOINT, vb.LIARA_ACCESS_KEY, vb.LIARA_SECRET_KEY, vb.LIARA_BUCKET_NAME
)
rq = RabbitMQ(vb.RABBITMQ_URL)
ci = CaptionToImage(vb.CI_KEY, vb.CI_API_URL)
mail = Email(vb.MAIL_API_TOKEN, vb.MAIL_DOMAIN)


while True:
    _reqs = db.get_requests_by_status(RequestDB.Request.Request_Status.ready)
    try:
        for i in _reqs:
            print(f"process ID: {i.ID}")
            _image = ci.query(i.ImageCaption)
            _file_name = f"{i.ID}.jpg"
            _file_bytes = _image.tobytes()
            obst.upload_file_bytes(_file_bytes,_file_name)
            _url = obst.get_url(_file_name)
            mail.send_mail(
                "admin",
                "admin",
                i.Email,
                f"image is converted {i.ID}:)",
                f"images with id: {i.ID} is converted",
                _file_bytes,
                _file_name,
            )
            i.NewImageURL = _url
            i.Status = RequestDB.Request.Request_Status.done
            db.commit()
            print(f"Done ID: {i.ID}")
    except Exception as e:
        print(e)
    sleep(10)
