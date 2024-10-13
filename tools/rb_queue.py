import pika


class RabbitMQ(object):
    def __init__(self, rmq_url: str) -> None:
        self.RABBITMQ_URL = rmq_url
        self.queue_name = "reqID"
        self._init_channel()
        self._init_queue(self.queue_name)
        
    def _init_channel(self):
        params = pika.URLParameters(self.RABBITMQ_URL)
        self.connection = pika.BlockingConnection(params)
        self.channel = self.connection.channel()

    def _init_queue(self, name):
        self.channel.queue_declare(queue=name)

    def push(self, item, queue_name: str = None):
        if queue_name is None:
            queue_name = self.queue_name
        self.channel.basic_publish(exchange="", routing_key=queue_name, body=str(item))

    def pop(self, handler, queue_name: str = None):
        if queue_name is None:
            queue_name = self.queue_name
        self.channel.basic_consume(
            queue=queue_name, on_message_callback=handler, auto_ack=True
        )
        self.channel.start_consuming()
