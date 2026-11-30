import unittest

import numpy as np

from tp_multithreading.task import Task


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



if __name__ == "__main__":
    unittest.main()
