from random import randint

import pygame

# --- Параметры экрана ---
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480

# Размер клетки и количество клеток по ширине/высоте
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Векторы направления движения
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвета для объектов игры
BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)

# Скорость игры (чем больше число — тем быстрее змейка)
SPEED = 20

# Создаём окно игры
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pygame.display.set_caption('Змейка')
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс для объектов игрового поля."""

    def __init__(self, position=(0, 0), body_color=BOARD_BACKGROUND_COLOR):
        """Инициализация базового объекта."""
        self.position = position
        self.body_color = body_color

    def draw(self):
        """Абстрактный метод отрисовки."""
        pass


class Apple(GameObject):
    """Яблоко на игровом поле."""

    def __init__(self):
        """Создаёт яблоко и задаёт случайную позицию."""
        super().__init__(body_color=APPLE_COLOR)
        self.randomize_position()

    def randomize_position(self):
        """Устанавливает случайные координаты яблока в пределах поля."""
        # Каждая позиция — это координата клетки, умноженная на размер клетки
        x = randint(0, GRID_WIDTH - 1) * GRID_SIZE
        y = randint(0, GRID_HEIGHT - 1) * GRID_SIZE
        self.position = (x, y)

    def draw(self):
        """Отрисовывает яблоко как квадрат с рамкой."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Класс змейки с логикой движения, роста и отрисовки."""

    def __init__(self):
        """Создаёт змейку длиной 1 в центре игрового поля."""
        super().__init__(body_color=SNAKE_COLOR)
        self.length = 1

        # Центрируем змейку на поле
        center_x = SCREEN_WIDTH // 2 // GRID_SIZE * GRID_SIZE
        center_y = SCREEN_HEIGHT // 2 // GRID_SIZE * GRID_SIZE

        # Список всех сегментов (голова — первый)
        self.positions = [(center_x, center_y)]

        # Текущее направление и следующее, выбранное игроком
        self.direction = RIGHT
        self.next_direction = None

        # Последний сегмент, который нужно стереть при движении
        self.last = None

    def get_head_position(self):
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def update_direction(self):
        """Применяет направление, которое выбрал игрок."""
        # Не меняем направление мгновенно, чтобы избежать резких разворотов
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """
        Двигает змейку:
        создаёт новую голову в нужном направлении
        и удаляет последний сегмент, если змейка не выросла.
        """
        head_x, head_y = self.get_head_position()
        dir_x, dir_y = self.direction

        # Рассчитываем новую позицию головы
        new_x = (head_x + dir_x * GRID_SIZE) % SCREEN_WIDTH
        new_y = (head_y + dir_y * GRID_SIZE) % SCREEN_HEIGHT
        new_head = (new_x, new_y)

        # Добавляем голову в начало списка
        self.positions.insert(0, new_head)

        # Если длина змейки не увеличилась — удаляем хвост
        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None
            

    def draw(self):
        """Отрисовывает змейку и стирает хвост, если нужно."""
        for segment in self.positions:
            rect = pygame.Rect(segment, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

        # Стираем хвост, который змейка оставила позади
        if self.last:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)

    def reset(self):
        """Возвращает змейку в начальное состояние."""
        self.length = 1
        center_x = SCREEN_WIDTH // 2 // GRID_SIZE * GRID_SIZE
        center_y = SCREEN_HEIGHT // 2 // GRID_SIZE * GRID_SIZE
        self.positions = [(center_x, center_y)]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def self_collision(self):
        """Проверяет, врезалась ли змейка сама в себя."""
        return self.get_head_position() in self.positions[1:]


def handle_keys(snake):
    """Обрабатывает ввод игрока и меняет направление движения."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        # Управление стрелками. Нельзя сделать разворот на 180° за один ход.
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and snake.direction != DOWN:
                snake.next_direction = UP
            elif event.key == pygame.K_DOWN and snake.direction != UP:
                snake.next_direction = DOWN
            elif event.key == pygame.K_LEFT and snake.direction != RIGHT:
                snake.next_direction = LEFT
            elif event.key == pygame.K_RIGHT and snake.direction != LEFT:
                snake.next_direction = RIGHT


def main():
    """Основной игровой цикл."""
    pygame.init()

    snake = Snake()
    apple = Apple()

    # Заливаем фон перед началом игры
    screen.fill(BOARD_BACKGROUND_COLOR)

    while True:
        clock.tick(SPEED)

        handle_keys(snake)
        snake.update_direction()
        snake.move()

        # Если змейка съела яблоко — увеличиваем длину
        if snake.get_head_position() == apple.position:
            snake.length += 1

            # Перемещаем яблоко, пока оно не появится вне тела змейки
            apple.randomize_position()
            while apple.position in snake.positions:
                apple.randomize_position()

        # Проверяем, врезалась ли змейка в себя
        if snake.self_collision():
            snake.reset()
            screen.fill(BOARD_BACKGROUND_COLOR)

        # Отрисовываем всё заново
        snake.draw()
        apple.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
