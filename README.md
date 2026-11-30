# tp-multithreading

Ce repo regroupe les 4 TP de multithreading et calcul distribué en Python et C++ (KUSR9AC3).
Le principe de base est de résoudre des systèmes linéaires Ax = b avec des travailleurs en parallèle qui récupèrent des tâches dans une file partagée.

## TP1 : la classe Task

Le fichier src/tp_multithreading/task.py définit la classe Task qui génère une matrice aléatoire A, un vecteur b et résout Ax = b avec numpy.linalg.solve dans work().
Le test associé est dans tests/test_task.py.

## TP2 : QueueManager, Boss et Minion

On utilise multiprocessing.managers.BaseManager dans src/tp_multithreading/manager.py pour partager deux queues (task_queue et result_queue) entre plusieurs processus.
Le Boss crée des Task, les envoie dans task_queue, puis attend les résultats dans result_queue en vérifiant que Ax = b est bien respecté.
Les Minion prennent les tâches une par une, exécutent task.work() et remettent l'objet résolu dans result_queue.

Pour tester en local il faut ouvrir plusieurs terminaux à la racine du projet.

Terminal 1 pour le manager :

    uv run python -m tp_multithreading.manager

Terminal 2 et 3 pour deux minions Python :

    uv run python -m tp_multithreading.minion

Terminal 4 pour le boss (ou directement Boss().run(6, 1500) pour fixer le nombre et la taille) :

    uv run python -m tp_multithreading.boss

Sur 6 tâches de taille 1500 avec 2 minions en parallèle, chaque tâche met entre 1.703s et 2.880s et le tout se termine en 7.190s (au lieu d'environ 12.6s si tout était fait à la suite).

![Résultats TP2](images/tp2_results.png)

## TP3 : sérialisation JSON et proxy HTTP

Pour pouvoir communiquer avec un programme dans un autre langage que Python, la classe Task a maintenant to_json(), from_json() et __eq__().
Le fichier src/tp_multithreading/proxy.py lance un serveur HTTP stdlib sur le port 8000 relié au QueueManager : un GET récupère une tâche en JSON dans task_queue et un POST renvoie le résultat JSON dans result_queue.

Pour lancer le proxy :

    uv run python -m tp_multithreading.proxy

## TP4 : minion C++ avec Eigen

Le fichier src/low_level.cpp implémente le même calcul en C++ avec Eigen (partialPivLu), nlohmann_json et cpr pour parler au proxy HTTP.

Pour compiler le binaire C++ :

    cmake -B build -S . -DCMAKE_BUILD_TYPE=Release
    cmake --build build --parallel

Ensuite on lance dans 4 terminaux le manager, le proxy, le minion C++ et le boss :

    uv run python -m tp_multithreading.manager
    uv run python -m tp_multithreading.proxy
    ./build/low_level
    uv run python -m tp_multithreading.boss

Sur Windows l'exécutable s'appelle ./build/low_level.exe.

En relançant les mêmes 6 tâches de taille 1500 sur un minion C++, le calcul pur dans Eigen prend entre 0.086s et 0.105s par tâche, soit environ 20 fois plus vite que NumPy en Python.
Par contre le temps total mesuré par le boss est de 17.881s parce que convertir et envoyer des matrices 1500x1500 en JSON sur HTTP prend beaucoup plus de temps que le calcul lui-même.

![Résultats TP4](images/tp4_results.gif)

## Tests et CI

Pour lancer toute la suite de tests (TP1 à TP4) :

    uv run python -m unittest -v

Le test tests/test_low_level.py est ignoré automatiquement si le binaire C++ n'est pas compilé, ce qui permet à la CI GitHub de tester Python 3.10 à 3.15 d'un côté et de compiler puis tester le C++ dans un job séparé.
