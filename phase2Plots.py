import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from problem import DiagnosticProblem
from algorithms.bfs import bfs
from algorithms.dfs import dfs
from algorithms.ids import ids
from algorithms.ucs import ucs
from algorithms.informed_search import greedy, astar
from algorithms.localSearch import hillClimbing, simulatedAnnealing, runSeeded
from algorithms.geneticAlgorithm import geneticAlgorithm
from algorithms.minimax import minimax, alphaBeta

patientCases = ["Common Cold", "Bronchitis", "Asthma", "Allergies", "COVID-19"]


def plotConvergence(problem):
    hillResult = hillClimbing(problem, seed=0)
    annealingResult = simulatedAnnealing(problem, seed=0)
    geneticResult = geneticAlgorithm(problem, seed=0)

    figure, axes = plt.subplots(1, 3, figsize=(15, 4))

    axes[0].plot(hillResult["costHistory"])
    axes[0].set_title("Hill Climbing")
    axes[0].set_xlabel("Iteration")

    axes[1].plot(annealingResult["costHistory"])
    axes[1].set_title("Simulated Annealing")
    axes[1].set_xlabel("Iteration")

    axes[2].plot(geneticResult["costHistory"])
    axes[2].set_title("Genetic Algorithm")
    axes[2].set_xlabel("Generation")

    for ax in axes:
        ax.set_ylabel("Best cost so far")
        ax.set_yscale("log")   

    figure.tight_layout()
    figure.savefig("figures/convergence.png")
    plt.close(figure)


def plotSummary():
    names = ["BFS", "DFS", "UCS", "IDS", "Greedy", "A*", "Hill Climbing", "Simulated Annealing", "Genetic Algorithm"]
    totalCost = {name: 0 for name in names}
    totalTime = {name: 0 for name in names}

    for case in patientCases:
        problem = DiagnosticProblem(case)

        for name, algorithm in [("BFS", bfs), ("DFS", dfs), ("UCS", ucs), ("IDS", ids)]:
            result = algorithm(problem)
            totalCost[name] += result["total_cost"]
            totalTime[name] += result["time"]

        for name, algorithm in [("Greedy", greedy), ("A*", astar)]:
            result = algorithm(problem)
            totalCost[name] += result["pathCost"]
            totalTime[name] += result["runningTime"]

        for name, algorithm in [("Hill Climbing", hillClimbing), ("Simulated Annealing", simulatedAnnealing),
                                ("Genetic Algorithm", geneticAlgorithm)]:
            result = runSeeded(algorithm, problem)
            totalCost[name] += result["bestCost"]
            totalTime[name] += result["averageTime"]

    averageCost = [totalCost[name] / len(patientCases) for name in names]
    averageTimeMs = [totalTime[name] / len(patientCases) * 1000 for name in names]

    print("\nAlgorithm             Avg cost   Avg time (ms)")
    for name, cost, timeMs in zip(names, averageCost, averageTimeMs):
        print(f"{name:20}  {cost:8.1f}   {timeMs:10.2f}")

    figure, axes = plt.subplots(1, 2, figsize=(15, 5))

    axes[0].bar(names, averageCost)
    axes[0].set_title("Average solution cost")
    axes[0].set_ylabel("Cost")

    axes[1].bar(names, averageTimeMs)
    axes[1].set_title("Average running time")
    axes[1].set_ylabel("Time (ms)")
    axes[1].set_yscale("log")

    for ax in axes:
        ax.tick_params(axis="x", rotation=45)

    figure.tight_layout()
    figure.savefig("figures/summary.png")
    plt.close(figure)

# Minimax and alpha-beta
def printMinimax():
    problem = DiagnosticProblem("Bronchitis")
    print("\nMinimax (worst case over all patients):")
    for name, algorithm in [("Minimax", minimax), ("Alpha-beta", alphaBeta)]:
        result = algorithm(problem)
        print(f"{name:12} worst-case cost = {result['worstCaseCost']}   first test = {result['firstTest']}"
              f"   nodes visited = {result['nodesVisited']}   time = {result['runningTime']:.2f} s")

if __name__ == "__main__":
    plotConvergence(DiagnosticProblem("Bronchitis"))
    plotSummary()
    print("\nSaved figures/convergence.png and figures/summary.png")
    printMinimax()