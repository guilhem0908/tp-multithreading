from tp_multithreading.manager import QueueClient


class Minion(QueueClient):
    def run(self):
        while True:
            task = self.task_queue.get()
            if task is None:
                break
            print(f"Traitement de la tâche {task.identifier} (taille {task.size})")
            task.work()
            self.result_queue.put(task)
            print(f"Tâche {task.identifier} terminée en {task.time:.3f}s")


if __name__ == "__main__":
    minion = Minion()
    try:
        minion.run()
    except KeyboardInterrupt:
        print("Minion arrêté")
