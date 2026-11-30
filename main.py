import pygame
import math
import time

from body import Polygon
from vector import Vector2D
from collision import collision_info, find_contact_point
from fracture import fracture_polygon, get_fragment_count, polygon_area

WIDTH = 1280
HEIGHT = 720
FPS = 60

BACKGROUND = (30, 30, 35)
TARGET_COLOR = (80, 150, 220)
PROJECTILE_COLOR = (240, 160, 60)

PROJECTILE_SPEED = 300
GRAVITY = 300

FRAGMENT_COLORS = [(80, 150, 220), (100, 180, 240), (65, 125, 195), (120, 195, 245)]

SHAPES = {
    1: ("Triangle", [(0, -120), (120, 80), (-120, 80)]),
    2: ("Rectangle", [(-120, -90), (120, -90),(120, 90), (-120, 90)]),
    3: ("Pentagon", [(0, -120), (110, -35), (70, 100),(-70, 100), (-110, -35)]),
    4: ("Hexagon", [(-100, -60), (0, -120), (100, -60),(100, 60), (0, 120), (-100, 60)]),
    5: ("Irregular Polygon", [(-110, -70), (-30, -120), (100, -80),(130, 20), (50, 110), (-100, 80)])
}


def draw_polygon(screen, polygon, color):
    vertices = [(v.x, v.y) for v in polygon.get_vertices()]
    pygame.draw.polygon(screen, color, vertices)


def create_target(shape):
    return Polygon(WIDTH / 2, HEIGHT / 2, SHAPES[shape][1], is_static=True)


def main():
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Collision-Driven 2D Polygon Fracture")
    clock = pygame.time.Clock()

    shape = 1

    target = create_target(shape)
    projectile = None
    aiming = False
    fragments = []

    running = True

    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.033)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5, pygame.K_r):
                    if event.key != pygame.K_r:
                        shape = event.key - pygame.K_0

                    target = create_target(shape)
                    projectile = None
                    aiming = False
                    fragments = []

                    print("Reset:", SHAPES[shape][0])

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if projectile is None and target is not None:
                    projectile = Polygon(event.pos[0], event.pos[1], [(-10, -7), (20, 0), (-10, 7)])
                    aiming = True

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if aiming and projectile is not None:
                    aiming = False

                    mouse = Vector2D(*event.pos)
                    direction = mouse - projectile.center

                    if direction.magnitude() > 5:
                        direction = direction.normalize()

                        projectile.angle = math.atan2(direction.y, direction.x)

                        if collision_info(projectile, target) is not None:
                            projectile = None
                        else:
                            projectile.velocity = direction * PROJECTILE_SPEED
                    else:
                        projectile = None

        if projectile is not None:
            if aiming:
                mouse = Vector2D(*pygame.mouse.get_pos())
                direction = mouse - projectile.center

                if direction.magnitude() > 0:
                    projectile.angle = math.atan2(direction.y, direction.x)

            else:
                projectile.update(dt)

                start = time.perf_counter()
                info = collision_info(projectile, target)
                sat_time = (time.perf_counter() - start) * 1000

                if info is not None:
                    normal, depth = info

                    contact = find_contact_point(projectile, target)
                    impact_direction = projectile.velocity.normalize()

                    impact = abs(projectile.velocity.dot(normal))
                    count = get_fragment_count(impact)

                    original_area = polygon_area(target.get_vertices())

                    start = time.perf_counter()

                    fragments = fracture_polygon(target, contact, impact_direction, count)

                    fracture_time = (time.perf_counter() - start) * 1000

                    if fragments:
                        fragment_area = sum(polygon_area(f.get_vertices()) for f in fragments)

                        area_error = abs(original_area - fragment_area) / original_area * 100

                        target = None

                        print("\n")
                        print("Shape:", SHAPES[shape][0])
                        print(f"Impact: {impact:.2f} px/s")
                        print(f"Fragments: {len(fragments)} / {count}")
                        print(f"SAT Time: {sat_time:.4f} ms")
                        print(f"Fracture Time: {fracture_time:.4f} ms")
                        print(f"Original Area: {original_area:.4f}")
                        print(f"Fragment Area: {fragment_area:.4f}")
                        print(f"Area Error: {area_error:.8f}%")

                    else:
                        print("\nFracture failed")
                        print(f"Fracture Time: {fracture_time:.4f} ms")

                    projectile = None

                else:
                    x, y = projectile.center.x, projectile.center.y

                    if x < -30 or x > WIDTH + 30 or y < -30 or y > HEIGHT + 30:
                        projectile = None

        for fragment in fragments:
            fragment.update(dt, GRAVITY)

        screen.fill(BACKGROUND)

        if target is not None:
            draw_polygon(screen, target, TARGET_COLOR)

        for i, fragment in enumerate(fragments):
            draw_polygon(screen, fragment, FRAGMENT_COLORS[i])

        if projectile is not None:
            draw_polygon(screen, projectile, PROJECTILE_COLOR)

            if aiming:
                pygame.draw.line(screen, PROJECTILE_COLOR, (projectile.center.x, projectile.center.y), pygame.mouse.get_pos(), 1)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
