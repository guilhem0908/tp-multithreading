import unittest
from multiprocessing import Process

import numpy as np

from tp_multithreading.boss import Boss
from tp_multithreading.manager import AUTHKEY, HOST, QueueManager
from tp_multithreading.minion import Minion


def run_minion(port):
    Minion(port=port).run()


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


if __name__ == "__main__":
    unittest.main()
