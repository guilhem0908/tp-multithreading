import subprocess
import threading
import unittest
from pathlib import Path

import numpy as np

from tp_multithreading.boss import Boss
from tp_multithreading.manager import AUTHKEY, HOST, QueueManager
from tp_multithreading.proxy import Proxy, ProxyServer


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
