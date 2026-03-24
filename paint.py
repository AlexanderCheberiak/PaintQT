import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton
from PySide6.QtGui import QPainter, QImage, QPen, QColor, QMouseEvent, QPaintEvent, QResizeEvent
from PySide6.QtCore import Qt, QPoint, QRect

class PaintWidget(QWidget):
    def __init__(self):
        super().__init__()
        # Устанавливаем атрибут, чтобы виджет не мерцал при перерисовке
        self.setAttribute(Qt.WidgetAttribute.WA_StaticContents)
        
        self.is_drawing = False
        self.my_pen_width = 3
        self.my_pen_color = QColor("black")
        self.last_point = QPoint()
        
        # Создаем холст (изображение в памяти)
        self.image = QImage(800, 600, QImage.Format.Format_RGB32)
        self.image.fill(QColor("white"))

    def set_pen_color(self, color_name):
        self.my_pen_color = QColor(color_name)

    def set_pen_width(self, width):
        self.my_pen_width = width

    def clear_image(self):
        self.image.fill(QColor("white"))
        self.update()

    # --- Обработка мыши ---
    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.last_point = event.position().toPoint()
            self.is_drawing = True

    def mouseMoveEvent(self, event: QMouseEvent):
        if (event.buttons() & Qt.MouseButton.LeftButton) and self.is_drawing:
            self.draw_line_to(event.position().toPoint())

    def mouseReleaseEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton and self.is_drawing:
            self.draw_line_to(event.position().toPoint())
            self.is_drawing = False

    # --- Отрисовка ---
    def paintEvent(self, event: QPaintEvent):
        painter = QPainter(self)
        dirty_rect = event.rect()
        painter.drawImage(dirty_rect, self.image, dirty_rect)

    def resizeEvent(self, event: QResizeEvent):
        # Если окно увеличили — увеличиваем и холст, сохраняя старый рисунок
        if self.width() > self.image.width() or self.height() > self.image.height():
            new_width = max(self.width() + 128, self.image.width())
            new_height = max(self.height() + 128, self.image.height())
            new_image = QImage(new_width, new_height, QImage.Format.Format_RGB32)
            new_image.fill(QColor("white"))
            
            painter = QPainter(new_image)
            painter.drawImage(QPoint(0, 0), self.image)
            self.image = new_image
        super().resizeEvent(event)

    def draw_line_to(self, end_point):
        painter = QPainter(self.image)
        pen = QPen(self.my_pen_color, self.my_pen_width, 
                   Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        painter.drawLine(self.last_point, end_point)
        
        # Оптимизация: обновляем только тот кусок экрана, где нарисовали
        rad = int(self.my_pen_width / 2) + 2
        update_rect = QRect(self.last_point, end_point).normalized().adjusted(-rad, -rad, rad, rad)
        self.update(update_rect)
        
        self.last_point = end_point


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Python Paint Clone")
        self.resize(800, 600)

        # Основной виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Панель инструментов
        toolbar = QWidget()
        toolbar.setStyleSheet("background-color: #f0f0f0; border-bottom: 1px solid #ccc;")
        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setContentsMargins(5, 5, 5, 5)

        # Кнопки
        btn_pencil = QPushButton("✏️ Карандаш")
        btn_eraser = QPushButton("🧽 Ластик")
        btn_clear = QPushButton("📄 Очистить")
        btn_red = QPushButton("🔴 Красный")

        toolbar_layout.addWidget(btn_pencil)
        toolbar_layout.addWidget(btn_eraser)
        toolbar_layout.addWidget(btn_red)
        toolbar_layout.addWidget(btn_clear)
        toolbar_layout.addStretch()

        # Холст для рисования
        self.paint_widget = PaintWidget()

        # Добавляем на экран
        main_layout.addWidget(toolbar)
        main_layout.addWidget(self.paint_widget, 1)

        # Логика кнопок
        btn_pencil.clicked.connect(lambda: self.set_tool("black", 3))
        btn_eraser.clicked.connect(lambda: self.set_tool("white", 20))
        btn_red.clicked.connect(lambda: self.set_tool("red", 3))
        btn_clear.clicked.connect(self.paint_widget.clear_image)

    def set_tool(self, color, width):
        self.paint_widget.set_pen_color(color)
        self.paint_widget.set_pen_width(width)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())