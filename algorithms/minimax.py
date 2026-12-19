import math
import time
def possibleResults(problem, possibleDiseases, test):
    groups = {}
    for disease in possibleDiseases:
        result = problem.resultsTable.at[disease, test]
        groups.setdefault(result, set()).add(disease)
    return [frozenset(groups[result]) for result in sorted(groups)]


def usefulTests(problem, testsDone, possibleDiseases):
    tests = []
    for test in problem.testIds:
        if test in testsDone:
            continue
        if not all(p in testsDone for p in problem.prerequisites[test]):
            continue
        splitsDiseases = len(possibleResults(problem, possibleDiseases, test)) > 1
        neededLater = any(test in problem.prerequisites[other]
                          for other in problem.testIds if other not in testsDone)
        if splitsDiseases or neededLater:
            tests.append(test)
    return tests


# Plain minimax
def minimax(problem):
    startTime = time.perf_counter()
    nodesVisited = 0

    def doctorTurn(testsDone, possibleDiseases, costSoFar):
        nonlocal nodesVisited
        nodesVisited += 1
        if len(possibleDiseases) == 1:
            return costSoFar, None
        bestValue, bestTest = math.inf, None
        for test in usefulTests(problem, testsDone, possibleDiseases):
            value = natureTurn(testsDone, possibleDiseases, test, costSoFar)
            if value < bestValue:
                bestValue, bestTest = value, test
        return bestValue, bestTest

    def natureTurn(testsDone, possibleDiseases, test, costSoFar):
        nonlocal nodesVisited
        nodesVisited += 1
        newCost = costSoFar + problem.step_costs[test]
        worstValue = -math.inf
        for group in possibleResults(problem, possibleDiseases, test):
            value, _ = doctorTurn(testsDone | {test}, group, newCost)
            worstValue = max(worstValue, value)
        return worstValue

    worstCaseCost, firstTest = doctorTurn(frozenset(), frozenset(problem.diseases), 0)
    return {
        "worstCaseCost": worstCaseCost,
        "firstTest": firstTest,
        "nodesVisited": nodesVisited,
        "runningTime": time.perf_counter() - startTime,
    }


# Minimax with alpha-beta pruning
def alphaBeta(problem):
    startTime = time.perf_counter()
    nodesVisited = 0

    def doctorTurn(testsDone, possibleDiseases, costSoFar, alpha, beta):
        nonlocal nodesVisited
        nodesVisited += 1
        if len(possibleDiseases) == 1:
            return costSoFar, None
        bestValue, bestTest = math.inf, None
        for test in usefulTests(problem, testsDone, possibleDiseases):
            value = natureTurn(testsDone, possibleDiseases, test, costSoFar, alpha, beta)
            if value < bestValue:
                bestValue, bestTest = value, test
            beta = min(beta, bestValue)
            if beta <= alpha:
                break
        return bestValue, bestTest

    def natureTurn(testsDone, possibleDiseases, test, costSoFar, alpha, beta):
        nonlocal nodesVisited
        nodesVisited += 1
        newCost = costSoFar + problem.step_costs[test]
        worstValue = -math.inf
        for group in possibleResults(problem, possibleDiseases, test):
            value, _ = doctorTurn(testsDone | {test}, group, newCost, alpha, beta)
            worstValue = max(worstValue, value)
            alpha = max(alpha, worstValue)
            if beta <= alpha:
                break
        return worstValue

    worstCaseCost, firstTest = doctorTurn(frozenset(), frozenset(problem.diseases), 0,
                                          -math.inf, math.inf)
    return {
        "worstCaseCost": worstCaseCost,
        "firstTest": firstTest,
        "nodesVisited": nodesVisited,
        "runningTime": time.perf_counter() - startTime,
    }