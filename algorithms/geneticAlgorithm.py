import random
import time

from algorithms.localSearch import randomSolution, solutionCost


def selectParent(population, costs, rng):
    # Tournament: pick 3 random solutions, keep the cheapest one
    picked = rng.sample(range(len(population)), 3)
    bestIndex = picked[0]
    for index in picked:
        if costs[index] < costs[bestIndex]:
            bestIndex = index
    return population[bestIndex]


def crossover(parentOne, parentTwo, rng):
    cutPoint = rng.randint(1, len(parentOne) - 1)
    return parentOne[:cutPoint] + parentTwo[cutPoint:]


def mutate(solution, mutationRate, rng):
    child = solution.copy()
    for index in range(len(child)):
        if rng.random() < mutationRate:
            child[index] = 1 - child[index]
    return child


def geneticAlgorithm(problem, seed=0, populationSize=30, generations=60, mutationRate=0.1):
    startTime = time.perf_counter()
    rng = random.Random(seed)

    population = [randomSolution(problem, rng) for _ in range(populationSize)]
    costs = [solutionCost(problem, solution) for solution in population]

    bestCost = min(costs)
    bestSolution = population[costs.index(bestCost)]
    costHistory = [bestCost]

    for generation in range(generations):
        newPopulation = [bestSolution]

        while len(newPopulation) < populationSize:
            parentOne = selectParent(population, costs, rng)
            parentTwo = selectParent(population, costs, rng)
            child = crossover(parentOne, parentTwo, rng)
            child = mutate(child, mutationRate, rng)
            newPopulation.append(child)

        population = newPopulation
        costs = [solutionCost(problem, solution) for solution in population]

        if min(costs) < bestCost:
            bestCost = min(costs)
            bestSolution = population[costs.index(bestCost)]
        costHistory.append(bestCost)

    return {
        "bestSolution": bestSolution,
        "bestCost": bestCost,
        "costHistory": costHistory,
        "runningTime": time.perf_counter() - startTime,
    }