from multiprocessing.managers import BaseManager
from queue import Queue

HOST = "127.0.0.1"
PORT = 50000
AUTHKEY = b"secret"


class QueueManager(BaseManager):
    task_queue = Queue()
    result_queue = Queue()


def get_task_queue():
    return QueueManager.task_queue


def get_result_queue():
    return QueueManager.result_queue


QueueManager.register("get_task_queue", callable=get_task_queue)
QueueManager.register("get_result_queue", callable=get_result_queue)


class QueueClient:
    def __init__(self, host=HOST, port=PORT, authkey=AUTHKEY):
        self.manager = QueueManager(address=(host, port), authkey=authkey)
        self.manager.connect()
        self.task_queue = self.manager.get_task_queue()
        self.result_queue = self.manager.get_result_queue()

    def get_task_queue(self):
        return self.task_queue

    def get_result_queue(self):
        return self.result_queue


def main() -> None:
    manager = QueueManager(address=(HOST, PORT), authkey=AUTHKEY)
    server = manager.get_server()
    print(f"QueueManager démarré sur {HOST}:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("QueueManager arrêté")


if __name__ == "__main__":
    main()
