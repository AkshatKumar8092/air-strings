from .types import Point


def _cross(o: Point, a: Point, b: Point) -> float:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def segments_cross(p1: Point, p2: Point, q1: Point, q2: Point) -> bool:
    """True if segment p1-p2 crosses segment q1-q2."""
    return (_cross(q1, q2, p1) * _cross(q1, q2, p2) < 0
            and _cross(p1, p2, q1) * _cross(p1, p2, q2) < 0)
