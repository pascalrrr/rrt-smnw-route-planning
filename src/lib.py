import matplotlib.patches as ptch
import matplotlib.image as pimg
from numpy import ndarray
import math
from typing import Optional


def getOverlay(coordinateSet, type):
    (originX, originY, width, height) = coordinateSet
    lineColor = "blue"
    lineWidth = 1
    if type == "wall":
        lineColor = "red"
        lineWidth = 1.5

    return ptch.Rectangle(
        (originX, originY), width, height, fill=False, edgecolor=lineColor, lw=lineWidth
    )


class Point:
    def __init__(self, coords: tuple):
        self.x = coords[0]
        self.y = coords[1]
        # self.floor = coords[2]
        self.previousPoint: Optional["Point"] = None


class Floor:
    image: ndarray
    bounds: tuple
    wallCoords: list[list]
    hallCoords: list[list]
    objectList: list

    @staticmethod
    def _normalize_rect(rect):
        originX, originY, width, height = rect
        minX = min(originX, originX + width)
        maxX = max(originX, originX + width)
        minY = min(originY, originY + height)
        maxY = max(originY, originY + height)
        return (minX, minY, maxX, maxY)

    @staticmethod
    def _rect_vertices(rect):
        minX, minY, maxX, maxY = Floor._normalize_rect(rect)
        return [(minX, minY), (maxX, minY), (maxX, maxY), (minX, maxY)]

    @staticmethod
    def _rect_center(rect):
        minX, minY, maxX, maxY = Floor._normalize_rect(rect)
        return ((minX + maxX) / 2.0, (minY + maxY) / 2.0)

    @staticmethod
    def _contains_point(rect, x, y):
        minX, minY, maxX, maxY = Floor._normalize_rect(rect)
        return minX <= x <= maxX and minY <= y <= maxY

    def getFloor(self):
        self.objectList = []
        for originX, originY, width, height in self.wallCoords:
            vertices = [originX, originY, width, height]
            self.objectList.append((vertices, "wall"))
        for originX, originY, width, height in self.hallCoords:
            vertices = [originX, originY, width, height]
            self.objectList.append((vertices, "hall"))
        return self.objectList

    def getRoomCandidates(self):
        rooms = []
        for rect in self.wallCoords:
            vertices = self._rect_vertices(rect)
            center = self._rect_center(rect)
            rooms.append({"rect": rect, "vertices": vertices, "center": center})
        return rooms

    def isPointInHall(self, point: Point) -> bool:
        for hall in self.hallCoords:
            if self._contains_point(hall, point.x, point.y):
                return True
        return False

    def getNearestHallPoint(self, point: Point) -> Point:
        closest = None
        closestDist = None
        for hall in self.hallCoords:
            minX, minY, maxX, maxY = self._normalize_rect(hall)
            clampedX = min(max(point.x, minX), maxX)
            clampedY = min(max(point.y, minY), maxY)
            dist = math.hypot(point.x - clampedX, point.y - clampedY)
            if closestDist is None or dist < closestDist:
                closestDist = dist
                closest = Point((clampedX, clampedY))
        if closest is None:
            return Point((point.x, point.y))
        return closest

    def isSegmentInsideHall(self, a: Point, b: Point, sampleGap: float = 3.0) -> bool:
        total = math.hypot(b.x - a.x, b.y - a.y)
        if total == 0:
            return self.isPointInHall(a)

        steps = max(2, int(total / sampleGap) + 1)
        for i in range(steps + 1):
            t = i / steps
            x = a.x + (b.x - a.x) * t
            y = a.y + (b.y - a.y) * t
            if not self.isPointInHall(Point((x, y))):
                return False
        return True

    def getNearestWallCoord(self, nearPoint: Point):
        # nearestWallCoord = (0, 0)
        for originX, originY, width, height in self.wallCoords:
            rect = getOverlay((originX, originY, width, height), "wall")
            if rect.contains_point((nearPoint.x, nearPoint.y)):
                # pass
                dists = {
                    "d_left": abs(nearPoint.x - originX),
                    "d_bottom": abs(nearPoint.y - originY),
                    "d_right": abs(nearPoint.x - (originX + width)),
                    "d_top": abs(nearPoint.y - (originY + height))
                }
                # leastDist = dists["d_left"]
                leastDist = None
                for d in dists:
                    if (leastDist is None or dists[d] < leastDist):
                        leastDist = dists[d]
                return leastDist

    # def getNearestHallCoord(self, nearPoint: Point):
    #     pass


class GroundFloor(Floor):
    def __init__(self):
        self.image = pimg.imread("src/img/ground_floor.png")
        self.bounds = (0, 800)
        self.wallCoords = [
            [28, 570, 151, -165],
            [84, 368, 128, -153],
            [220, 270, 155, -60],
            [220, 330, 155, -60],
            [220, 390, 155, -60],
            [210, 500, 165, -100],
            [395, 500, 75, -120],
            [395, 360, 165, -60],
            [395, 300, 165, -100],
            [470, 500, 60, -50],
            [475, 450, 55, -30],
            [475, 410, 45, -30],
            [530, 500, 80, -45],
            [530, 450, 80, -70],
            [630, 640, 100, -75],
            [655, 510, 90, -60],
        ]
        self.hallCoords = [
            [175, 480, 35, -75],
            [210, 455, 10, -240],
            [220, 400, 155, -10],
            [375, 500, 25, -310],
            [395, 380, 235, -20],
            [610, 500, 20, -140],
            [630, 565, 25, -110],
        ]
        self.objectList = []


class FirstFloor(Floor):
    def __init__(self):
        self.image = pimg.imread("src/img/first_floor.png")
        self.bounds = (0, 1500)
        self.wallCoords = [
            [25, 1020, 250, -280],
            [120, 700, 160, -285],
            [335, 900, 285, -500],
            [650, 910, 95, -100],
            [750, 910, 90, -100],
            [840, 910, 110, -100],
            [975, 910, 50, -100],
            [650, 775, 65, -70],
            [650, 705, 65, -55],
            [650, 650, 285, -250],
            [715, 780, 50, -125],
            [770, 770, 50, -120],
            [820, 765, 55, -115],
            [875, 765, 55, -110],
            [930, 775, 95, -240],
            [1080, 1125, 120, -150],
            [1260, 1165, 140, -185],
            [1080, 960, 275, -445],
            [660, 295, 65, -65],
            [725, 295, 35, -65],
            [760, 295, 80, -65],
            [840, 295, 65, -65],
            [910, 295, 80, -65],
            [515, 300, 80, -60],
            [525, 195, 70, -65],
            [525, 130, 70, -65],
            [660, 195, 65, -65],
            [725, 195, 65, -65],
            [660, 130, 65, -65],
            [725, 130, 65, -65],
            [860, 195, 65, -65],
            [925, 195, 65, -65],
            [860, 130, 65, -65],
            [925, 130, 65, -65],
            [1055, 190, 90, -70],
            [1055, 125, 100, -60],
        ]
        self.hallCoords = [
            [285, 860, 50, -160],
            [65, 730, 220, -30],
            [620, 900, 30, -500],
            [535, 400, 585, -100],
            [650, 810, 375, -30],
            [1025, 830, 30, -295],
            [940, 535, 180, -130],
            [595, 300, 25, -265],
            [620, 60, 430, -30],
            [990, 300, 65, -100],
            [625, 230, 365, -30],
            [1025, 200, 30, -140],
            [1080, 975, 275, -15],
            [1055, 1050, 25, -275],
        ]
        self.objectList = []


class SecondFloor(Floor):
    def __init__(self):
        self.image = pimg.imread("src/img/second_floor.png")
        self.bounds = (0, 800)
        self.wallCoords = [
            [50, 885, 115, -80],
            [165, 885, 95, -80],
            [260, 885, 100, -80],
            [365, 885, 110, -80],
            [475, 885, 110, -80],
            [665, 885, 115, -90],
            [665, 760, 115, -75],
            [665, 685, 115, -75],
            [665, 575, 115, -75],
            [665, 500, 115, -75],
            [665, 390, 115, -75],
            [530, 385, 90, -80],
            [435, 385, 90, -80],
            [365, 385, 70, -65],
            [230, 385, 135, -80],
            [135, 385, 95, -75],
            [55, 385, 80, -75],
            [55, 500, 80, -75],
            [55, 580, 80, -75],
            [55, 690, 80, -75],
            [55, 765, 80, -75],
            [210, 760, 75, -70],
            [285, 760, 75, -70],
            [210, 690, 75, -70],
            [285, 690, 75, -70],
            [465, 760, 125, -70],
            [465, 690, 125, -70],
            [210, 570, 75, -70],
            [285, 570, 75, -70],
            [210, 500, 75, -70],
            [285, 500, 75, -70],
            [465, 570, 125, -70],
            [465, 500, 125, -70],
        ]
        self.hallCoords = [
            [55, 805, 605, -45],
            [55, 615, 605, -45],
            [55, 425, 605, -45],
            [135, 805, 40, -430],
            [630, 800, 35, -430],
        ]
        self.objectList = []
