from vector import Vector2D

def project_vertices(vertices, axis):
    min_proj = float('inf')
    max_proj = float('-inf')

    for vertex in vertices:
        proj = vertex.dot(axis)

        if proj < min_proj:
            min_proj = proj

        if proj > max_proj:
            max_proj = proj

    return min_proj, max_proj


def collision_info(polygon_1, polygon_2):
    ver1 = polygon_1.get_vertices()
    ver2 = polygon_2.get_vertices()
    min_depth = float('inf')
    normal = None

    for ver in [ver1, ver2]:
        for i in range(len(ver)):
            va = ver[i]
            vb = ver[(i + 1) % len(ver)]
            edge = vb - va

            if edge.magnitude() == 0:
                continue

            axis = Vector2D(-edge.y, edge.x).normalize()
            min_a, max_a = project_vertices(ver1, axis)
            min_b, max_b = project_vertices(ver2, axis)

            if min_a >= max_b or min_b >= max_a:
                return None
            
            depth1 = max_a - min_b
            depth2 = max_b - min_a

            if depth1 <= depth2:
                depth = depth1
                collision_axis = axis
            else:
                depth = depth2
                collision_axis = axis * -1

            if depth < min_depth:
                min_depth = depth
                normal = collision_axis

    return normal, min_depth


def point_to_segment(point, a, b):
    ab = b - a
    ap = point - a
    length_squared = ab.dot(ab)

    if length_squared == 0:
        return a, (a - point).magnitude()

    d = ap.dot(ab) / length_squared

    if d <= 0:
        contact_point = a
    elif d >= 1:
        contact_point = b
    else:
        contact_point = a + ab * d

    distance = (contact_point - point).magnitude()

    return contact_point, distance


def find_contact_point(projectile, target):
    direction = projectile.velocity.normalize()
    tip = max(projectile.get_vertices(), key=lambda v: v.dot(direction))
    vertices = target.get_vertices()
    min_distance = float('inf')
    contact_point = None

    for i in range(len(vertices)):
        va = vertices[i]
        vb = vertices[(i + 1) % len(vertices)]

        cp, distance = point_to_segment(tip, va, vb)

        if distance < min_distance:
            min_distance = distance
            contact_point = cp

    return contact_point
