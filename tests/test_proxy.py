import json
import threading
import unittest
import urllib.request

import numpy as np

from tp_multithreading.manager import AUTHKEY, HOST, QueueClient, QueueManager
from tp_multithreading.proxy import Proxy, ProxyServer
from tp_multithreading.task import Task


class TestProxy(unittest.TestCase):
    def test_proxy_roundtrip(self):
        manager = QueueManager(address=(HOST, 0), authkey=AUTHKEY)
        manager.start()
        queue_port = manager.address[1]
        httpd = ProxyServer(
            (HOST, 0),
            Proxy,
            queue_host=HOST,
            queue_port=queue_port,
            authkey=AUTHKEY,
        )
        proxy_port = httpd.server_address[1]
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        try:
            client = QueueClient(host=HOST, port=queue_port, authkey=AUTHKEY)
            client.task_queue.put(Task(identifier=0, size=50))

            url = f"http://{HOST}:{proxy_port}"
            with urllib.request.urlopen(url, timeout=5) as resp:
                task = Task.from_json(resp.read().decode("utf-8"))

            task.work()
            req = urllib.request.Request(
                url,
                data=task.to_json().encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                status = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(status, {"status": "ok"})

            result = client.result_queue.get(timeout=5)
            np.testing.assert_allclose(result.a @ result.x, result.b)
        finally:
            httpd.shutdown()
            httpd.server_close()
            manager.shutdown()


if __name__ == "__main__":
    unittest.main()
