from body import Polygon
from vector import Vector2D

MIN_AREA = 1
SEPARATION_SPEED = 80
IMPACT_SPEED = 100
ROTATION_SPEED = 2.0

WEAK_IMPACT = 150
STRONG_IMPACT = 250
MIN_AREA_RATIO = 0.08

def get_fragment_count(impact):
    if impact < WEAK_IMPACT:
        return 2
    elif impact < STRONG_IMPACT:
        return 3
    else:
        return 4


def polygon_area(vertices):
    area = 0

    for i in range(len(vertices)):
        a = vertices[i]
        b = vertices[(i + 1) % len(vertices)]

        area += a.cross(b)

    return abs(area) / 2


def split_polygon(vertices, point, direction):
    positive = []
    negative = []
    normal = Vector2D(-direction.y, direction.x).normalize()

    for i in range(len(vertices)):
        a = vertices[i]
        b = vertices[(i + 1) % len(vertices)]
        da = (a - point).dot(normal)
        db = (b - point).dot(normal)

        if abs(da) < 1e-8:
            da = 0

        if abs(db) < 1e-8:
            db = 0

        if da >= 0:
            positive.append(a)

        if da <= 0:
            negative.append(a)

        if da * db < 0:
            t = da / (da - db)
            intersection = a + (b - a) * t

            positive.append(intersection)
            negative.append(intersection)

    return positive, negative


def valid_split(positive, negative, min_area):
    return (
        len(positive) >= 3
        and len(negative) >= 3
        and polygon_area(positive) >= min_area
        and polygon_area(negative) >= min_area
    )


def get_center(vertices):
    return Vector2D(
        sum(v.x for v in vertices) / len(vertices),
        sum(v.y for v in vertices) / len(vertices)
    )


def create_fragment(vertices, target_center, direction):
    center = get_center(vertices)
    fragment = Polygon(center.x, center.y, vertices)
    outward = (center - target_center).normalize()
    fragment.velocity = (direction * IMPACT_SPEED + outward * SEPARATION_SPEED)
    side = direction.cross(outward)
    fragment.angular_velocity = side * ROTATION_SPEED

    return fragment


def fracture_polygon(target, contact_point, direction, count):
    vertices = target.get_vertices()
    original_area = polygon_area(vertices)
    positive, negative = split_polygon(vertices, contact_point, direction)

    if not valid_split(positive, negative, MIN_AREA):
        point = contact_point + (target.center - contact_point) * 0.1

        positive, negative = split_polygon(vertices, point, direction)

    if not valid_split(positive, negative, MIN_AREA):
        return []

    parts = [positive, negative]
    parts.sort(key=polygon_area, reverse=True)
    pieces = parts.copy()

    for part in parts:
        if len(pieces) >= count:
            break

        center = get_center(part)
        point = contact_point + (center - contact_point) * 0.7
        side = direction.cross(center - contact_point)
        angle = 45 if side >= 0 else -45
        new_direction = direction.rotate(angle, in_radians=False)
        a, b = split_polygon(part, point, new_direction)

        if valid_split(a, b, original_area * MIN_AREA_RATIO):
            index = pieces.index(part)
            pieces[index:index + 1] = [a, b]

    fragments = []

    for part in pieces:
        fragments.append(create_fragment(part, target.center, direction))

    return fragments
