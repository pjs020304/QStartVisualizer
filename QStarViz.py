import pygame
import math
from queue import PriorityQueue

# 1. 기본 설정 및 색상 정의
WIDTH = 800
WIN = pygame.display.set_mode((WIDTH, WIDTH))
pygame.display.set_caption("A* 길찾기 알고리즘 시각화")

# 색상 (RGB)
RED = (255, 0, 0)  # 닫힌 목록 (이미 탐색함)
GREEN = (0, 255, 0)  # 열린 목록 (탐색 후보)
BLUE = (0, 255, 0)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)  # 빈 공간
BLACK = (0, 0, 0)  # 장애물 (벽)
PURPLE = (128, 0, 128)  # 최종 경로
ORANGE = (255, 165, 0)  # 시작점
TURQUOISE = (64, 224, 208)  # 도착점
GREY = (128, 128, 128)  # 격자 선


# 2. 노드(Spot) 클래스 정의
class Spot:
    def __init__(self, row, col, width, total_rows):
        self.row = row
        self.col = col
        self.x = row * width
        self.y = col * width
        self.color = WHITE
        self.neighbors = []
        self.width = width
        self.total_rows = total_rows

    def get_pos(self):
        return self.row, self.col

    # 상태 확인 메서드들
    def is_closed(self):
        return self.color == RED

    def is_open(self):
        return self.color == GREEN

    def is_barrier(self):
        return self.color == BLACK

    def is_start(self):
        return self.color == ORANGE

    def is_end(self):
        return self.color == TURQUOISE

    def reset(self):
        self.color = WHITE

    # 상태 변경 메서드들 (시각화 색상 변경)
    def make_start(self):
        self.color = ORANGE

    def make_closed(self):
        self.color = RED

    def make_open(self):
        self.color = GREEN

    def make_barrier(self):
        self.color = BLACK

    def make_end(self):
        self.color = TURQUOISE

    def make_path(self):
        self.color = PURPLE

    def draw(self, win):
        pygame.draw.rect(win, self.color, (self.x, self.y, self.width, self.width))

    # 이웃 노드 업데이트 (상, 하, 좌, 우)
    def update_neighbors(self, grid):
        self.neighbors = []
        # 아래
        if self.row < self.total_rows - 1 and not grid[self.row + 1][self.col].is_barrier():
            self.neighbors.append(grid[self.row + 1][self.col])
        # 위
        if self.row > 0 and not grid[self.row - 1][self.col].is_barrier():
            self.neighbors.append(grid[self.row - 1][self.col])
        # 오른쪽
        if self.col < self.total_rows - 1 and not grid[self.row][self.col + 1].is_barrier():
            self.neighbors.append(grid[self.row][self.col + 1])
        # 왼쪽
        if self.col > 0 and not grid[self.row][self.col - 1].is_barrier():
            self.neighbors.append(grid[self.row][self.col - 1])

    def __lt__(self, other):
        return False


# 3. 휴리스틱 함수 (H 값 계산: 맨해튼 거리)
def h(p1, p2):
    x1, y1 = p1
    x2, y2 = p2
    return abs(x1 - x2) + abs(y1 - y2)


# 경로 재구성 함수 (최종 경로 그리기)
def reconstruct_path(came_from, current, draw):
    while current in came_from:
        current = came_from[current]
        current.make_path()
        draw()


# 4. A* 알고리즘 핵심 로직
def algorithm(draw, grid, start, end):
    count = 0
    open_set = PriorityQueue()
    # (F값, 순서, 노드) 형태로 저장
    open_set.put((0, count, start))
    came_from = {}

    # G값 (현재까지의 비용) 초기화: 무한대
    g_score = {spot: float("inf") for row in grid for spot in row}
    g_score[start] = 0

    # F값 (G + H) 초기화: 무한대
    f_score = {spot: float("inf") for row in grid for spot in row}
    f_score[start] = h(start.get_pos(), end.get_pos())

    open_set_hash = {start}  # 우선순위 큐에 있는 항목 확인용 집합

    while not open_set.empty():
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()

        # F값이 가장 낮은 노드 꺼내기
        current = open_set.get()[2]
        open_set_hash.remove(current)

        if current == end:
            reconstruct_path(came_from, end, draw)
            end.make_end()  # 도착점 색 유지
            return True

        for neighbor in current.neighbors:
            temp_g_score = g_score[current] + 1  # 인접 노드로 이동 비용은 1

            if temp_g_score < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = temp_g_score
                f_score[neighbor] = temp_g_score + h(neighbor.get_pos(), end.get_pos())

                if neighbor not in open_set_hash:
                    count += 1
                    open_set.put((f_score[neighbor], count, neighbor))
                    open_set_hash.add(neighbor)
                    neighbor.make_open()  # 열린 목록 시각화 (초록색)

        draw()

        if current != start:
            current.make_closed()  # 닫힌 목록 시각화 (빨간색)

    return False


# 그리드 생성 함수
def make_grid(rows, width):
    grid = []
    gap = width // rows
    for i in range(rows):
        grid.append([])
        for j in range(rows):
            spot = Spot(i, j, gap, rows)
            grid[i].append(spot)
    return grid


# 그리드 선 그리기
def draw_grid(win, rows, width):
    gap = width // rows
    for i in range(rows):
        pygame.draw.line(win, GREY, (0, i * gap), (width, i * gap))
        for j in range(rows):
            pygame.draw.line(win, GREY, (j * gap, 0), (j * gap, width))


# 전체 화면 그리기
def draw(win, grid, rows, width):
    win.fill(WHITE)
    for row in grid:
        for spot in row:
            spot.draw(win)
    draw_grid(win, rows, width)
    pygame.display.update()


# 마우스 클릭 위치를 그리드 좌표로 변환
def get_clicked_pos(pos, rows, width):
    gap = width // rows
    y, x = pos
    row = y // gap
    col = x // gap
    return row, col


# 5. 메인 함수 (입력 처리 및 실행)
def main(win, width):
    ROWS = 50  # 격자 개수 (50x50)
    grid = make_grid(ROWS, width)

    start = None
    end = None

    run = True
    while run:
        draw(win, grid, ROWS, width)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

            # 좌클릭: 시작점 -> 도착점 -> 벽 생성 순서
            if pygame.mouse.get_pressed()[0]:
                pos = pygame.mouse.get_pos()
                row, col = get_clicked_pos(pos, ROWS, width)
                spot = grid[row][col]

                if not start and spot != end:
                    start = spot
                    start.make_start()  # 주황색
                elif not end and spot != start:
                    end = spot
                    end.make_end()  # 청록색
                elif spot != end and spot != start:
                    spot.make_barrier()  # 검은색

            # 우클릭: 지우기
            elif pygame.mouse.get_pressed()[2]:
                pos = pygame.mouse.get_pos()
                row, col = get_clicked_pos(pos, ROWS, width)
                spot = grid[row][col]
                spot.reset()
                if spot == start:
                    start = None
                elif spot == end:
                    end = None

            # 키보드 입력
            if event.type == pygame.KEYDOWN:
                # Space 키: 알고리즘 시작
                if event.key == pygame.K_SPACE and start and end:
                    for row in grid:
                        for spot in row:
                            spot.update_neighbors(grid)
                    algorithm(lambda: draw(win, grid, ROWS, width), grid, start, end)

                # C 키: 초기화
                if event.key == pygame.K_c:
                    start = None
                    end = None
                    grid = make_grid(ROWS, width)

                # if event.key == pygame.K_q:
                #     pygame.quit()

    pygame.quit()


if __name__ == "__main__":
    main(WIN, WIDTH)