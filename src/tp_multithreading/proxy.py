import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from tp_multithreading.manager import AUTHKEY, HOST, PORT, QueueClient
from tp_multithreading.task import Task

PROXY_HOST = "127.0.0.1"
PROXY_PORT = 8000


class ProxyServer(ThreadingHTTPServer):
    def __init__(
        self,
        server_address,
        RequestHandlerClass,
        queue_host=HOST,
        queue_port=PORT,
        authkey=AUTHKEY,
    ):
        self.client = QueueClient(host=queue_host, port=queue_port, authkey=authkey)
        super().__init__(server_address, RequestHandlerClass)


class Proxy(BaseHTTPRequestHandler):
    def do_GET(self):
        task = self.server.client.task_queue.get()
        body = b"null" if task is None else task.to_json().encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        payload = self.rfile.read(length).decode("utf-8")
        task = Task.from_json(payload)
        self.server.client.result_queue.put(task)
        body = json.dumps({"status": "ok"}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run(
    host=PROXY_HOST,
    port=PROXY_PORT,
    queue_host=HOST,
    queue_port=PORT,
    authkey=AUTHKEY,
):
    server = ProxyServer(
        (host, port),
        Proxy,
        queue_host=queue_host,
        queue_port=queue_port,
        authkey=authkey,
    )
    print(f"Proxy HTTP démarré sur http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Proxy arrêté")
    finally:
        server.server_close()


if __name__ == "__main__":
    run()
