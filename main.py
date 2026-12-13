from algorithms.dijkstra import dijkstra
from algorithms.bellman_ford import ford
from algorithms.path import get_path
from algorithms.new_algorithm import new_algorithm
from converters import load_graph_from_csv
from generator import generate_random_graph
import argparse
import time

default_graph = {
    0: [(1, 2.0), (2, 5.0)],
    1: [(2, 1.0)],
    2: [],
}  # Дефолтний граф, для перевірки на даний момент

# Ввід команди в консоль
args_list = ["dijkstra", "new", "bellman_ford", "all"]


def main():
    # Список аргументів
    command_input = argparse.ArgumentParser(
        description="Найкоротші шляхи в розрідженому графі"
    )
    command_input.add_argument("--start", type=int, default=0, help="стартова вершина")

    command_input.add_argument(
        "--algo", choices=args_list, default="dijkstra", help="який алгоритм запускати"
    )
    command_input.add_argument(
        "--n", type=int, default=None, help="кількість вершин випадкового графа"
    )
    command_input.add_argument(
        "--density",
        type=int,
        default=5,
        choices=[5, 10, 100],
        help="щільність, m = density*n",
    )
    command_input.add_argument(
        "--seed", type=int, default=None, help="зерно генератора, щоб граф повторювався"
    )
    command_input.add_argument(
        "--target",
        type=int,
        default=None,
        help="кінцева вершина, відстань і шлях до неї",
    )
    command_input.add_argument("--csv", default=None, help="шлях до CSV-файлу з графом")

    args = command_input.parse_args()
    if args.csv is not None:
        graph = load_graph_from_csv(args.csv)
    elif args.n is not None:
        seed = args.seed
        if seed is None:
            seed = 52
        graph = generate_random_graph(args.n, args.n * args.density, seed)
    else:
        graph = default_graph

    if args.start not in graph:
        print(f"Вершини {args.start} немає в графі")
        return
    if args.algo == "all":
        times = {}
        # Дейкстра time
        t = time.perf_counter()
        dijkstra(graph, args.start)
        times["dijkstra"] = (time.perf_counter() - t) * 1000

        # Форд
        t = time.perf_counter()
        ford(graph, args.start)
        times["bellman_ford"] = (time.perf_counter() - t) * 1000

        # Duan
        t = time.perf_counter()
        new_algorithm(graph, args.start)
        times["new"] = (time.perf_counter() - t) * 1000

        for name in times:
            print(f"{name}: {times[name]:.4f} мс")
        return

    start_time = time.perf_counter()
    if args.algo == "dijkstra":
        dist, parent = dijkstra(graph, args.start)
    elif args.algo == "bellman_ford":
        dist, parent = ford(graph, args.start)
    else:
        dist, parent = new_algorithm(graph, args.start)

    measured = time.perf_counter() - start_time
    ms = measured * 1000
    if args.target is None and len(graph) > 20:
        reachable = 0
        for v in dist:
            if dist[v] != float("inf"):
                reachable += 1
        print(
            f"Досяжно {reachable} з {len(graph)} вершин. Вкажіть --target, щоб побачити шлях"
        )
    elif args.target is None:
        print(dist)
    elif args.target not in dist:
        print(f"Вершини {args.target} немає в графі")
    else:
        path = get_path(parent, args.start, args.target)
        if path is None:
            print(f"Шляху від {args.start} до {args.target} немає")
        else:
            print(
                f"Відстань від {args.start} до {args.target}: {dist[args.target]:.2f}"
            )
            print(f"Пройдений шлях: {path}")

    print(f"Час: {ms:.4f} мс")


if __name__ == "__main__":
    main()
