import sys, os, json
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QComboBox, QGroupBox, QGridLayout, QSpinBox, QDoubleSpinBox, QTabWidget,
    QFileDialog, QCheckBox, QMessageBox, QInputDialog
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QPixmap
import ezdxf

from models import PanelConfig
from logic import split_panel, calc_hole_positions
from dialogs import PanelConfigDialog

# New Imports
from managers.config_manager import ConfigManager
from ui.saved_configs_widget import SavedConfigsWidget
from ui.preview_widget import PreviewWidget

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class BoxConfigurator(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sheet Metal Box Gen")
        self.resize(1600, 1000)
        
        # Init Config Manager
        self.config_manager = ConfigManager()
        
        # Load Stylesheet
        qss_path = resource_path("styles.qss")
        if os.path.exists(qss_path):
            with open(qss_path, "r") as f:
                self.setStyleSheet(f.read())
        else:
            print(f"Warning: Stylesheet not found at {qss_path}")
            
        self._init_defaults()
        self._create_panel_configs()
        
        self._init_ui()
        
        # Load defaults through manager
        defaults = self.config_manager.load_defaults()
        if defaults:
            self.load_config(defaults)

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
        
        # Left Side Layout
        left_layout = QVBoxLayout()

        # Branding Area (Icon + Text)
        branding_layout = QHBoxLayout()
        branding_layout.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        branding_layout.setContentsMargins(0, 0, 0, 10) # bottom margin

        # Icon
        icon_path = resource_path("assets/box_icon.png")
        if os.path.exists(icon_path):
            icon_label = QLabel()
            pixmap = QPixmap(icon_path)
            scaled_pixmap = pixmap.scaled(48, 48, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            icon_label.setPixmap(scaled_pixmap)
            branding_layout.addWidget(icon_label)

        # Text Logo
        logo_label = QLabel("METAL\nBOX")
        logo_label.setObjectName("AppLogo")
        logo_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        # Remove margin-bottom from style if layout handles it, but style is fine
        branding_layout.addWidget(logo_label)
        
        left_layout.addLayout(branding_layout)
        
        # Left Side Controls
        self.controls = self._create_controls()
        left_layout.addWidget(self.controls, 1) # Give 1 stretch to controls
        
        main_layout.addLayout(left_layout, 1) # Add left layout to main
        
        # Right Side Tabs (Preview)
        self.tabs = QTabWidget()
        self.preview_widget = PreviewWidget(self) # Pass self for data access
        self.tabs.addTab(self.preview_widget, "2D Preview")
        
        main_layout.addWidget(self.tabs, 3)
        self.setCentralWidget(main_widget)
        
        self.preview_widget.update_preview()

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
            btn.setFixedSize(80, 80) # Keep hardcoded size logic or move to stylesheet completely if feasible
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
        refresh_btn.clicked.connect(lambda: self.preview_widget.update_preview())
        layout.addWidget(refresh_btn)
        
        dxf_btn = QPushButton("Export All Panels as DXF")
        dxf_btn.clicked.connect(self.export_all_dxf)
        layout.addWidget(dxf_btn)
        
        reset_btn = QPushButton("Factory Reset")
        reset_btn.setObjectName("WarningBtn")
        reset_btn.clicked.connect(self.reset_to_defaults)
        layout.addWidget(reset_btn)

        layout.addSpacing(10)
        
        # Saved Configs Widget
        self.saved_configs_widget = SavedConfigsWidget(self.config_manager)
        self.saved_configs_widget.configLoaded.connect(self.load_config)
        layout.addWidget(self.saved_configs_widget)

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
            self.preview_widget.update_preview()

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
        self.preview_widget.update_preview()

    def reset_to_defaults(self):
        reply = QMessageBox.question(self, 'Reset Confirmation', 
                                     "Are you sure you want to reset all settings and panels to factory defaults?",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            if self.config_manager.factory_reset():
                self._init_defaults()
                self._create_panel_configs()
                # Update UI to reflect defaults
                self.width_box.setValue(self.box_width)
                self.depth_box.setValue(self.box_depth)
                self.height_box.setValue(self.box_height)
                # Reset visual selection
                for btn in self.panel_buttons.values():
                    btn.setChecked(False)
                self.preview_widget.update_preview()
            # Note: Do we want to clear saved configs? No, usually factory reset is about current settings.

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

                    # Reuse logic? or keep as is? 
                    # Ideally this DXF export logic should also move to a manager or utility.
                    # For now keep here as Refactoring Codebase task focused on Saved Configs & structure.
                    
                    # ... hole drawing similar to preview ...
                    
                    # Logic is slightly different due to DXF vs GraphicsScene coordinates
                    # keeping as is for now.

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

    def get_current_config(self):
        return {
            "box_width": self.box_width,
            "box_depth": self.box_depth,
            "box_height": self.box_height,
            "panels": {k: v.as_dict() for k, v in self.panels.items()}
        }

    def save_defaults(self):
        name, ok = QInputDialog.getText(self, "Save Configuration", "Enter configuration name:")
        if not ok or not name.strip():
            return

        config = self.get_current_config()
        
        # Save as defaults
        self.config_manager.save_defaults(config)
        
        # Save as new preset
        if self.config_manager.save_new_config(config, name):
            self.saved_configs_widget.refresh()
            QMessageBox.information(self, "Defaults", f"Configuration '{name.strip()}' saved.")

    def load_config(self, obj):
        try:
            self.box_width = obj.get("box_width", self.box_width)
            self.box_depth = obj.get("box_depth", self.box_depth)
            self.box_height = obj.get("box_height", self.box_height)
            for k, v in obj.get("panels", {}).items():
                if k in self.panels:
                    self.panels[k].from_dict(v)
            
            # Update UI controls
            self.width_box.blockSignals(True)
            self.depth_box.blockSignals(True)
            self.height_box.blockSignals(True)
            self.width_box.setValue(self.box_width)
            self.depth_box.setValue(self.box_depth)
            self.height_box.setValue(self.box_height)
            self.width_box.blockSignals(False)
            self.depth_box.blockSignals(False)
            self.height_box.blockSignals(False)
            
            self.preview_widget.update_preview()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not load config: {e}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = BoxConfigurator()
    window.show()
    sys.exit(app.exec_())
