from sqlalchemy import create_engine, Column, Integer, String, Enum
from sqlalchemy.orm import sessionmaker, declarative_base
import enum


class RequestDB(object):
    class Request(declarative_base()):
        class Request_Status(enum.Enum):
            pending = 0
            failure = 1
            ready = 2
            done = 3

        __tablename__ = "Request"
        ID = Column(Integer, primary_key=True)
        Email = Column(String(250), nullable=False)
        Status = Column(Enum(Request_Status), nullable=False)
        ImageCaption = Column(String(250), nullable=False)
        NewImageURL = Column(String(250), nullable=False)

    def __init__(self, database_url: str) -> None:
        self.DATABASE_URL = database_url
        self._init_engine()
        self._init_tables()
        self._init_session()

    def _init_engine(self):
        self.engine = create_engine(self.DATABASE_URL)

    def _init_tables(self):
        self.Request.metadata.create_all(self.engine)

    def _init_session(self):
        Session = sessionmaker(bind=self.engine)
        self.session = Session()

    def _restablish_connection(self):
        if not self.session.is_active:
            self._init_session()

    def add_request(self, id, email, status, imageCaption, newImageURL):
        self._restablish_connection()
        student = self.Request(
            ID=id,
            Email=email,
            Status=status,
            ImageCaption=imageCaption,
            NewImageURL=newImageURL,
        )
        self.session.add(student)
        self.session.commit()

    def get_requests_by_status(self, status: Request.Request_Status):
        self._restablish_connection()
        return self.session.query(self.Request).filter_by(Status=status).all()

    def get_request_by_id(self, request_id: int):
        self._restablish_connection()
        return self.session.query(self.Request).filter_by(ID=request_id).first()

    def get_requests(self) -> list[Request]:
        self._restablish_connection()
        students = self.session.query(self.Request).all()
        return students

    def update_request(self, request):
        self._restablish_connection()
        self.add_request(request)

    def commit(self):
        self.session.commit()
