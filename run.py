import sys
import itertools
import tracemalloc
import time
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QStackedWidget, QGridLayout, QLineEdit,
    QScrollArea, QTableWidget, QTableWidgetItem, QHeaderView
)

# --- App Stylesheet ---
STYLESHEET = """
    QMainWindow, QWidget {
        background-color: #212121;
        color: white;
    }

    #ContinueButton {
        background-color: #3c3c3c;
        color: %(color)s;
        font-size: 32px;
        font-weight: bold;
        border: 2px solid %(color)s;
        padding: 30px;
        border-radius: 5px;
    }
    #ContinueButton:hover {
        background-color: #4f4f4f;
    }

    #ColorButton {
        background-color: #2a2a2a;
        border: 2px solid #444;
        border-radius: 5px;
        font-size: 20px;
        padding: 30px;
    }
    #ColorButton:hover {
        background-color: #3a3a3a;
    }

    #themed-label {
        font-size: 32px;
        color: %(color)s;
        font-weight: bold;
        padding: 20px;
    }

    #themed-label-small {
        font-size: 18px;
        color: %(color)s;
        font-weight: bold;
    }

    #BackButton {
        background-color: #3c3c3c;
        color: %(color)s;
        font-size: 16px;
        border: none;
        padding: 12px 24px;
        border-radius: 3px;
    }
    #BackButton:hover {
        background-color: #4f4f4f;
    }

    #RunButton {
        background-color: #3c3c3c;
        color: %(color)s;
        font-size: 20px;
        font-weight: bold;
        border: 2px solid %(color)s;
        padding: 15px 40px;
        border-radius: 5px;
    }
    #RunButton:hover {
        background-color: #4f4f4f;
    }

    #themed-input {
        background-color: #333;
        color: white;
        border: 1px solid #555;
        border-radius: 3px;
        padding: 10px;
        font-size: 14px;
    }
    #themed-input:focus {
        border: 2px solid %(color)s;
    }

    #table-control-button {
        background-color: #555;
        color: %(color)s;
        padding: 10px 20px;
        border: none;
        border-radius: 3px;
        font-size: 14px;
    }
    #table-control-button:hover {
        background-color: #666;
    }

    #error-label {
        color: #E53935;
        font-size: 16px;
        font-weight: bold;
        padding: 10px;
    }

    #result-box {
        background-color: #2a2a2a;
        border: 2px solid %(color)s;
        border-radius: 5px;
        padding: 20px;
        margin: 10px 0;
    }

    #algo-name {
        font-size: 24px;
        font-weight: bold;
        color: %(color)s;
    }

    #result-value {
        font-size: 20px;
        color: white;
    }

    QTableWidget {
        background-color: #2a2a2a;
        border: 1px solid #444;
        gridline-color: #444;
        color: white;
        font-size: 16px;
    }
    QTableWidget QHeaderView::section {
        background-color: #333;
        padding: 15px;
        border: 1px solid #444;
        color: %(color)s;
        font-weight: bold;
        font-size: 18px;
    }
    QTableWidget::item {
        padding: 15px;
    }

    #stat-value {
        font-size: 36px;
        font-weight: bold;
        color: %(color)s;
    }

    #stat-label {
        font-size: 14px;
        color: #aaaaaa;
    }
"""


# ============ KNAPSACK ALGORITHMS ============

def bruteforce_knapsack(weight, value, capacity, no_of_items):
    best_value = 0
    best_set = []
    for i in range(no_of_items + 1):
        for j in itertools.combinations(range(no_of_items), i):
            total_weight = sum(weight[k] for k in j)
            total_value = sum(value[k] for k in j)
            if total_weight <= capacity and total_value > best_value:
                best_value = total_value
                best_set = j
    return best_value, list(best_set)


def iterative_dp_knapsack(weight, value, capacity, no_of_items):
    dp = [[0] * (capacity + 1) for _ in range(no_of_items + 1)]

    for i in range(1, no_of_items + 1):
        weight_i = weight[i - 1]
        value_i = value[i - 1]
        for j in range(1, capacity + 1):
            if weight_i <= j:
                dp[i][j] = max(dp[i - 1][j], dp[i - 1][j - weight_i] + value_i)
            else:
                dp[i][j] = dp[i - 1][j]

    max_value = dp[no_of_items][capacity]
    selected = []
    j = capacity

    for i in range(no_of_items, 0, -1):
        if dp[i][j] != dp[i - 1][j]:
            selected.append(i - 1)
            j -= weight[i - 1]

    selected.reverse()
    return max_value, selected


def recursive_dp_knapsack(weight, value, capacity, no_of_items):
    dp = {}
    best = knapsack_recursive(0, capacity, weight, value, no_of_items, dp)
    chosen = []
    i = 0
    remaining = capacity

    while i < no_of_items and remaining > 0:
        skip = knapsack_recursive(i + 1, remaining, weight, value, no_of_items, dp)
        take = -1

        if weight[i] <= remaining:
            take = value[i] + knapsack_recursive(i + 1, remaining - weight[i],
                                                 weight, value, no_of_items, dp)

        if take >= 0 and take == dp.get((i, remaining), -1):
            chosen.append(i)
            remaining -= weight[i]

        i += 1

    return best, chosen


def knapsack_recursive(i, remaining, weight, value, no_of_items, dp):
    if i == no_of_items or remaining == 0:
        return 0
    if (i, remaining) in dp:
        return dp[i, remaining]
    best = knapsack_recursive(i + 1, remaining, weight, value, no_of_items, dp)
    if weight[i] <= remaining:
        best = max(best, value[i] + knapsack_recursive(i + 1, remaining - weight[i],
                                                       weight, value, no_of_items, dp))
    dp[i, remaining] = best
    return best


# ============ GUI CLASSES ============

class ColorChooserPage(QWidget):
    color_changed = Signal(str)
    continue_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setSpacing(30)
        layout.setContentsMargins(50, 50, 50, 50)

        self.continue_button = QPushButton("choose a color ❤️")
        self.continue_button.setObjectName("ContinueButton")
        self.continue_button.clicked.connect(self.continue_clicked.emit)

        color_grid = QGridLayout()
        color_grid.setSpacing(15)

        self.colors = {
            'Red': '#E53935',
            'Blue': '#1E88E5',
            'Green': '#43A047',
            'Yellow': '#FDD835',
            'Purple': '#8E24AA',
            'Orange': '#FB8C00',
            'Pink': '#EC407A',
            'White': '#FFFFFF'
        }

        self.color_buttons = []
        positions = [(i, j) for i in range(2) for j in range(4)]

        for pos, (name, code) in zip(positions, self.colors.items()):
            button = QPushButton(name)
            button.setObjectName("ColorButton")
            button.setProperty("color_code", code)
            button.setStyleSheet(f"color: {code};")
            button.clicked.connect(lambda checked, c=code: self.select_color(c))
            color_grid.addWidget(button, pos[0], pos[1])
            self.color_buttons.append(button)

        layout.addWidget(self.continue_button)
        layout.addLayout(color_grid)

        self.select_color('#FFFFFF')

    def select_color(self, color):
        self.color_changed.emit(color)
        for button in self.color_buttons:
            if button.property("color_code") == color:
                button.setStyleSheet(f"""
                    background-color: {color};
                    color: #212121;
                    border: 2px solid {color};
                    font-weight: bold;
                """)
            else:
                code = button.property("color_code")
                button.setStyleSheet(f"color: {code};")


class KnapsackInputPage(QWidget):
    back_requested = Signal()
    run_requested = Signal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(50, 50, 50, 50)
        main_layout.setSpacing(20)

        # Title
        title = QLabel("Knapsack Problem - Input")
        title.setObjectName("themed-label")
        title.setAlignment(Qt.AlignCenter)

        # Capacity input
        capacity_widget = QWidget()
        capacity_layout = QHBoxLayout(capacity_widget)

        capacity_label = QLabel("Knapsack Capacity:")
        capacity_label.setObjectName("themed-label-small")
        self.capacity_input = QLineEdit("50")
        self.capacity_input.setObjectName("themed-input")
        self.capacity_input.setFixedWidth(150)

        capacity_layout.addStretch()
        capacity_layout.addWidget(capacity_label)
        capacity_layout.addWidget(self.capacity_input)
        capacity_layout.addStretch()

        # Items table
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)

        table_widget = QWidget()
        self.table_layout = QGridLayout(table_widget)
        self.table_layout.setSpacing(10)

        # Headers
        item_header = QLabel("Item #")
        item_header.setObjectName("themed-label-small")
        item_header.setAlignment(Qt.AlignCenter)
        weight_header = QLabel("Weight")
        weight_header.setObjectName("themed-label-small")
        weight_header.setAlignment(Qt.AlignCenter)
        value_header = QLabel("Value")
        value_header.setObjectName("themed-label-small")
        value_header.setAlignment(Qt.AlignCenter)

        self.table_layout.addWidget(item_header, 0, 0)
        self.table_layout.addWidget(weight_header, 0, 1)
        self.table_layout.addWidget(value_header, 0, 2)

        scroll_area.setWidget(table_widget)

        self.item_rows = []

        # Add default items
        default_items = [
            (10, 60),
            (20, 100),
            (30, 120),
            (15, 80),
            (25, 110)
        ]

        for weight, value in default_items:
            self.add_item_row(weight, value)

        # Table controls
        controls_layout = QHBoxLayout()
        add_button = QPushButton("➕ Add Item")
        remove_button = QPushButton("➖ Remove Item")
        add_button.setObjectName("table-control-button")
        remove_button.setObjectName("table-control-button")
        add_button.clicked.connect(self.add_item_row)
        remove_button.clicked.connect(self.remove_item_row)

        controls_layout.addStretch()
        controls_layout.addWidget(add_button)
        controls_layout.addWidget(remove_button)
        controls_layout.addStretch()

        # Error label
        self.error_label = QLabel("")
        self.error_label.setObjectName("error-label")
        self.error_label.setAlignment(Qt.AlignCenter)
        self.error_label.setVisible(False)

        # Navigation
        nav_layout = QHBoxLayout()
        back_button = QPushButton("< Back")
        back_button.setObjectName("BackButton")
        back_button.clicked.connect(self.back_requested.emit)

        run_button = QPushButton("▶ Compare Algorithms")
        run_button.setObjectName("RunButton")
        run_button.clicked.connect(self.on_run)

        nav_layout.addWidget(back_button)
        nav_layout.addStretch()
        nav_layout.addWidget(run_button)

        # Assemble layout
        main_layout.addWidget(title)
        main_layout.addWidget(capacity_widget)
        main_layout.addWidget(scroll_area)
        main_layout.addLayout(controls_layout)
        main_layout.addWidget(self.error_label)
        main_layout.addLayout(nav_layout)

    def add_item_row(self, weight=10, value=50):
        row_index = len(self.item_rows) + 1

        item_label = QLabel(f"Item {row_index}")
        item_label.setObjectName("themed-label-small")
        item_label.setAlignment(Qt.AlignCenter)

        weight_edit = QLineEdit(str(weight))
        weight_edit.setObjectName("themed-input")
        weight_edit.setAlignment(Qt.AlignCenter)

        value_edit = QLineEdit(str(value))
        value_edit.setObjectName("themed-input")
        value_edit.setAlignment(Qt.AlignCenter)

        self.table_layout.addWidget(item_label, row_index, 0)
        self.table_layout.addWidget(weight_edit, row_index, 1)
        self.table_layout.addWidget(value_edit, row_index, 2)

        self.item_rows.append({'label': item_label, 'weight': weight_edit, 'value': value_edit})

    def remove_item_row(self):
        if not self.item_rows:
            return
        row = self.item_rows.pop()
        self.table_layout.removeWidget(row['label'])
        self.table_layout.removeWidget(row['weight'])
        self.table_layout.removeWidget(row['value'])
        row['label'].deleteLater()
        row['weight'].deleteLater()
        row['value'].deleteLater()

        # Update remaining item labels
        for i, row in enumerate(self.item_rows):
            row['label'].setText(f"Item {i + 1}")

    def on_run(self):
        try:
            capacity = int(self.capacity_input.text().strip())
            if capacity <= 0:
                raise ValueError("Capacity must be positive")

            weights = []
            values = []
            for row in self.item_rows:
                w = int(row['weight'].text().strip())
                v = int(row['value'].text().strip())
                if w <= 0 or v <= 0:
                    raise ValueError("Weights and values must be positive")
                weights.append(w)
                values.append(v)

            if not weights:
                raise ValueError("Add at least one item")

            self.error_label.setVisible(False)
            self.run_requested.emit({
                'weights': weights,
                'values': values,
                'capacity': capacity,
                'n_items': len(weights)
            })
        except ValueError as e:
            self.error_label.setText(str(e))
            self.error_label.setVisible(True)


class KnapsackOutputPage(QWidget):
    back_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(50, 50, 50, 50)
        main_layout.setSpacing(20)

        # Title
        title = QLabel("Knapsack Problem - Results Comparison")
        title.setObjectName("themed-label")
        title.setAlignment(Qt.AlignCenter)

        # Results container
        results_scroll = QScrollArea()
        results_scroll.setWidgetResizable(True)
        results_widget = QWidget()
        self.results_layout = QVBoxLayout(results_widget)
        results_scroll.setWidget(results_widget)

        # Algorithm result boxes (will be populated dynamically)
        self.result_boxes = []

        # Comparison table
        comparison_title = QLabel("Performance Comparison")
        comparison_title.setObjectName("themed-label-small")
        comparison_title.setAlignment(Qt.AlignCenter)

        self.comparison_table = QTableWidget()
        self.comparison_table.setColumnCount(4)
        self.comparison_table.setHorizontalHeaderLabels(
            ["Algorithm", "Time (seconds)", "Memory (bytes)", "Max Value"]
        )
        self.comparison_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.comparison_table.verticalHeader().setVisible(False)
        self.comparison_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.comparison_table.setMaximumHeight(250)

        # Navigation buttons
        nav_layout = QHBoxLayout()

        back_button = QPushButton("< Back to Input")
        back_button.setObjectName("BackButton")
        back_button.clicked.connect(self.back_requested.emit)

        self.exit_button = QPushButton("✕ Exit")
        self.exit_button.setObjectName("BackButton")
        self.exit_button.setStyleSheet("background-color: #E53935;")

        nav_layout.addWidget(back_button)
        nav_layout.addStretch()
        nav_layout.addWidget(self.exit_button)

        # Assemble layout
        main_layout.addWidget(title)
        main_layout.addWidget(results_scroll, 3)
        main_layout.addWidget(comparison_title)
        main_layout.addWidget(self.comparison_table, 1)
        main_layout.addLayout(nav_layout)

    def display_results(self, results):
        # Clear previous results
        for box in self.result_boxes:
            self.results_layout.removeWidget(box)
            box.deleteLater()
        self.result_boxes.clear()

        # Create result boxes for each algorithm
        for algo_result in results['algorithms']:
            box = self.create_result_box(algo_result)
            self.results_layout.addWidget(box)
            self.result_boxes.append(box)

        # Populate comparison table
        self.comparison_table.setRowCount(len(results['algorithms']))
        for i, algo_result in enumerate(results['algorithms']):
            name_item = QTableWidgetItem(algo_result['name'])
            name_item.setTextAlignment(Qt.AlignCenter)

            time_item = QTableWidgetItem(f"{algo_result['time']:.6f}")
            time_item.setTextAlignment(Qt.AlignCenter)

            mem_item = QTableWidgetItem(f"{algo_result['memory']:,}")
            mem_item.setTextAlignment(Qt.AlignCenter)

            value_item = QTableWidgetItem(str(algo_result['max_value']))
            value_item.setTextAlignment(Qt.AlignCenter)

            self.comparison_table.setItem(i, 0, name_item)
            self.comparison_table.setItem(i, 1, time_item)
            self.comparison_table.setItem(i, 2, mem_item)
            self.comparison_table.setItem(i, 3, value_item)

    def create_result_box(self, algo_result):
        box = QWidget()
        box.setObjectName("result-box")
        box_layout = QVBoxLayout(box)

        # Algorithm name
        name_label = QLabel(algo_result['name'])
        name_label.setObjectName("algo-name")

        # Results
        info_layout = QGridLayout()

        labels = [
            ("Maximum Value:", str(algo_result['max_value'])),
            ("Selected Items:", ", ".join([f"Item {i + 1}" for i in algo_result['items']])),
            ("Execution Time:", f"{algo_result['time']:.6f} seconds"),
            ("Memory Used:", f"{algo_result['memory']:,} bytes")
        ]

        for i, (label_text, value_text) in enumerate(labels):
            label = QLabel(label_text)
            label.setStyleSheet("font-weight: bold; color: #aaaaaa;")
            value = QLabel(value_text)
            value.setObjectName("result-value")
            info_layout.addWidget(label, i, 0)
            info_layout.addWidget(value, i, 1)

        box_layout.addWidget(name_label)
        box_layout.addLayout(info_layout)

        return box


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Knapsack Algorithm Visualizer")
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.theme_color = "#FFFFFF"

        # Create pages
        self.stack = QStackedWidget()
        self.color_page = ColorChooserPage()
        self.input_page = KnapsackInputPage()
        self.output_page = KnapsackOutputPage()

        self.stack.addWidget(self.color_page)
        self.stack.addWidget(self.input_page)
        self.stack.addWidget(self.output_page)

        self.setCentralWidget(self.stack)

        # Connect signals
        self.color_page.color_changed.connect(self.update_theme_color)
        self.color_page.continue_clicked.connect(lambda: self.stack.setCurrentWidget(self.input_page))
        self.input_page.back_requested.connect(lambda: self.stack.setCurrentWidget(self.color_page))
        self.input_page.run_requested.connect(self.run_knapsack_algorithms)
        self.output_page.back_requested.connect(lambda: self.stack.setCurrentWidget(self.input_page))
        self.output_page.exit_button.clicked.connect(self.close)

        self.update_theme_color(self.theme_color)

    def update_theme_color(self, color):
        self.theme_color = color
        self.setStyleSheet(STYLESHEET.replace("%(color)s", self.theme_color))

    def run_knapsack_algorithms(self, data):
        weights = data['weights']
        values = data['values']
        capacity = data['capacity']
        n_items = data['n_items']

        results = {'algorithms': []}

        # Brute Force
        tracemalloc.start()
        start = time.time()
        bf_value, bf_items = bruteforce_knapsack(weights, values, capacity, n_items)
        bf_time = time.time() - start
        bf_mem = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()

        results['algorithms'].append({
            'name': 'Brute Force',
            'max_value': bf_value,
            'items': bf_items,
            'time': bf_time,
            'memory': bf_mem
        })

        # Iterative DP
        tracemalloc.start()
        start = time.time()
        dp_value, dp_items = iterative_dp_knapsack(weights, values, capacity, n_items)
        dp_time = time.time() - start
        dp_mem = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()

        results['algorithms'].append({
            'name': 'Iterative Dynamic Programming',
            'max_value': dp_value,
            'items': dp_items,
            'time': dp_time,
            'memory': dp_mem
        })

        # Recursive DP
        tracemalloc.start()
        start = time.time()
        rec_value, rec_items = recursive_dp_knapsack(weights, values, capacity, n_items)
        rec_time = time.time() - start
        rec_mem = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()

        results['algorithms'].append({
            'name': 'Recursive Dynamic Programming',
            'max_value': rec_value,
            'items': rec_items,
            'time': rec_time,
            'memory': rec_mem
        })

        self.output_page.display_results(results)
        self.stack.setCurrentWidget(self.output_page)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.showMaximized()
    sys.exit(app.exec())