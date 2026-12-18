import heapq
import math
import re
import time
from collections import deque
from pathlib import Path
from typing import Any, Callable, Hashable


Heuristic = Callable[[Any, Hashable], float]


def heuristicOne(problem: Any, state: Hashable) -> float:
    """Return a lower bound equal to the cheapest available next action."""
    if problem.goalTest(state):
        return 0.0

    actionCosts = [_stepCost(problem, state, action) for action in problem.actions(state)]
    return min(actionCosts, default=0.0)


def heuristicTwo(problem: Any, state: Hashable) -> float:
    """Return the zero lower bound."""
    return 0.0


def greedy(problem: Any, heuristic: Heuristic = heuristicOne) -> dict[str, Any]:
    return _informedSearch(problem, heuristic, usePathCost=False)


def astar(problem: Any, heuristic: Heuristic = heuristicOne) -> dict[str, Any]:
    return _informedSearch(problem, heuristic, usePathCost=True)


def _informedSearch(
    problem: Any,
    heuristic: Heuristic,
    usePathCost: bool,
) -> dict[str, Any]:
    startTime = time.perf_counter()
    initialState = problem.initialState()
    _ensureHashable(initialState)

    tieBreaker = 0
    initialHeuristic = _heuristicValue(heuristic, problem, initialState)
    frontier = [(initialHeuristic, tieBreaker, 0, initialState, [], [initialState])]
    bestCosts = {initialState: 0}
    generatedStates = [initialState]
    generatedStateSet = {initialState}
    searchEdges = []
    exploredStates = []
    exploredStateSet = set()
    maxFrontierSize = 1
    goalState = None
    solutionPath = None
    solutionPathStates = []

    while frontier:
        _, _, queuedCost, state, queuedPath, queuedPathStates = heapq.heappop(frontier)
        if queuedCost != bestCosts.get(state):
            continue

        if state in exploredStateSet:
            continue

        if problem.goalTest(state):
            goalState = state
            solutionPath = queuedPath
            solutionPathStates = queuedPathStates
            break

        exploredStateSet.add(state)
        exploredStates.append(state)

        for action in problem.actions(state):
            nextState = problem.result(state, action)
            _ensureHashable(nextState)
            stepCost = _stepCost(problem, state, action)
            nextCost = queuedCost + stepCost
            searchEdges.append(
                {"source": state, "action": action, "target": nextState}
            )

            if nextState not in generatedStateSet:
                generatedStateSet.add(nextState)
                generatedStates.append(nextState)

            if nextCost >= bestCosts.get(nextState, math.inf):
                continue

            bestCosts[nextState] = nextCost
            tieBreaker += 1

            nextHeuristic = _heuristicValue(heuristic, problem, nextState)
            priority = nextCost + nextHeuristic if usePathCost else nextHeuristic
            heapq.heappush(
                frontier,
                (
                    priority,
                    tieBreaker,
                    nextCost,
                    nextState,
                    queuedPath + [action],
                    queuedPathStates + [nextState],
                ),
            )
            maxFrontierSize = max(maxFrontierSize, len(frontier))

            if nextState in exploredStateSet:
                exploredStateSet.remove(nextState)

    path = None
    pathStates = []
    pathEdges = []
    pathCost = None

    if goalState is not None:
        pathCost = queuedCost
        path = solutionPath
        pathStates = solutionPathStates
        for previousState, action, nextState in zip(
            pathStates,
            path,
            pathStates[1:],
        ):
            pathEdges.append(
                {"source": previousState, "action": action, "target": nextState}
            )

    return {
        "pathCost": pathCost,
        "nodesGenerated": len(searchEdges) + 1,
        "nodesExpanded": len(exploredStates),
        "maxFrontierSize": maxFrontierSize,
        "runningTime": time.perf_counter() - startTime,
        "path": path,
        "pathStates": pathStates,
        "exploredStates": exploredStates,
        "searchGraph": {
            "initialState": initialState,
            "nodes": generatedStates,
            "edges": searchEdges,
        },
        "pathGraph": {
            "initialState": initialState,
            "nodes": pathStates or [initialState],
            "edges": pathEdges,
        },
    }


def _stepCost(problem: Any, state: Hashable, action: Any) -> float:
    stepCost = problem.stepCost(state, action)
    if not isinstance(stepCost, (int, float)) or not math.isfinite(stepCost):
        raise ValueError(f"Action costs must be finite numbers; received {stepCost!r}.")
    if stepCost < 0:
        raise ValueError(f"Action costs must be non-negative; received {stepCost!r}.")
    return float(stepCost)


def _heuristicValue(
    heuristic: Heuristic,
    problem: Any,
    state: Hashable,
) -> float:
    heuristicValue = heuristic(problem, state)
    if (
        not isinstance(heuristicValue, (int, float))
        or not math.isfinite(heuristicValue)
        or heuristicValue < 0
    ):
        raise ValueError(
            "Heuristics must return finite non-negative numbers; "
            f"received {heuristicValue!r}."
        )
    return float(heuristicValue)


def _ensureHashable(state: Any) -> None:
    try:
        hash(state)
    except TypeError as error:
        raise TypeError("Search states must be hashable.") from error


def plotSearchGraphs(
    searchResult: dict[str, Any],
    algorithmName: str,
    outputDirectory: str | Path = "graphs",
) -> tuple[Path, Path]:
    outputPath = Path(outputDirectory)
    outputPath.mkdir(parents=True, exist_ok=True)
    safeName = re.sub(r"[^A-Za-z0-9_-]+", "_", algorithmName).strip("_").lower()
    safeName = safeName or "search"

    graphPath = outputPath / f"{safeName}_explored_states.png"
    pathPath = outputPath / f"{safeName}_path.png"
    _plotGraph(
        searchResult["searchGraph"],
        searchResult["exploredStates"],
        searchResult["pathStates"],
        graphPath,
        f"{algorithmName}: explored states",
    )
    _plotGraph(
        searchResult["pathGraph"],
        searchResult["exploredStates"],
        searchResult["pathStates"],
        pathPath,
        f"{algorithmName}: solution path",
    )
    return graphPath, pathPath


def _plotGraph(
    graph: dict[str, Any],
    exploredStates: list[Hashable],
    pathStates: list[Hashable],
    outputPath: Path,
    title: str,
) -> None:
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection

    nodes = graph["nodes"]
    edges = graph["edges"]
    positions = _graphPositions(graph["initialState"], nodes, edges)
    pathStateSet = set(pathStates)
    exploredStateSet = set(exploredStates)
    lineSegments = [
        (positions[edge["source"]], positions[edge["target"]])
        for edge in edges
        if edge["source"] != edge["target"]
    ]

    figureHeight = min(18, max(5, len(nodes) / 18))
    figure, axes = plt.subplots(figsize=(12, figureHeight))
    axes.add_collection(
        LineCollection(lineSegments, colors="#9ca3af", linewidths=0.8, alpha=0.6)
    )

    for node in nodes:
        position = positions[node]
        if node in pathStateSet:
            color = "#16a34a"
        elif node in exploredStateSet:
            color = "#2563eb"
        else:
            color = "#f59e0b"
        axes.scatter(position[0], position[1], color=color, s=70, zorder=2)

    if len(nodes) <= 60:
        for node in nodes:
            axes.annotate(
                str(node),
                positions[node],
                xytext=(4, 5),
                textcoords="offset points",
                fontsize=7,
            )

    if len(pathStates) > 1:
        pathSegments = [
            (positions[source], positions[target])
            for source, target in zip(pathStates, pathStates[1:])
        ]
        axes.add_collection(
            LineCollection(pathSegments, colors="#16a34a", linewidths=2.5, zorder=1)
        )

    axes.autoscale()
    axes.set_title(title)
    axes.set_xlabel("Search depth")
    axes.set_axis_off()
    figure.tight_layout()
    figure.savefig(outputPath, dpi=160)
    plt.close(figure)


def _graphPositions(
    initialState: Hashable,
    nodes: list[Hashable],
    edges: list[dict[str, Any]],
) -> dict[Hashable, tuple[float, float]]:
    adjacency = {node: [] for node in nodes}
    for edge in edges:
        source = edge["source"]
        target = edge["target"]
        if target != source and target in adjacency[source]:
            continue
        if target != source:
            adjacency[source].append(target)

    depthByState = {initialState: 0}
    pendingStates = deque([initialState])
    while pendingStates:
        state = pendingStates.popleft()
        for nextState in adjacency[state]:
            if nextState not in depthByState:
                depthByState[nextState] = depthByState[state] + 1
                pendingStates.append(nextState)

    nodesByDepth = {}
    for nodeIndex, state in enumerate(nodes):
        depth = depthByState.get(state, 0)
        nodesByDepth.setdefault(depth, []).append((nodeIndex, state))

    positions = {}
    for depth, statesAtDepth in nodesByDepth.items():
        count = len(statesAtDepth)
        for rank, (_, state) in enumerate(statesAtDepth):
            positions[state] = (
                float(depth),
                (count - 1) / 2 - rank,
            )
    return positions
