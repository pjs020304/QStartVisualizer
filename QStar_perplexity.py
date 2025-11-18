import pygame
import heapq
from typing import List, Tuple, Set, Dict, Optional

# 초기화
pygame.init()

# 화면 설정
WIDTH = 800
ROWS = 50
WINDOW = pygame.display.set_mode((WIDTH, WIDTH))
pygame.display.set_caption("A* 경로 탐색 알고리듬")

# 색상 정의
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
ORANGE = (255, 165, 0)  # 시작점
CYAN = (0, 255, 255)  # 도착점
RED = (255, 0, 0)  # 닫힌 목록
GREEN = (0, 255, 0)  # 열린 목록
PURPLE = (128, 0, 128)  # 최종 경로
GREY = (128, 128, 128)  # 격자선


class Node:
    """격자의 각 칸을 나타내는 노드 클래스"""

    def __init__(self, row: int, col: int, width: int, total_rows: int):
        self.row = row
        self.col = col
        self.x = row * width
        self.y = col * width
        self.width = width
        self.total_rows = total_rows
        self.color = WHITE
        self.neighbors: List['Node'] = []

        # A* 알고리듬에 필요한 값들
        self.g = float('inf')  # 시작점으로부터의 실제 비용
        self.h = 0  # 도착점까지의 휴리스틱 추정 비용
        self.f = float('inf')  # g + h
        self.parent: Optional['Node'] = None

    def get_pos(self) -> Tuple[int, int]:
        return self.row, self.col

    def is_closed(self) -> bool:
        return self.color == RED

    def is_open(self) -> bool:
        return self.color == GREEN

    def is_barrier(self) -> bool:
        return self.color == BLACK

    def is_start(self) -> bool:
        return self.color == ORANGE

    def is_end(self) -> bool:
        return self.color == CYAN

    def reset(self):
        self.color = WHITE
        self.g = float('inf')
        self.h = 0
        self.f = float('inf')
        self.parent = None

    def make_start(self):
        self.color = ORANGE

    def make_closed(self):
        self.color = RED

    def make_open(self):
        self.color = GREEN

    def make_barrier(self):
        self.color = BLACK

    def make_end(self):
        self.color = CYAN

    def make_path(self):
        self.color = PURPLE

    def draw(self, window):
        pygame.draw.rect(window, self.color,
                         (self.x, self.y, self.width, self.width))

    def update_neighbors(self, grid: List[List['Node']]):
        """4방향 이웃 노드 업데이트"""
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
        return self.f < other.f


def manhattan_distance(p1: Tuple[int, int], p2: Tuple[int, int]) -> int:
    """맨해튼 거리 계산 (휴리스틱 함수)"""
    x1, y1 = p1
    x2, y2 = p2
    return abs(x1 - x2) + abs(y1 - y2)


def reconstruct_path(current: Node, draw):
    """경로 역추적 및 시각화"""
    while current.parent:
        current = current.parent
        if not current.is_start():
            current.make_path()
        draw()


def a_star_algorithm(draw, grid: List[List[Node]], start: Node, end: Node) -> bool:
    """A* 알고리듬 구현"""
    count = 0
    open_set = []

    # 시작 노드 초기화
    start.g = 0
    start.h = manhattan_distance(start.get_pos(), end.get_pos())
    start.f = start.h

    # 우선순위 큐에 시작 노드 추가 (f값, count, node)
    heapq.heappush(open_set, (start.f, count, start))
    open_set_hash: Set[Node] = {start}

    while open_set:
        # 종료 확인
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return False

        # F값이 가장 낮은 노드 선택
        current = heapq.heappop(open_set)[2]
        open_set_hash.remove(current)

        # 도착점 도달 확인
        if current == end:
            reconstruct_path(end, draw)
            end.make_end()
            start.make_start()
            return True

        # 이웃 노드 탐색
        for neighbor in current.neighbors:
            temp_g = current.g + 1  # 각 이동의 비용은 1

            # 더 나은 경로를 찾은 경우
            if temp_g < neighbor.g:
                neighbor.parent = current
                neighbor.g = temp_g
                neighbor.h = manhattan_distance(neighbor.get_pos(), end.get_pos())
                neighbor.f = neighbor.g + neighbor.h

                if neighbor not in open_set_hash:
                    count += 1
                    heapq.heappush(open_set, (neighbor.f, count, neighbor))
                    open_set_hash.add(neighbor)
                    neighbor.make_open()

        draw()

        # 현재 노드를 닫힌 목록에 추가
        if current != start:
            current.make_closed()

    return False


def make_grid(rows: int, width: int) -> List[List[Node]]:
    """격자 생성"""
    grid = []
    gap = width // rows

    for i in range(rows):
        grid.append([])
        for j in range(rows):
            node = Node(i, j, gap, rows)
            grid[i].append(node)

    return grid


def draw_grid_lines(window, rows: int, width: int):
    """격자선 그리기"""
    gap = width // rows

    for i in range(rows):
        pygame.draw.line(window, GREY, (0, i * gap), (width, i * gap))
        for j in range(rows):
            pygame.draw.line(window, GREY, (j * gap, 0), (j * gap, width))


def draw(window, grid: List[List[Node]], rows: int, width: int):
    """전체 화면 그리기"""
    window.fill(WHITE)

    for row in grid:
        for node in row:
            node.draw(window)

    draw_grid_lines(window, rows, width)
    pygame.display.update()


def get_clicked_pos(pos: Tuple[int, int], rows: int, width: int) -> Tuple[int, int]:
    """마우스 클릭 위치를 격자 좌표로 변환"""
    gap = width // rows
    y, x = pos

    row = y // gap
    col = x // gap

    return row, col


def main(window, width: int):
    """메인 실행 함수"""
    rows = ROWS
    grid = make_grid(rows, width)

    start = None
    end = None

    run = True
    started = False

    while run:
        draw(window, grid, rows, width)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

            if started:
                continue

            # 좌클릭: 시작점, 도착점, 장애물 설정
            if pygame.mouse.get_pressed()[0]:  # 좌클릭
                pos = pygame.mouse.get_pos()
                row, col = get_clicked_pos(pos, rows, width)

                if row < rows and col < rows:
                    node = grid[row][col]

                    # 시작점 설정
                    if not start and node != end:
                        start = node
                        start.make_start()

                    # 도착점 설정
                    elif not end and node != start:
                        end = node
                        end.make_end()

                    # 장애물 설정
                    elif node != end and node != start:
                        node.make_barrier()

            # 우클릭: 지우기
            elif pygame.mouse.get_pressed()[2]:  # 우클릭
                pos = pygame.mouse.get_pos()
                row, col = get_clicked_pos(pos, rows, width)

                if row < rows and col < rows:
                    node = grid[row][col]
                    node.reset()

                    if node == start:
                        start = None
                    elif node == end:
                        end = None

            if event.type == pygame.KEYDOWN:
                # Space: A* 알고리듬 시작
                if event.key == pygame.K_SPACE and start and end:
                    # 모든 노드의 이웃 업데이트
                    for row in grid:
                        for node in row:
                            node.update_neighbors(grid)

                    started = True
                    a_star_algorithm(lambda: draw(window, grid, rows, width),
                                     grid, start, end)
                    started = False

                # C키: 초기화
                if event.key == pygame.K_c:
                    start = None
                    end = None
                    grid = make_grid(rows, width)

    pygame.quit()


if __name__ == "__main__":
    main(WINDOW, WIDTH)
