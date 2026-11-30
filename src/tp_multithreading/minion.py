from tp_multithreading.manager import QueueClient


class Minion(QueueClient):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.task = None

    def run(self):
        while True:
            self.task = self.get_task_queue().get()
            if self.task is None:
                break
            print(
                f"Traitement de la tâche {self.task.identifier} "
                f"(taille {self.task.size})"
            )
            self.task.work()
            self.get_result_queue().put(self.task)
            print(f"Tâche {self.task.identifier} terminée en {self.task.time:.3f}s")


if __name__ == "__main__":
    minion = Minion()
    try:
        minion.run()
    except KeyboardInterrupt:
        print("Minion arrêté")
