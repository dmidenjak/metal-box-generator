from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QGroupBox
from PyQt5.QtCore import pyqtSignal, Qt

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

        # Sort: Favorites first, then by index (preserved via enumerate)
        # We need original indices to call manager methods correctly
        indexed_saved = list(enumerate(saved))
        # Sort key: is_favorite (descending/True first), then original index (ascending)
        indexed_saved.sort(key=lambda x: (not x[1].get('is_favorite', False), x[0]))

        for i, cfg in indexed_saved:
            if 'name' in cfg and cfg['name']:
                btn_text = cfg['name']
            else:
                w = cfg.get('box_width', '?')
                d = cfg.get('box_depth', '?')
                h = cfg.get('box_height', '?')
                btn_text = f"Config {i+1}: {w}x{d}x{h}"
            
            row = QHBoxLayout()
            
            # Favorite Button (Star)
            is_fav = cfg.get('is_favorite', False)
            star_char = "★" if is_fav else "☆"
            fav_btn = QPushButton(star_char)
            fav_btn.setObjectName("FavButton")
            fav_btn.setFixedWidth(30)
            fav_btn.setCursor(Qt.PointingHandCursor)
            fav_btn.setCheckable(True)
            fav_btn.setChecked(is_fav)
            
            fav_btn.clicked.connect(lambda checked, idx=i: self.toggle_favorite(idx))
            row.addWidget(fav_btn)
            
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

    def toggle_favorite(self, index):
        if self.config_manager.toggle_favorite(index):
            self.refresh()

    def add_widget(self, widget):
         # If existing layout needs to be expanded or if used as a container
         pass
