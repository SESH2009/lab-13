import random
import tkinter as tk


FIELD_SIZE = 480
CELL_SIZE = 20
MOVE_DELAY = 145

WINDOW_COLOR = "#172820"
FIELD_COLOR = "#101D17"
GRID_COLOR = "#1C2D24"
TEXT_COLOR = "#F1F8F1"
SECONDARY_COLOR = "#BCCEC3"
HEAD_COLOR = "#A8F67C"
BODY_COLOR = "#4ABB78"
FOOD_COLOR = "#FFA876"

DIRECTIONS = {
    "w": (0, -CELL_SIZE),
    "a": (-CELL_SIZE, 0),
    "s": (0, CELL_SIZE),
    "d": (CELL_SIZE, 0),
}
KEY_ALIASES = {"ц": "w", "ф": "a", "ы": "s", "в": "d"}
timer_id = None


def create_food():
    occupied = set(snake)
    free_cells = [
        (x, y)
        for y in range(0, FIELD_SIZE, CELL_SIZE)
        for x in range(0, FIELD_SIZE, CELL_SIZE)
        if (x, y) not in occupied
    ]
    return random.choice(free_cells) if free_cells else None


def draw_grid():
    for position in range(CELL_SIZE, FIELD_SIZE, CELL_SIZE):
        canvas.create_line(position, 0, position, FIELD_SIZE, fill=GRID_COLOR)
        canvas.create_line(0, position, FIELD_SIZE, position, fill=GRID_COLOR)


def draw_game():
    canvas.delete("game")
    for index, (x, y) in enumerate(snake):
        color = HEAD_COLOR if index == 0 else BODY_COLOR
        canvas.create_rectangle(
            x + 1, y + 1, x + CELL_SIZE - 1, y + CELL_SIZE - 1,
            fill=color, outline="", tags="game",
        )
    if food is not None:
        x, y = food
        canvas.create_oval(
            x + 3, y + 3, x + CELL_SIZE - 3, y + CELL_SIZE - 3,
            fill=FOOD_COLOR, outline="", tags="game",
        )
    score_label.config(text=f"Счёт: {score}")


def finish_game(title):
    center = FIELD_SIZE // 2
    canvas.create_rectangle(
        48, center - 61, FIELD_SIZE - 48, center + 61,
        fill=WINDOW_COLOR, outline=BODY_COLOR, width=2, tags="game",
    )
    canvas.create_text(
        center, center - 18, text=title,
        fill=TEXT_COLOR, font=("Arial", 22, "bold"), tags="game",
    )
    canvas.create_text(
        center, center + 23, text=f"Итоговый счёт: {score}",
        fill=SECONDARY_COLOR, font=("Arial", 14), tags="game",
    )


def on_key_press(event):
    global next_direction

    if event.keysym in ("Return", "KP_Enter"):
        start_game()
        return "break"
    key = event.char.lower()
    requested = DIRECTIONS.get(KEY_ALIASES.get(key, key))
    if requested is None:
        return
    if timer_id is not None and next_direction == direction:
        dx, dy = direction
        # За один шаг принимается только один поворот.
        if requested != (-dx, -dy):
            next_direction = requested
    return "break"


def move():
    global direction, food, score, timer_id

    timer_id = None
    direction = next_direction
    dx, dy = direction
    head_x, head_y = snake[0]
    x, y = head_x + dx, head_y + dy
    new_head = (x, y)
    eating = new_head == food

    # Без еды хвост освобождает последнюю клетку на этом же шаге.
    occupied = snake if eating else snake[:-1]
    if not (0 <= x < FIELD_SIZE and 0 <= y < FIELD_SIZE) or new_head in occupied:
        finish_game("Игра окончена")
        return

    snake.insert(0, new_head)
    if eating:
        score += 1
        food = create_food()
    else:
        snake.pop()
    draw_game()

    if food is None:
        finish_game("Поле заполнено!")
        return
    timer_id = root.after(MOVE_DELAY, move)


def start_game():
    global snake, direction, next_direction, food, score, timer_id

    if timer_id is not None:
        root.after_cancel(timer_id)
    center = (FIELD_SIZE // CELL_SIZE // 2) * CELL_SIZE
    snake = [(center - i * CELL_SIZE, center) for i in range(3)]
    direction = DIRECTIONS["d"]
    next_direction = direction
    food = create_food()
    score = 0
    draw_game()
    canvas.focus_set()
    timer_id = root.after(MOVE_DELAY, move)


def main():
    global root, canvas, score_label

    root = tk.Tk()
    root.title("Змейка — Tkinter")
    root.configure(bg=WINDOW_COLOR)
    root.resizable(False, False)

    header = tk.Frame(root, bg=WINDOW_COLOR)
    header.pack(fill="x", padx=22, pady=(14, 10))
    tk.Label(
        header, text="Змейка", bg=WINDOW_COLOR, fg=TEXT_COLOR,
        font=("Arial", 22, "bold"),
    ).pack(side="left")
    score_label = tk.Label(
        header, bg=WINDOW_COLOR, fg=HEAD_COLOR, font=("Arial", 15, "bold"),
    )
    score_label.pack(side="right")

    canvas = tk.Canvas(
        root, width=FIELD_SIZE, height=FIELD_SIZE,
        bg=FIELD_COLOR, highlightthickness=0,
    )
    canvas.pack(padx=22)
    draw_grid()

    footer = tk.Frame(root, bg=WINDOW_COLOR)
    footer.pack(fill="x", padx=22, pady=(12, 16))
    tk.Label(
        footer, text="Управление: WASD",
        bg=WINDOW_COLOR, fg=SECONDARY_COLOR, font=("Arial", 11),
    ).pack(side="left")
    tk.Button(
        footer, text="Заново (Enter)", command=start_game, font=("Arial", 11, "bold"),
        bg=HEAD_COLOR, fg=FIELD_COLOR, activebackground="#C7FFA8",
        activeforeground=FIELD_COLOR, relief="flat", padx=14, pady=4,
        cursor="hand2",
    ).pack(side="right")

    root.bind("<Key>", on_key_press)
    start_game()
    root.mainloop()


if __name__ == "__main__":
    main()


