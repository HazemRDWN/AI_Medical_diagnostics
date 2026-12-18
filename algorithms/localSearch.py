import math
import random
import time

PENALTY = 1000


def randomSolution(problem, rng):
    return [rng.randint(0, 1) for _ in problem.testIds]


def chosenTests(problem, solution):
    return [test for test, bit in zip(problem.testIds, solution) if bit == 1]


def solutionCost(problem, solution):
    tests = chosenTests(problem, solution)

    state = problem.initialState()
    testCost = 0
    for test in tests:
        testCost += problem.stepCost(state, test)
        state = problem.result(state, test)
    diseasesLeft = len(state[1])

    missingPrerequisites = 0
    for test in tests:
        for prerequisite in problem.prerequisites[test]:
            if prerequisite not in tests:
                missingPrerequisites += 1

    return testCost + PENALTY * (diseasesLeft - 1) + PENALTY * missingPrerequisites


def isValid(problem, solution):
    return solutionCost(problem, solution) < PENALTY


def flipBit(solution, index):
    neighbour = solution.copy()
    neighbour[index] = 1 - neighbour[index]
    return neighbour


def allNeighbours(solution):
    return [flipBit(solution, index) for index in range(len(solution))]


def randomNeighbour(solution, rng):
    return flipBit(solution, rng.randrange(len(solution)))


def solutionToPath(problem, solution):
    tests = chosenTests(problem, solution)
    path = []
    while len(path) < len(tests):
        for test in tests:
            if test in path:
                continue
            ready = all(p in path or p not in tests for p in problem.prerequisites[test])
            if ready:
                path.append(test)
    return path


def hillClimbing(problem, seed=0, maxIterations=100):
    startTime = time.perf_counter()
    rng = random.Random(seed)

    current = randomSolution(problem, rng)
    currentCost = solutionCost(problem, current)
    costHistory = [currentCost]

    for iteration in range(maxIterations):
        bestNeighbour = None
        bestNeighbourCost = currentCost
        for neighbour in allNeighbours(current):
            neighbourCost = solutionCost(problem, neighbour)
            if neighbourCost < bestNeighbourCost:
                bestNeighbour = neighbour
                bestNeighbourCost = neighbourCost

        if bestNeighbour is None:
            break

        current = bestNeighbour
        currentCost = bestNeighbourCost
        costHistory.append(currentCost)

    return {
        "bestSolution": current,
        "bestCost": currentCost,
        "costHistory": costHistory,
        "runningTime": time.perf_counter() - startTime,
    }


def simulatedAnnealing(problem, seed=0, startTemperature=200.0, coolingRate=0.99,
                       minTemperature=0.1):
    startTime = time.perf_counter()
    rng = random.Random(seed)

    current = randomSolution(problem, rng)
    currentCost = solutionCost(problem, current)
    bestSolution, bestCost = current, currentCost
    costHistory = [bestCost]

    temperature = startTemperature
    while temperature > minTemperature:
        neighbour = randomNeighbour(current, rng)
        neighbourCost = solutionCost(problem, neighbour)
        delta = neighbourCost - currentCost

        if delta < 0 or rng.random() < math.exp(-delta / temperature):
            current, currentCost = neighbour, neighbourCost
            if currentCost < bestCost:
                bestSolution, bestCost = current, currentCost

        costHistory.append(bestCost)
        temperature *= coolingRate

    return {
        "bestSolution": bestSolution,
        "bestCost": bestCost,
        "costHistory": costHistory,
        "runningTime": time.perf_counter() - startTime,
    }


def runSeeded(algorithm, problem, seeds=range(10)):
    runs = [algorithm(problem, seed) for seed in seeds]
    costs = [run["bestCost"] for run in runs]
    bestRun = min(runs, key=lambda run: run["bestCost"])

    return {
        "runs": runs,
        "bestCost": min(costs),
        "averageCost": sum(costs) / len(costs),
        "worstCost": max(costs),
        "averageTime": sum(run["runningTime"] for run in runs) / len(runs),
        "validRuns": sum(1 for run in runs if run["bestCost"] < PENALTY),
        "bestSolution": bestRun["bestSolution"],
        "bestPath": solutionToPath(problem, bestRun["bestSolution"]),
    }