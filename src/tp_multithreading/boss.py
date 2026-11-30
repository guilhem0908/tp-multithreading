import time

from tp_multithreading.manager import QueueClient
from tp_multithreading.task import Task


class Boss(QueueClient):
    def run(self, n_tasks=10, size=None):
        start = time.perf_counter()

        for i in range(n_tasks):
            task = Task(identifier=i, size=size)
            self.task_queue.put(task)
            print(f"Tâche {task.identifier} envoyée (taille {task.size})")

        results = []
        for _ in range(n_tasks):
            task = self.result_queue.get()
            results.append(task)
            print(f"Tâche {task.identifier} terminée en {task.time:.3f}s")

        total = time.perf_counter() - start
        print(f"Les {n_tasks} tâches sont terminées en {total:.3f}s")
        return results


if __name__ == "__main__":
    boss = Boss()
    boss.run()
