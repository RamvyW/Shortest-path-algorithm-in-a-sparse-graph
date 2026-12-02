# Найкоротші шляхи в розрідженому графі

Навчальний проєкт команди з дискретної математики. Шукаємо найкоротші шляхи від однієї вершини до всіх інших в орієнтованому графі з невід'ємними вагами і порівнюємо три алгоритми:

- Дейкстра з бінарною купою, O((n + m) log n);
- Беллман-Форд, O(n · m);
- новий алгоритм зі статті Duan et al. (2025) "Breaking the Sorting Barrier for Directed Single-Source Shortest Paths" ([arXiv:2504.17033](https://arxiv.org/abs/2504.17033)), O(m log^(2/3) n).

Хочемо перевірити, чи новий алгоритм справді обганяє Дейкстру на розріджених графах, де ребер приблизно 5n, 10n або 100n.
cd ~/Documents/Comp_Project/Shortest-path-algorithm-in-a-sparse-graph
git switch main
git pull
git switch -c docs-readme
## Хто що робить

| Тема | Хто | Issue |
|---|---|---|
| A. Запуск з консолі (argparse), збирання проєкту | Олег | #3 |
| B. Граф, конвертери, генерація графів | Лада | #4 |
| C. Алгоритм Дейкстри | Аня | #5 |
| D. Алгоритм Беллмана-Форда, вимірювання часу | Андрій | #6 |
| E. Новий алгоритм (Duan et al., 2025) | Женя | #7 |

## Структура

```
main.py                      запуск з консолі (argparse)
graph.py                     граф як список суміжності
converters.py                CSV -> граф, NetworkX -> граф
generator.py                 генерація випадкових графів
algorithms/
    dijkstra.py              алгоритм Дейкстри
    bellman_ford.py          алгоритм Беллмана-Форда
    new_algorithm.py         новий алгоритм
tests/                       перевірки, що алгоритми дають однакові відповіді
docs/                        опис тем і звіти
PLAN.md                      план робіт до 10.12
requirements.txt             потрібні бібліотеки
```

## Правила

Граф зберігаємо тільки списком суміжності: для кожної вершини список пар `(сусід, вага)`. NetworkX беремо лише для генерації випадкових графів. Самі алгоритми пошуку шляхів пишемо власноруч, без готових бібліотечних функцій.

## Встановлення

Потрібен Python 3.10 або новіший.

```
git clone https://github.com/RamvyW/Shortest-path-algorithm-in-a-sparse-graph.git
cd Shortest-path-algorithm-in-a-sparse-graph
pip install -r requirements.txt
```

## Запуск

`main.py` ще пишеться, тож параметри можуть змінитися. Планується так:

```
python main.py --input data/graph.csv --algorithm dijkstra --source A
python main.py --help
```

`--algorithm` приймає `dijkstra`, `bellman_ford` або `new`.

## Як ми працюємо з репозиторієм

Кожна задача робиться в окремій гілці. У `main` код потрапляє тільки через pull request, і його перед злиттям має переглянути хтось інший з команди. Задачі і виконавці записані в [Issues](https://github.com/RamvyW/Shortest-path-algorithm-in-a-sparse-graph/issues).

## Стан

Зараз проміжний етап. Структура репозиторію готова, пишемо перші версії алгоритмів і читання графа з файлу. Що робимо далі до фінальної здачі 10.12, описано в [PLAN.md](PLAN.md).
