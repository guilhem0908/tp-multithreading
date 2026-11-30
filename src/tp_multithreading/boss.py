import time

import numpy as np

from tp_multithreading.manager import QueueClient
from tp_multithreading.task import Task


class Boss(QueueClient):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.tasks = []

    def run(self, n_tasks=10, size=None):
        start = time.perf_counter()
        self.tasks = [Task(identifier=i, size=size) for i in range(n_tasks)]

        for task in self.tasks:
            self.get_task_queue().put(task)
            print(f"Tâche {task.identifier} envoyée (taille {task.size})")

        results = []
        for _ in range(n_tasks):
            task = self.get_result_queue().get()
            np.testing.assert_allclose(task.a @ task.x, task.b, atol=1e-8)
            results.append(task)
            print(f"Tâche {task.identifier} terminée en {task.time:.3f}s")

        total = time.perf_counter() - start
        print(f"Les {n_tasks} tâches sont terminées en {total:.3f}s")
        return results


if __name__ == "__main__":
    boss = Boss()
    boss.run()
