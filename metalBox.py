import sys, os, json
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QComboBox, QGroupBox, QGridLayout, QSpinBox, QDoubleSpinBox, QTabWidget,
    QFileDialog, QCheckBox, QMessageBox, QGraphicsScene, QGraphicsView, QGraphicsRectItem, QGraphicsSimpleTextItem, QDialog, QListWidget, QListWidgetItem
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPen, QBrush, QFont, QColor
import ezdxf

from models import PanelConfig
from logic import split_panel, calc_hole_positions
from dialogs import PanelConfigDialog

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

class BoxConfigurator(QMainWindow):
    def __init__(self):



        super().__init__()
        self.setWindowTitle("Sheet Metal Box Generator")
        self.resize(1600, 1000)
        self.default_filename = "sheetbox_defaults.json"
        
        # Load Stylesheet
        qss_path = resource_path("styles.qss")
        if os.path.exists(qss_path):
            with open(qss_path, "r") as f:
                self.setStyleSheet(f.read())
        else:
            print(f"Warning: Stylesheet not found at {qss_path}")
            
        self._init_defaults()
        self._create_panel_configs()
        self.load_defaults()
        self._init_ui()

    def _init_defaults(self):
        self.box_width = 500
        self.box_depth = 400
        self.box_height = 800
        self.thickness = 2.0

    def _create_panel_configs(self):
        self.panels = {name: PanelConfig(name) for name in [
            "Front", "Back", "Left", "Right", "Top", "Bottom"]}

    def _init_ui(self):
        main_widget = QWidget()
        main_layout = QHBoxLayout(main_widget)
        self.controls = self._create_controls()
        main_layout.addWidget(self.controls, 1)
        self.tabs = QTabWidget()
        self.tabs.addTab(self._create_preview_tab(), "2D Preview")
        main_layout.addWidget(self.tabs, 3)
        self.setCentralWidget(main_widget)
        self.update_preview()

    def _create_controls(self):
        group = QGroupBox("Box Parameters")
        layout = QVBoxLayout(group)
        grid = QGridLayout()
        grid.addWidget(QLabel("Width (mm):"), 0, 0)
        self.width_box = QSpinBox()
        self.width_box.setRange(100, 3000)
        self.width_box.setValue(self.box_width)
        grid.addWidget(self.width_box, 0, 1)
        grid.addWidget(QLabel("Depth (mm):"), 1, 0)
        self.depth_box = QSpinBox()
        self.depth_box.setRange(100, 3000)
        self.depth_box.setValue(self.box_depth)
        grid.addWidget(self.depth_box, 1, 1)
        grid.addWidget(QLabel("Height (mm):"), 2, 0)
        self.height_box = QSpinBox()
        self.height_box.setRange(100, 3000)
        self.height_box.setValue(self.box_height)
        grid.addWidget(self.height_box, 2, 1)
        layout.addLayout(grid)
        self.width_box.valueChanged.connect(self._on_dim_change)
        self.depth_box.valueChanged.connect(self._on_dim_change)
        self.height_box.valueChanged.connect(self._on_dim_change)
        layout.addSpacing(10)
        layout.addWidget(QLabel("Select Panels (Visual):"))
        
        # Visual Grid Selector
        self.panel_buttons = {}
        grid_sel = QGridLayout()
        grid_sel.setSpacing(10)
        
        # Layout: 
        #       Top(0,1)
        # Left(1,0) Front(1,1) Right(1,2) Back(1,3)
        #       Bottom(2,1)
        
        positions = {
            "Top":    (0, 1),
            "Left":   (1, 0),
            "Front":  (1, 1),
            "Right":  (1, 2),
            "Back":   (1, 3),
            "Bottom": (2, 1)
        }
        
        for name, (r, c) in positions.items():
            btn = QPushButton(name)
            btn.setCheckable(True)
            btn.setObjectName("PanelBtn")
            btn.setFixedSize(80, 80)
            grid_sel.addWidget(btn, r, c)
            self.panel_buttons[name] = btn
            
        layout.addLayout(grid_sel)
        
        panel_cfg_btn = QPushButton("Configure Selected")
        panel_cfg_btn.clicked.connect(self.open_panel_config)
        layout.addWidget(panel_cfg_btn)
        
        layout.addSpacing(10)
        save_btn = QPushButton("Save as Default")
        save_btn.clicked.connect(self.save_defaults)
        layout.addWidget(save_btn)
        refresh_btn = QPushButton("Refresh Preview")
        refresh_btn.clicked.connect(self.update_preview)
        layout.addWidget(refresh_btn)
        
        dxf_btn = QPushButton("Export All Panels as DXF")
        dxf_btn.clicked.connect(self.export_all_dxf)
        layout.addWidget(dxf_btn)
        
        reset_btn = QPushButton("Factory Reset")
        reset_btn.setStyleSheet("background-color: #ff5252; color: white;") # Warning color
        reset_btn.clicked.connect(self.reset_to_defaults)
        layout.addWidget(reset_btn)
        
        layout.addStretch()
        return group

    def open_panel_config(self):
        selected_names = [name for name, btn in self.panel_buttons.items() if btn.isChecked()]
        
        if not selected_names:
            QMessageBox.warning(self, "Selection", "Please select at least one panel from the visual grid.")
            return
            
        configs = [self.panels[name] for name in selected_names]
        dlg = PanelConfigDialog(self, configs)
        if dlg.exec_():
            self.update_preview()

    def _create_preview_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        label = QLabel("Flat Layout Preview (splits/overlaps/joints/holes live)")
        label.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 8px;")
        layout.addWidget(label)
        self.scene = QGraphicsScene()
        self.view = QGraphicsView(self.scene)
        self.view.setStyleSheet("background: #111118; border-radius: 16px;")
        layout.addWidget(self.view, 1)
        return widget

    def _panel_geometry(self, name):
        if name in ("Front", "Back"):
            w, h = self.box_width, self.box_height
        elif name in ("Left", "Right"):
            w, h = self.box_depth, self.box_height
        elif name == "Top" or name == "Bottom":
            w, h = self.box_width, self.box_depth
        return w, h

    def _on_dim_change(self):
        self.box_width = self.width_box.value()
        self.box_depth = self.depth_box.value()
        self.box_height = self.height_box.value()
        self.update_preview()

    def update_preview(self):
        self.scene.clear()
        gap = 60
        
        # Dimensions shortcuts
        W = self.box_width
        D = self.box_depth
        H = self.box_height
        
        # Calculate absolute positions (X, Y)
        # Row 0: Top (above Front)
        y_top = 0
        # Row 1: Left, Front, Right, Back
        y_mid = D + gap
        # Row 2: Bottom (below Front)
        y_bot = D + gap + H + gap
        
        # Cols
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
            cfg = self.panels[name]
            w, h = self._panel_geometry(name)
            subpanels = split_panel(w, h, cfg)
            for subname, subcfg, sx, sy, sw, sh, overlaps in subpanels:
                # Only draw overlaps for splits
                pen_overlap = QPen(QColor("#FFC100"), 2, Qt.DashDotLine)
                # Draw overlap if needed (left/right/top/bottom)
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
                # Label Text
                txt = f"{subname}\n{int(sw)}x{int(sh)} mm"
                text_item = QGraphicsSimpleTextItem(txt)
                text_item.setBrush(QBrush(Qt.white)) # White text
                font = QFont("Segoe UI", 12, QFont.Bold)
                text_item.setFont(font)
                
                # Center text
                br = text_item.boundingRect()
                center_x = x0 + sx + sw / 2
                center_y = y0 + sy + sh / 2
                text_item.setPos(center_x - br.width() / 2, center_y - br.height() / 2)
                
                self.scene.addItem(text_item)
                # Draw splits (in subpanel frame)
                for xs in subcfg.vertical_splits:
                    self.scene.addLine(x0+sx+xs, y0+sy, x0+sx+xs, y0+sy+sh, QPen(Qt.yellow, 1, Qt.DashLine))
                for ys in subcfg.horizontal_splits:
                    self.scene.addLine(x0+sx, y0+sy+ys, x0+sx+sw, y0+sy+ys, QPen(Qt.yellow, 1, Qt.DashLine))
                self._draw_holes_panel(subcfg, x0+sx, y0+sy, sw, sh)

    def reset_to_defaults(self):
        reply = QMessageBox.question(self, 'Reset Confirmation', 
                                     "Are you sure you want to reset all settings and panels to factory defaults?",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            # Remove defaults file if exists
            if os.path.exists(self.default_filename):
                try:
                    os.remove(self.default_filename)
                except Exception as e:
                    print(f"Error removing defaults file: {e}")
                    
            self._init_defaults()
            self._create_panel_configs()
            # Update UI to reflect defaults
            self.width_box.setValue(self.box_width)
            self.depth_box.setValue(self.box_depth)
            self.height_box.setValue(self.box_height)
            # Reset visual selection
            for btn in self.panel_buttons.values():
                btn.setChecked(False)
            self.update_preview()

    def _draw_holes_panel(self, cfg, x0, y0, w, h):
        # Draw holes always moving INWARDS from the edge
        # We use abs() to ensure positive indentation regardless of user input sign
        
        # LEFT Edge (indent is x, shift is y)
        if abs(cfg.hole_offset_left_x) > 1: # Only draw if offset > 1mm to avoid dots on line
            pts = calc_hole_positions(h)
            for p in pts:
                # Move Right (+) from Left edge
                xx = x0 - 2 + abs(cfg.hole_offset_left_x)
                yy = y0 + p - 2 + cfg.hole_offset_left_y
                self.scene.addEllipse(xx, yy, 4, 4, QPen(Qt.yellow), QBrush(Qt.yellow))

        # RIGHT Edge (indent is x, shift is y)
        if abs(cfg.hole_offset_right_x) > 1:
            pts = calc_hole_positions(h)
            for p in pts:
                # Move Left (-) from Right edge
                xx = x0 + w - 2 - abs(cfg.hole_offset_right_x)
                yy = y0 + p - 2 + cfg.hole_offset_right_y
                self.scene.addEllipse(xx, yy, 4, 4, QPen(Qt.yellow), QBrush(Qt.yellow))

        # TOP Edge (indent is y, shift is x)
        if abs(cfg.hole_offset_top_y) > 1:
            pts = calc_hole_positions(w)
            for p in pts:
                # Move Down (+) from Top edge
                xx = x0 + p - 2 + cfg.hole_offset_top_x
                yy = y0 - 2 + abs(cfg.hole_offset_top_y)
                self.scene.addEllipse(xx, yy, 4, 4, QPen(Qt.yellow), QBrush(Qt.yellow))

        # BOTTOM Edge (indent is y, shift is x)
        if abs(cfg.hole_offset_bottom_y) > 1:
            pts = calc_hole_positions(w)
            for p in pts:
                # Move Up (-) from Bottom edge
                xx = x0 + p - 2 + cfg.hole_offset_bottom_x
                yy = y0 + h - 2 - abs(cfg.hole_offset_bottom_y)
                self.scene.addEllipse(xx, yy, 4, 4, QPen(Qt.yellow), QBrush(Qt.yellow))

    def export_all_dxf(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Folder to Export DXFs")
        if not folder: return
        for name, cfg in self.panels.items():
            try:
                w, h = self._panel_geometry(name)
                subpanels = split_panel(w, h, cfg)
                for subname, subcfg, sx, sy, sw, sh, overlaps in subpanels:
                    doc = ezdxf.new()
                    msp = doc.modelspace()

                    left = -float(subcfg.flange_width) if subcfg.flange_left else 0
                    top = -float(subcfg.flange_width) if subcfg.flange_top else 0
                    right = float(sw) + (float(subcfg.overlap_width) if 'right' in overlaps else 0)
                    bottom = float(sh) + (float(subcfg.overlap_width) if 'bottom' in overlaps else 0)

                    points = [
                        (left, top), (right, top), (right, bottom),
                        (left, bottom), (left, top)
                    ]
                    msp.add_lwpolyline(points, close=True)

                    def calc_positions(length):
                        min_space, max_space = 130, 180
                        first, last = 30, length - 30
                        if last <= first: return [length / 2]
                        for n in range(2, 100):
                            space = (last - first) / (n - 1)
                            if min_space <= space <= max_space:
                                return [first + i * space for i in range(n)]
                        return [length / 2]

                    r = subcfg.hole_diameter / 2

                    # TOP
                    for p in calc_positions(sw):
                        x = left + p + subcfg.hole_offset_top_x
                        y = top + subcfg.hole_offset_top_y
                        msp.add_circle((x, y), r)

                    # BOTTOM
                    for p in calc_positions(sw):
                        x = left + p + subcfg.hole_offset_bottom_x
                        y = bottom - subcfg.hole_offset_bottom_y
                        msp.add_circle((x, y), r)

                    # LEFT
                    for p in calc_positions(sh):
                        x = left + subcfg.hole_offset_left_x
                        y = top + p + subcfg.hole_offset_left_y
                        msp.add_circle((x, y), r)

                    # RIGHT
                    for p in calc_positions(sh):
                        x = right - subcfg.hole_offset_right_x
                        y = top + p + subcfg.hole_offset_right_y
                        msp.add_circle((x, y), r)

                    text = msp.add_text(subname, dxfattribs={'height': 10})
                    text.dxf.insert = (left, top - 15)
                    filename = os.path.join(folder, f"{subname.replace(' ', '_')}.dxf")
                    doc.saveas(filename)
            except Exception as e:
                print(f"Error exporting {name}: {e}")
        QMessageBox.information(self, "Export", "DXFs exported with holes and overlaps.")

    # --- Defaults ---
    def save_defaults(self):
        obj = {
            "box_width": self.box_width,
            "box_depth": self.box_depth,
            "box_height": self.box_height,
            "panels": {k: v.as_dict() for k, v in self.panels.items()}
        }
        with open(self.default_filename, "w") as f:
            json.dump(obj, f)
        QMessageBox.information(self, "Defaults", "Current settings saved as default.")

    def load_defaults(self):
        if os.path.exists(self.default_filename):
            try:
                with open(self.default_filename, "r") as f:
                    obj = json.load(f)
                self.box_width = obj.get("box_width", self.box_width)
                self.box_depth = obj.get("box_depth", self.box_depth)
                self.box_height = obj.get("box_height", self.box_height)
                for k, v in obj.get("panels", {}).items():
                    if k in self.panels:
                        self.panels[k].from_dict(v)
            except Exception as e:
                print("Could not load defaults:", e)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = BoxConfigurator()
    window.show()
    sys.exit(app.exec_())
