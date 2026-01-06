from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QGroupBox
from PyQt5.QtCore import pyqtSignal

class SavedConfigsWidget(QWidget):
    configLoaded = pyqtSignal(dict)  # Signal emitted when a config is loaded

    def __init__(self, config_manager, parent=None):
        super().__init__(parent)
        self.config_manager = config_manager
        self._init_ui()

    def _init_ui(self):
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        
        self.group = QGroupBox("Saved Configurations")
        self.group_layout = QVBoxLayout(self.group)
        self.main_layout.addWidget(self.group)
        
        self.refresh()

    def refresh(self):
        # Clear existing
        def clear_layout(layout):
            if layout is None: return
            while layout.count():
                item = layout.takeAt(0)
                widget = item.widget()
                if widget:
                    widget.deleteLater()
                elif item.layout():
                    clear_layout(item.layout())
        
        clear_layout(self.group_layout)

        saved = self.config_manager.get_saved_configs()
        
        if not saved:
            lbl = QLabel("No saved configs")
            lbl.setObjectName("EmptyStateLabel")
            self.group_layout.addWidget(lbl)
            return

        for i, cfg in enumerate(saved):
            if 'name' in cfg and cfg['name']:
                btn_text = cfg['name']
            else:
                w = cfg.get('box_width', '?')
                d = cfg.get('box_depth', '?')
                h = cfg.get('box_height', '?')
                btn_text = f"Config {i+1}: {w}x{d}x{h}"
            
            row = QHBoxLayout()
            
            # Load Button
            btn = QPushButton(btn_text)
            btn.clicked.connect(lambda checked, c=cfg: self.load_config(c))
            row.addWidget(btn)
            
            # Delete Button
            del_btn = QPushButton("X")
            del_btn.setObjectName("DeleteConfigBtn")
            del_btn.clicked.connect(lambda checked, idx=i: self.delete_config(idx))
            row.addWidget(del_btn)
            
            self.group_layout.addLayout(row)
            
    def load_config(self, config):
        self.configLoaded.emit(config)
        
    def delete_config(self, index):
        if self.config_manager.delete_config(index):
            self.refresh()

    def add_widget(self, widget):
         # If existing layout needs to be expanded or if used as a container
         pass
