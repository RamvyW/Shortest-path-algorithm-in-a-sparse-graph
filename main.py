from algorithms.dijkstra import dijkstra
from algorithms.bellman_ford import ford
import argparse
import time

graph = {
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
        help="кінцева вершина, показати лише відстань до неї",
    )

    args = command_input.parse_args()
    if args.algo == "all":
        times = {}
        # Дейкстра time
        t = time.perf_counter()
        dijkstra(graph, args.start)
        times["dijkstra"] = time.perf_counter() - t

        # Форд
        t = time.perf_counter()
        ford(graph, args.start)
        times["bellman_ford"] = time.perf_counter() - t

        # Duan
        # results
        for name in times:
            print(f"Алгоритм: {name},\nЧас:{times[name]}\n---")
        return
    start_time = time.perf_counter()
    if args.algo == "dijkstra":
        dist = dijkstra(graph, args.start)
    elif args.algo == "bellman_ford":
        dist = ford(graph, args.start)
    else:
        # Тут має бути новий алгоритм
        print("Новий алгоритм поки відсутній")
        return

    measured = time.perf_counter() - start_time
    if args.target is None:
        print(dist)
    elif args.target not in dist:
        print(f"Вершини {args.target} немає в графі")
    else:
        print(f"Відстань від {args.start} до {args.target}: {dist[args.target]}")

    print(f"Час: {measured} c")


if __name__ == "__main__":
    main()
