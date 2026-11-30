# tp-multithreading

Ce repo contient le code pour les TP de multithreading / multiprocessing en Python (KUSR9AC3).
Le but c'est de paralléliser la résolution de systèmes linéaires Ax = b avec numpy en utilisant multiprocessing.managers.BaseManager.
On a un QueueManager qui héberge deux queues (task_queue et result_queue), un Boss qui génère des Task et les met dans task_queue puis attend les résultats, et des Minion qui récupèrent les tâches, font le calcul avec task.work() et renvoient le résultat dans result_queue.

Pour lancer le projet, il faut ouvrir plusieurs terminaux à la racine du dossier.

Dans un premier terminal on lance le manager :

    uv run python -m tp_multithreading.manager

Dans un ou plusieurs autres terminaux on lance des minions :

    uv run python -m tp_multithreading.minion

Et dans un dernier terminal on lance le boss :

    uv run python -m tp_multithreading.boss

Pour lancer les tests :

    uv run python -m unittest

Ce qu'on obtient quand on lance 2 minions en parallèle et un boss qui envoie 4 tâches :

    Tâche 0 envoyée (taille 470)
    Tâche 1 envoyée (taille 2055)
    Tâche 2 envoyée (taille 1318)
    Tâche 3 envoyée (taille 795)
    Tâche 0 terminée en 0.088s
    Tâche 2 terminée en 2.427s
    Tâche 3 terminée en 0.092s
    Tâche 1 terminée en 2.520s
    Les 4 tâches sont terminées en 2.882s

On voit que les tâches ne reviennent pas dans l'ordre (la 2 et la 3 finissent avant la 1) et que le temps total (2.88s) est bien inférieur à la somme des temps de chaque tâche (environ 5.1s), donc les minions travaillent bien en parallèle.
Les tests unitaires (test_task et test_queue) passent aussi en local et sur la CI GitHub de Python 3.10 à 3.15.
