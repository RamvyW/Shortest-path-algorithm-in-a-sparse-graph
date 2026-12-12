# Вимірювання часу алгоритмів — Андрій, Issue #6
'''
Порівнює час роботи алгоритмів на випадкових розріджених графах.

Приклади запуску:
    python benchmark.py
    python benchmark.py --n 1000 5000 10000 --density 5 10 100 --repeats 5 --seed 42
    python benchmark.py --algo dijkstra bellman_ford --csv results.csv
'''
import argparse
import csv
import random
import statistics
import time

from algorithms.dijkstra import dijkstra
from algorithms.bellman_ford import ford


try:
    from algorithms.new_algorithm import new_algorithm
except ImportError:              # новий алгоритм ще не написаний
    new_algorithm = None

try:
    from generator import generate_graph
except ImportError:              # generator.py ще порожній, беремо запасний генератор нижче
    generate_graph = None


def fallback_generate_graph(n: int, density: int = 5, seed=None,
                            max_w: float = 100.0) -> dict[int, list[tuple[int, float]]]:
    '''
    Запасний генератор, поки generator.py порожній.
    Орієнтований граф, n вершин, m = density * n ребер, ваги дійсні з [0, max_w).
    Прихований ланцюжок від вершини 0 гарантує, що з 0 досяжні всі вершини.
    Тимчасовий: потрібен лише для тестів, видалити, коли Лада допише generator.py.
    '''
    rnd = random.Random(seed)
    m = min(density * n, n * (n - 1))
    graph = {v: [] for v in range(n)}
    used = set()

    order = list(range(1, n))
    rnd.shuffle(order)
    prev = 0
    for v in order:
        graph[prev].append((v, rnd.uniform(0, max_w)))
        used.add((prev, v))
        prev = v

    while len(used) < m:
        u = rnd.randrange(n)
        v = rnd.randrange(n)
        if u != v and (u, v) not in used:
            graph[u].append((v, rnd.uniform(0, max_w)))
            used.add((u, v))
    return graph


def dist(result):
    '''алгоритми повертають або лише відстані, або (відстані, parent); для перевірки
    правильності нам потрібні лише відстані, тому шлях з результату відкидаємо'''
    if isinstance(result, tuple):
        return result[0]
    else:
        return result


def measure(func, graf, start, n):
    '''запускає func n разів з вершини start у графі graf, записує час кожного запуску
    і повертає медіану часу та словник відстаней'''
    times = []
    result = None
    for _ in range(n):
        current_t = time.perf_counter()
        result = func(graf, start)
        times.append(time.perf_counter() - current_t)
    return statistics.median(times), dist(result)


def make_graph(n: int, density: int, seed=None):
    '''бере генератор Лади, якщо він уже є, інакше запасний'''
    if generate_graph is not None:
        return generate_graph(n, density, seed)
    return fallback_generate_graph(n, density, seed)


def get_algs() -> dict:
    '''створює словник «назва → функція», щоб викликати алгоритми за назвою без if-ів;
    новий алгоритм додається, лише якщо він уже написаний'''
    algs = {'dijkstra': dijkstra, 'bellman_ford': ford}
    if new_algorithm is not None:
        algs['new'] = new_algorithm
    return algs


def compare(a, b, eps: float = 1e-9) -> bool:
    '''перевіряє, чи однакові відстані в двох словниках: спершу чи збігаються вершини (ключі),
    потім чи відрізняються відстані не більше ніж на похибку eps'''
    if a.keys() != b.keys():
        return False
    for v in a:
        if a[v] == b[v]:
            continue
        if abs(a[v] - b[v]) > eps:
            return False
    return True


def main():
    '''головна функція: приймає аргументи з консолі, генерує графи, заміряє час алгоритмів
    і перевіряє, що їхні відповіді збігаються'''
    algs = get_algs()
    parser = argparse.ArgumentParser(description='Вимірювання часу алгоритмів найкоротших шляхів')
    parser.add_argument('--n', type=int, nargs='+', default=[100, 1000, 5000],
                        help='кількості вершин випадкових графів')
    parser.add_argument('--density', type=int, nargs='+', default=[5, 10, 100],
                        choices=[5, 10, 100], help='щільності, m = density * n')
    parser.add_argument('--algo', nargs='+', default=list(algs),
                        choices=list(algs), help='які алгоритми порівнювати')
    parser.add_argument('--repeats', type=int, default=5,
                        help='скільки разів запускати кожен алгоритм на одному графі')
    parser.add_argument('--seed', type=int, default=42, help='зерно генератора, щоб графи повторювались')
    parser.add_argument('--start', type=int, default=0, help='стартова вершина')
    parser.add_argument('--bf-limit', type=int, default=5000,
                        help='Беллмана-Форда запускати лише при n не більше цього (він O(n*m))')
    parser.add_argument('--csv', type=str, default=None, help='зберегти результати в CSV-файл')
    args = parser.parse_args()

    rows = []
    print(f'{"алгоритм":>13} {"n":>8} {"щільн.":>7} {"m":>9} {"медіана, с":>12}')
    for density in args.density:
        for n in args.n:
            graf = make_graph(n, density, args.seed)
            m = sum(len(adj) for adj in graf.values())
            reference = None

            for name in args.algo:
                if name == 'bellman_ford' and n > args.bf_limit:
                    print(f'{name:>13} {n:>8} {density:>6}n {m:>9} {"пропущено":>12}')
                    continue

                t, distances = measure(algs[name], graf, args.start, args.repeats)
                print(f'{name:>13} {n:>8} {density:>6}n {m:>9} {t:>12.5f}')
                rows.append({'algorithm': name, 'n': n, 'density': density, 'm': m, 'time_s': t})

                # відповіді всіх алгоритмів мають збігатися
                if reference is None:
                    reference = (name, distances)
                elif not compare(reference[1], distances):
                    print(f'  УВАГА: {name} дав інші відстані, ніж {reference[0]}')

    if args.csv:
        with open(args.csv, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['algorithm', 'n', 'density', 'm', 'time_s'])
            writer.writeheader()
            writer.writerows(rows)
        print(f'Результати збережено у {args.csv}')


if __name__ == '__main__':
    main()
