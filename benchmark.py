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
import os
import time

import matplotlib
matplotlib.use('Agg')            # малюємо у файл, вікно не відкриваємо
import matplotlib.pyplot as plt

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


# у кожного алгоритму свій колір, маркер і стиль лінії на всіх графіках;
# пунктир і точки дозволяють бачити лінію, навіть коли вона лежить поверх іншої
ALG_STYLE = {
    'dijkstra': ('#257de0', 'o', '-', 'Дейкстра'),
    'bellman_ford': ('#f47230', 's', '--', 'Беллман–Форд'),
    'new': ('#00b894', '^', ':', 'Новий (Duan, 2025)'),
}
# щільності впорядковані, тому відтінки одного кольору від світлого до темного
DENSITY_COLORS = {5: '#6aabf1', 10: '#257de0', 100: '#0f4a96'}
DENSITY_MARKERS = {5: 'o', 10: 's', 100: '^'}


def setup_axes(ax, title):
    '''спільне оформлення: логарифмічні осі, підписи, світла сітка'''
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.set_xlabel('кількість вершин n')
    ax.set_ylabel('час, с (медіана)')
    ax.set_title(title)
    ax.grid(True, which='major', color='#e5e5e5', linewidth=0.8)
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)


def draw_line(ax, xs, ys, color, marker, linestyle, label):
    '''лінія з маркерами і назвою біля останньої точки'''
    ax.plot(xs, ys, color=color, marker=marker, markersize=7, linestyle=linestyle,
            linewidth=2, label=label)
    ax.annotate(label, (xs[-1], ys[-1]), xytext=(6, 0), textcoords='offset points',
                va='center', fontsize=9, color='#333333')


def save_plots(rows, folder):
    '''
    зберігає графіки у folder:
      time_density_<d>n.png  — усі алгоритми на одній щільності
      <алгоритм>_densities.png — один алгоритм на різних щільностях
    '''
    os.makedirs(folder, exist_ok=True)
    saved = []

    for d in sorted({r['density'] for r in rows}):
        fig, ax = plt.subplots(figsize=(8, 5))
        for name in ALG_STYLE:
            points = sorted((r['n'], r['time_s']) for r in rows
                            if r['algorithm'] == name and r['density'] == d)
            if not points:
                continue
            color, marker, linestyle, label = ALG_STYLE[name]
            draw_line(ax, [p[0] for p in points], [p[1] for p in points],
                      color, marker, linestyle, label)
        setup_axes(ax, f'Час роботи алгоритмів, m = {d}n')
        ax.legend(frameon=False)
        path = os.path.join(folder, f'time_density_{d}n.png')
        fig.savefig(path, dpi=150, bbox_inches='tight')
        plt.close(fig)
        saved.append(path)

    for name in ALG_STYLE:
        alg_rows = [r for r in rows if r['algorithm'] == name]
        if not alg_rows:
            continue
        fig, ax = plt.subplots(figsize=(8, 5))
        for d in sorted({r['density'] for r in alg_rows}):
            points = sorted((r['n'], r['time_s']) for r in alg_rows if r['density'] == d)
            draw_line(ax, [p[0] for p in points], [p[1] for p in points],
                      DENSITY_COLORS.get(d, '#257de0'), DENSITY_MARKERS.get(d, 'o'), '-', f'm = {d}n')
        setup_axes(ax, f'{ALG_STYLE[name][3]}: вплив щільності')
        ax.legend(frameon=False)
        path = os.path.join(folder, f'{name}_densities.png')
        fig.savefig(path, dpi=150, bbox_inches='tight')
        plt.close(fig)
        saved.append(path)

    return saved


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
    parser.add_argument('--plots', type=str, default='plots',
                        help='папка, куди зберегти графіки PNG (порожній рядок "" — не малювати)')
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

    if args.plots and rows:
        for path in save_plots(rows, args.plots):
            print(f'Графік збережено: {path}')


if __name__ == '__main__':
    main()
