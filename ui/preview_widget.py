from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QGraphicsScene, QGraphicsView, QGraphicsRectItem, QGraphicsSimpleTextItem
from PyQt5.QtGui import QPen, QBrush, QFont, QColor
from PyQt5.QtCore import Qt
from logic import split_panel, calc_hole_positions

class PreviewWidget(QWidget):
    def __init__(self, main_window): # passing main_window for access to config data
        super().__init__()
        self.main_window = main_window
        self._init_ui()

    def _init_ui(self):
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(20, 20, 20, 20)
        
        label = QLabel("Flat Layout Preview (splits/overlaps/joints/holes live)")
        label.setObjectName("PreviewHeaderLabel")
        label.setWordWrap(True)
        self.layout.addWidget(label)
        
        self.scene = QGraphicsScene()
        self.view = QGraphicsView(self.scene)
        self.view.setObjectName("PreviewView")
        self.layout.addWidget(self.view, 1)

    def update_preview(self):
        self.scene.clear()
        gap = 60
        
        # Access data from main window -- temporary coupling until full refactor
        # Ideally data should be passed in or stored in a shared model
        W = self.main_window.box_width
        D = self.main_window.box_depth
        H = self.main_window.box_height
        panels = self.main_window.panels
        
        # Calculate absolute positions (X, Y)
        y_top = 0
        y_mid = D + gap
        y_bot = D + gap + H + gap
        
        x_left = 0
        x_front = D + gap
        x_right = D + gap + W + gap
        x_back = D + gap + W + gap + D + gap
        
        positions = {
            "Top":    (x_front, y_top),
            "Left":   (x_left,  y_mid),
            "Front":  (x_front, y_mid),
            "Right":  (x_right, y_mid),
            "Back":   (x_back,  y_mid),
            "Bottom": (x_front, y_bot)
        }
        
        color_list = {
            "Top": QColor("#FFD600"), "Left": QColor("#FF9200"), "Front": QColor("#80FFD1"),
            "Right": QColor("#FFD6A5"), "Back": QColor("#C7FF00"), "Bottom": QColor("#FFF0A5")
        }
        
        for name, (x0, y0) in positions.items():
            cfg = panels[name]
            w, h = self.main_window._panel_geometry(name) # Accessing protected method?
            subpanels = split_panel(w, h, cfg)
            for subname, subcfg, sx, sy, sw, sh, overlaps in subpanels:
                # Overlaps
                pen_overlap = QPen(QColor("#FFC100"), 2, Qt.DashDotLine)
                for direction in overlaps:
                    if direction == 'left':
                        self.scene.addRect(x0+sx-subcfg.overlap_width, y0+sy, subcfg.overlap_width, sh, pen_overlap)
                    elif direction == 'right':
                        self.scene.addRect(x0+sx+sw, y0+sy, subcfg.overlap_width, sh, pen_overlap)
                    elif direction == 'top':
                        self.scene.addRect(x0+sx, y0+sy-subcfg.overlap_width, sw, subcfg.overlap_width, pen_overlap)
                    elif direction == 'bottom':
                        self.scene.addRect(x0+sx, y0+sy+sh, sw, subcfg.overlap_width, pen_overlap)
                        
                # Main rect
                rect = QGraphicsRectItem(x0+sx, y0+sy, sw, sh)
                rect.setPen(QPen(color_list[name], 2))
                rect.setBrush(QBrush(QColor(40, 40, 40)))
                self.scene.addItem(rect)
                
                # Label
                txt = f"{subname}\n{int(sw)}x{int(sh)} mm"
                text_item = QGraphicsSimpleTextItem(txt)
                text_item.setBrush(QBrush(Qt.white))
                font = QFont("Segoe UI", 12, QFont.Bold)
                text_item.setFont(font)
                
                br = text_item.boundingRect()
                center_x = x0 + sx + sw / 2
                center_y = y0 + sy + sh / 2
                text_item.setPos(center_x - br.width() / 2, center_y - br.height() / 2)
                self.scene.addItem(text_item)
                
                # Splits
                for xs in subcfg.vertical_splits:
                    self.scene.addLine(x0+sx+xs, y0+sy, x0+sx+xs, y0+sy+sh, QPen(Qt.yellow, 1, Qt.DashLine))
                for ys in subcfg.horizontal_splits:
                    self.scene.addLine(x0+sx, y0+sy+ys, x0+sx+sw, y0+sy+ys, QPen(Qt.yellow, 1, Qt.DashLine))
                    
                self._draw_holes_panel(subcfg, x0+sx, y0+sy, sw, sh)

        # Responsive: Fit content in view
        self.scene.setSceneRect(self.scene.itemsBoundingRect())
        self.view.fitInView(self.scene.sceneRect(), Qt.KeepAspectRatio)

    def _draw_holes_panel(self, cfg, x0, y0, w, h):
        # ... copy of logic from metalBox ...
        if abs(cfg.hole_offset_left_x) > 1:
            pts = calc_hole_positions(h)
            for p in pts:
                xx = x0 - 2 + abs(cfg.hole_offset_left_x)
                yy = y0 + p - 2 + cfg.hole_offset_left_y
                self.scene.addEllipse(xx, yy, 4, 4, QPen(Qt.yellow), QBrush(Qt.yellow))

        if abs(cfg.hole_offset_right_x) > 1:
            pts = calc_hole_positions(h)
            for p in pts:
                xx = x0 + w - 2 - abs(cfg.hole_offset_right_x)
                yy = y0 + p - 2 + cfg.hole_offset_right_y
                self.scene.addEllipse(xx, yy, 4, 4, QPen(Qt.yellow), QBrush(Qt.yellow))

        if abs(cfg.hole_offset_top_y) > 1:
            pts = calc_hole_positions(w)
            for p in pts:
                xx = x0 + p - 2 + cfg.hole_offset_top_x
                yy = y0 - 2 + abs(cfg.hole_offset_top_y)
                self.scene.addEllipse(xx, yy, 4, 4, QPen(Qt.yellow), QBrush(Qt.yellow))

        if abs(cfg.hole_offset_bottom_y) > 1:
            pts = calc_hole_positions(w)
            for p in pts:
                xx = x0 + p - 2 + cfg.hole_offset_bottom_x
                yy = y0 + h - 2 - abs(cfg.hole_offset_bottom_y)
                self.scene.addEllipse(xx, yy, 4, 4, QPen(Qt.yellow), QBrush(Qt.yellow))

    def resizeEvent(self, event):
        if self.scene:
            self.view.fitInView(self.scene.sceneRect(), Qt.KeepAspectRatio)
        super().resizeEvent(event)

    def showEvent(self, event):
        if self.scene:
            self.view.fitInView(self.scene.sceneRect(), Qt.KeepAspectRatio)
        super().showEvent(event)
