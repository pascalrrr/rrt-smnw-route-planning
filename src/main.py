import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import math
import numpy as np
import src.lib as graphlib

TREE_DRAW_PAUSE = 0.0007
PATH_DRAW_PAUSE = 0.02
FINAL_PATH_COLOR = "#00E5FF"



class RandomTree:
    def __init__(self, initialPoint, endPoint, bounds, stepSize=20.0, maxIterations=8000):
        self.startpoint = graphlib.Point(initialPoint)
        self.endpoint = graphlib.Point(endPoint)
        self.vertices = [self.startpoint]
        self.bounds = bounds
        self.stepSize = stepSize
        self.maxIterations = maxIterations

    def getRandomPoint(self, floor: graphlib.Floor):
        if np.random.random() < 0.2:
            return self.endpoint

        for _ in range(100):
            candidate = graphlib.Point(
                (
                    np.random.uniform(self.bounds[0], self.bounds[1]),
                    np.random.uniform(self.bounds[0], self.bounds[1]),
                )
            )
            if floor.isPointInHall(candidate):
                return candidate

        return floor.getNearestHallPoint(self.endpoint)

    def getNearestPoint(self, prevPoint: graphlib.Point) -> graphlib.Point:
        return min(
            self.vertices,
            key=lambda p: math.hypot(p.x - prevPoint.x, p.y - prevPoint.y),
        )

    def getNewPoint(self, randPoint, nearPoint):
        distance = min(
            self.stepSize,
            math.hypot(randPoint.x - nearPoint.x, randPoint.y - nearPoint.y),
        )
        rads = math.atan2(randPoint.y - nearPoint.y, randPoint.x - nearPoint.x)

        newPoint = graphlib.Point(
            (
                nearPoint.x + distance * math.cos(rads),
                nearPoint.y + distance * math.sin(rads),
            )
        )
        newPoint.previousPoint = nearPoint

        return newPoint

    def getPathRoute(self, endPoint: graphlib.Point):
        pathRoute = []
        currentPoint = endPoint
        while currentPoint is not None:
            pathRoute.append((currentPoint.x, currentPoint.y))
            currentPoint = currentPoint.previousPoint
        pathRoute.reverse()
        return pathRoute

    def optimizePath(self, floor: graphlib.Floor, rawPath, attempts=200):
        if len(rawPath) < 3:
            return rawPath

        optimized = rawPath[:]
        for _ in range(attempts):
            if len(optimized) < 3:
                break

            i = np.random.randint(0, len(optimized) - 2)
            j = np.random.randint(i + 2, len(optimized))
            a = graphlib.Point(optimized[i])
            b = graphlib.Point(optimized[j])

            if floor.isSegmentInsideHall(a, b):
                optimized = optimized[: i + 1] + optimized[j:]

        return optimized

    def planPath(self, floor: graphlib.Floor):
        for _ in range(self.maxIterations):
            randomPoint = self.getRandomPoint(floor)
            nearestPoint = self.getNearestPoint(randomPoint)
            newPoint = self.getNewPoint(randomPoint, nearestPoint)

            if not floor.isSegmentInsideHall(nearestPoint, newPoint):
                continue

            self.vertices.append(newPoint)
            distanceToEnd = math.hypot(
                self.endpoint.x - newPoint.x, self.endpoint.y - newPoint.y
            )

            if distanceToEnd <= self.stepSize and floor.isSegmentInsideHall(
                newPoint, self.endpoint
            ):
                self.endpoint.previousPoint = newPoint
                rawPath = self.getPathRoute(self.endpoint)
                return self.optimizePath(floor, rawPath)

        return [(0, 0)]


def computePathLength(path: list[tuple[float, float]]) -> float:
    if len(path) < 2:
        return 0.0

    total = 0.0
    for i in range(len(path) - 1):
        x1, y1 = path[i]
        x2, y2 = path[i + 1]
        total += math.hypot(x2 - x1, y2 - y1)
    return total


def animateFloorRoute(currentFloor: graphlib.Floor, floorLabel: str):
    rooms = currentFloor.getRoomCandidates()
    if len(rooms) < 2:
        raise ValueError("Need at least two room candidates to plan a route.")

    startRoom, endRoom = np.random.choice(rooms, size=2, replace=False)

    startCenter = graphlib.Point(startRoom["center"])
    endCenter = graphlib.Point(endRoom["center"])
    startAnchor = currentFloor.getNearestHallPoint(startCenter)
    endAnchor = currentFloor.getNearestHallPoint(endCenter)

    rrtInstance = RandomTree(
        (startAnchor.x, startAnchor.y),
        (endAnchor.x, endAnchor.y),
        currentFloor.bounds,
    )
    plannedPath = rrtInstance.planPath(currentFloor)

    roomToHallPath = [
        (startCenter.x, startCenter.y),
        (startAnchor.x, startAnchor.y),
    ]
    hallToRoomPath = [
        (endAnchor.x, endAnchor.y),
        (endCenter.x, endCenter.y),
    ]

    fullPath = roomToHallPath
    if len(plannedPath) > 1 and plannedPath[0] != (0, 0):
        fullPath += plannedPath[1:]
    fullPath += hallToRoomPath
    fullPathLength = computePathLength(fullPath)
    hasRrtPath = len(plannedPath) > 1 and plannedPath[0] != (0, 0)

    _, axes = plt.subplots()
    for coordinateSet, overlayType in currentFloor.getFloor():
        axes.add_patch(graphlib.getOverlay(coordinateSet, overlayType))
    plt.imshow(currentFloor.image)
    plt.plot(startCenter.x, startCenter.y, "rs")
    plt.plot(endCenter.x, endCenter.y, "gs")
    plt.plot(startAnchor.x, startAnchor.y, "yo")
    plt.plot(endAnchor.x, endAnchor.y, "yo")
    plt.title(floorLabel)
    plt.axis("equal")
    axes.text(
        0.02,
        0.98,
        f"Path length: {fullPathLength:.1f}",
        transform=axes.transAxes,
        verticalalignment="top",
        bbox={"facecolor": "white", "alpha": 0.8, "edgecolor": "black"},
    )

    legendHandles = [
        Line2D([0], [0], marker="s", color="w", markerfacecolor="r", markersize=8, label="Start room"),
        Line2D([0], [0], marker="s", color="w", markerfacecolor="g", markersize=8, label="End room"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="y", markeredgecolor="k", markersize=7, label="Hall anchors"),
        Line2D([0], [0], color="g", lw=1.0, label="RRT tree"),
        Line2D([0], [0], color=FINAL_PATH_COLOR, lw=3.0, label="Optimized route"),
    ]
    axes.legend(handles=legendHandles, loc="lower right", framealpha=0.85)

    # animate tree growth
    for point in rrtInstance.vertices:
        if point.previousPoint:
            plt.plot(
                [point.previousPoint.x, point.x],
                [point.previousPoint.y, point.y],
                "-g",
                linewidth=0.7,
            )
            plt.pause(TREE_DRAW_PAUSE)

    # animate final route
    if len(fullPath) > 1:
        routeLine, = axes.plot([], [], color=FINAL_PATH_COLOR, linewidth=3)
        routeXs = []
        routeYs = []
        for x, y in fullPath:
            routeXs.append(x)
            routeYs.append(y)
            routeLine.set_data(routeXs, routeYs)
            plt.plot(x, y, "ko", markersize=2)
            plt.pause(PATH_DRAW_PAUSE)

    if not hasRrtPath:
        axes.text(
            0.02,
            0.91,
            "No path found within max iterations.",
            transform=axes.transAxes,
            verticalalignment="top",
            bbox={"facecolor": "white", "alpha": 0.8, "edgecolor": "black"},
        )


def main():
    floorRuns = [
        (graphlib.GroundFloor(), "Ground Floor"),
        (graphlib.FirstFloor(), "First Floor"),
        (graphlib.SecondFloor(), "Second Floor"),
    ]

    for floor, label in floorRuns:
        animateFloorRoute(floor, label)

    plt.show()


if __name__ == "__main__":
    main()
