# tp-multithreading

Ce repo regroupe les 4 TP de multithreading et calcul distribué en Python et C++ (KUSR9AC3).
Le principe de base est de résoudre des systèmes linéaires Ax = b avec des travailleurs en parallèle qui récupèrent des tâches dans une file partagée.

## TP1 : la classe Task

Le fichier src/tp_multithreading/task.py définit la classe Task qui génère une matrice aléatoire A, un vecteur b et résout Ax = b avec numpy.linalg.solve dans work().
Le test associé est dans src/tp_multithreading/test_task.py.

## TP2 : QueueManager, Boss et Minion

On utilise multiprocessing.managers.BaseManager dans src/tp_multithreading/__init__.py pour partager deux queues (task_queue et result_queue) entre plusieurs processus.
Le Boss crée des Task, les envoie dans task_queue, puis attend les résultats dans result_queue en vérifiant que Ax = b est bien respecté.
Les Minion prennent les tâches une par une, exécutent task.work() et remettent l'objet résolu dans result_queue.

Pour tester en local il faut ouvrir plusieurs terminaux à la racine du projet.

Terminal 1 pour le manager :

    uv run tp-multithreading

Terminal 2 et 3 pour deux minions Python :

    uv run python -m tp_multithreading.minion

Terminal 4 pour le boss :

    uv run python -m tp_multithreading.boss

Sur les 10 tâches de taille aléatoire (entre 492 et 2867) avec 2 minions en parallèle, le tout se termine en 11.235s au lieu d'environ 20.2s en cumulé, et on voit que les tâches ne reviennent pas dans l'ordre.

![Résultats TP2](images/tp2_results.png)

## TP3 : sérialisation JSON et proxy HTTP

Pour pouvoir communiquer avec un programme dans un autre langage que Python, la classe Task a maintenant to_json(), from_json() et __eq__().
Le fichier src/tp_multithreading/proxy.py lance un serveur HTTP stdlib sur le port 8000 relié au QueueManager : un GET récupère une tâche en JSON dans task_queue et un POST renvoie le résultat JSON dans result_queue.

Pour lancer le proxy :

    uv run python -m tp_multithreading.proxy

## TP4 : minion C++ avec Eigen

Le fichier low_level.cpp implémente Task en C++ (constructeur par taille, constructeur depuis JSON, solveur Eigen partialPivLu) et utilise nlohmann_json et cpr pour parler au proxy HTTP.

Pour compiler le binaire C++ :

    cmake -B build -S . -DCMAKE_BUILD_TYPE=Release
    cmake --build build --parallel

Ensuite on lance dans 4 terminaux le manager, le proxy, le minion C++ et le boss :

    uv run tp-multithreading
    uv run python -m tp_multithreading.proxy
    ./build/low_level
    uv run python -m tp_multithreading.boss

Sur Windows l'exécutable s'appelle ./build/low_level.exe.

Sur 10 tâches de taille aléatoire (entre 358 et 2545) avec un minion C++, le calcul pur dans Eigen prend entre 0.031s et 0.339s par tâche (1.600s au total pour les 10 calculs), alors que le temps total mesuré par le boss est de 47.092s parce que convertir et envoyer ces matrices en JSON sur HTTP prend beaucoup plus de temps que le calcul lui-même.

En comparant les solveurs Eigen sur une matrice de taille 1500 (avec OpenMP activé) : partialPivLu met 0.102s (erreur 1.49e-12), householderQr 0.246s, colPivHouseholderQr 0.404s et fullPivLu 1.222s, donc partialPivLu est le meilleur compromis vitesse/précision pour des matrices inversibles.
En faisant varier OMP_NUM_THREADS sur partialPivLu (taille 1500), on passe de 0.117s avec 1 thread à 0.079s (2 threads), 0.055s (4 threads) et 0.049s (8 threads), puis 0.070s avec les 24 threads par défaut à cause de la contention ; en solo sur la même matrice, numpy.linalg.solve (OpenBLAS) met 0.037s alors qu'avec plusieurs minions en parallèle en TP2 la contention entre processus le ralentit.

![Résultats TP4](images/tp4_results.gif)

## Tests et CI

Pour lancer toute la suite de tests (TP1 à TP4) :

    uv run python -m unittest tp_multithreading.test_task -v

Le test TestLowLevel dans src/tp_multithreading/test_task.py est ignoré automatiquement si le binaire C++ n'est pas compilé, ce qui permet à la CI GitHub de tester Python 3.10 à 3.15 d'un côté et de compiler puis tester le C++ dans un job séparé.
