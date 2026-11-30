import json
import subprocess
import threading
import unittest
import urllib.request
from multiprocessing import Process
from pathlib import Path

import numpy as np

from tp_multithreading import AUTHKEY, HOST, QueueClient, QueueManager
from tp_multithreading.boss import Boss
from tp_multithreading.minion import Minion
from tp_multithreading.proxy import Proxy, ProxyServer
from tp_multithreading.task import Task


def run_minion(port):
    Minion(port=port).run()


def find_binary():
    for path in (
        Path("build/low_level"),
        Path("build/low_level.exe"),
        Path("build/Release/low_level.exe"),
    ):
        if path.is_file():
            return path
    return None


BINARY = find_binary()


class TestTask(unittest.TestCase):
    def test_task(self):
        t = Task()
        t.work()
        np.testing.assert_allclose(t.a @ t.x, t.b, atol=1e-8)

    def test_json(self):
        a = Task()
        txt = a.to_json()
        b = Task.from_json(txt)
        self.assertEqual(a, b)
        self.assertIsNot(a, b)

        c = Task(identifier=1, size=50)
        c.work()
        d = Task.from_json(c.to_json())
        self.assertEqual(c, d)
        self.assertEqual(d.time, c.time)


class TestQueue(unittest.TestCase):
    def test_boss_and_minion(self):
        manager = QueueManager(address=(HOST, 0), authkey=AUTHKEY)
        manager.start()
        port = manager.address[1]
        minion = Process(target=run_minion, args=(port,))
        minion.start()
        try:
            boss = Boss(port=port)
            results = boss.run(n_tasks=3, size=50)
            boss.task_queue.put(None)
            minion.join(timeout=10)
            self.assertEqual(len(results), 3)
            for task in results:
                np.testing.assert_allclose(task.a @ task.x, task.b)
        finally:
            if minion.is_alive():
                minion.terminate()
                minion.join()
            manager.shutdown()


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


class TestLowLevel(unittest.TestCase):
    @unittest.skipUnless(BINARY is not None, "Binaire C++ low_level non compilé")
    def test_cpp_minion(self):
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
        proc = subprocess.Popen([str(BINARY), f"http://{HOST}:{proxy_port}"])
        try:
            boss = Boss(port=queue_port)
            results = boss.run(n_tasks=3, size=100)
            boss.task_queue.put(None)
            proc.wait(timeout=10)
            self.assertEqual(proc.returncode, 0)
            self.assertEqual(len(results), 3)
            for task in results:
                np.testing.assert_allclose(task.a @ task.x, task.b)
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait()
            httpd.shutdown()
            httpd.server_close()
            manager.shutdown()


if __name__ == "__main__":
    unittest.main()
