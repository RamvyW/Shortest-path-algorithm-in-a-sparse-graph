from algorithms.dijkstra import dijkstra
import argparse

graph = {
    0: [(1, 2.0), (2, 5.0)],
    1: [(2, 1.0)],
    2: [],
}  # Дефолтний граф, для перевірки на даний момент

# Ввід команди в консоль
args_list = ["dijkstra", "new"]

command_input = argparse.ArgumentParser(
    description="Найкоротші шляхи в розрідженому графі"
)
command_input.add_argument("--start", type=int, default=0, help="стартова вершина")

command_input.add_argument(
    "--algo", choices=args_list, default="dijkstra", help="який алгоритм запускати"
)

args = command_input.parse_args()

if args.algo == "dijkstra":
    dist = dijkstra(graph, args.start)
else:
    # Тут має бути новий алгоритм
    print("Новий алгоритм поки відсутній")
    exit()

print(dist)
