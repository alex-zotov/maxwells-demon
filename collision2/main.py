import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import matplotlib.animation as animation
import matplotlib
matplotlib.use('Qt5Agg')

mass = 1.0


class CircleObject:
    def __init__(self, x, y, vx, vy, radius, color='blue'):
        self.x = x          # координата x
        self.y = y          # координата y
        self.vx = vx        # скорость по x
        self.vy = vy        # скорость по y
        self.radius = radius
        self.color = color

    def move(self, dt):
        """Перемещает объект за шаг времени dt"""
        self.x += self.vx * dt
        self.y += self.vy * dt

    def distance_to(self, other):
        """Расстояние до другого круга"""
        return np.sqrt((self.x - other.x)**2 + (self.y - other.y)**2)

    def overlaps(self, other):
        """Проверяет пересечение с другим кругом"""
        return self.distance_to(other) < self.radius + other.radius


def resolve_collision(c1, c2):
    # Вектор между центрами (направление нормали)
    dx = c2.x - c1.x
    dy = c2.y - c1.y
    distance = np.hypot(dx, dy)

    if distance == 0:
        return

    # Нормализованный вектор нормали
    nx = dx / distance
    ny = dy / distance

    # Относительная скорость (v2 - v1)
    dvx = c2.vx - c1.vx
    dvy = c2.vy - c1.vy

    # Проекция относительной скорости на нормаль
    dv_normal = dvx * nx + dvy * ny  # скалярное произведение

    # Если объекты расходятся (dv_normal >= 0), столкновения нет
    if dv_normal >= 0:
        return

    # Коэффициент восстановления (1 = абсолютно упругое)
    epsilon = 1.0

    # Импульс взаимодействия j
    j = -(1 + epsilon) * dv_normal / (2/mass)

    # Изменение скоростей вдоль нормали
    c1.vx += j * nx / mass
    c1.vy += j * ny / mass
    c2.vx -= j * nx / mass
    c2.vy -= j * ny / mass

    # Чтоб круги не залипали
    overlap = (c1.radius + c2.radius) - distance
    if overlap > 0:
        # Сдвигаем круги, чтобы устранить пересечение
        c1.x -= overlap * nx * 0.5
        c1.y -= overlap * ny * 0.5
        c2.x += overlap * nx * 0.5
        c2.y += overlap * ny * 0.5


def simulate(circles, dt=0.001, t_max=1, bounds=(0, 10, 0, 10)):
    """
    Симулирует движение кругов с столкновениями.
    bounds: (xmin, xmax, ymin, ymax) — границы области.
    """
    fig, ax = plt.subplots()
    ax.set_xlim(bounds[0], bounds[1])
    ax.set_ylim(bounds[0], bounds[1])
    ax.set_aspect('equal')

    patches = []
    for c in circles:
        patch = Circle((c.x, c.y), c.radius, color=c.color, alpha=0.7)
        ax.add_patch(patch)
        patches.append(patch)

    def update(frame):
        for c in circles:
            # Движение
            c.move(dt)

            # Отражение от границ
            if c.x - c.radius <= bounds[0] or c.x + c.radius >= bounds[1]:
                c.vx *= -1
            if c.y - c.radius <= bounds[2] or c.y + c.radius >= bounds[3]:
                c.vy *= -1

        # Проверка столкновений между всеми парами
        for i, c0 in enumerate(circles):
            for j in range(i + 1, len(circles)):
                if c0.overlaps(circles[j]):
                    resolve_collision(c0, circles[j])

        # Обновление позиций кругов на графике
        for i, patch in enumerate(patches):
            patch.center = (circles[i].x, circles[i].y)

        return patches

    ani = animation.FuncAnimation(fig, update, frames=int(t_max/dt),
                                  interval=10, blit=True, repeat=True)
    plt.show()


if __name__ == "__main__":
    # Создаём два круга
    circle1 = CircleObject(x=2, y=5, vx=1.5, vy=0.5,
                           radius=0.2, color='red')
    circle2 = CircleObject(x=8, y=5, vx=-1.2, vy=-0.3,
                           radius=0.2, color='green')

    circles = [circle1, circle2]

    # Запускаем симуляцию
    simulate(circles, dt=0.02, t_max=20, bounds=(0, 10, 0, 10))
