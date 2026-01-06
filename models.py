class SplitOverlap:
    def __init__(self, index, orientation):  # orientation: "vertical" or "horizontal"
        self.index = index
        self.orientation = orientation
        # Only one edge is an internal split: (left for vertical, top for horizontal)
        self.enabled = True


class PanelConfig:
    def __init__(self, name):
        self.name = name
        self.width = 500
        self.height = 400
        self.vertical_splits = []
        self.horizontal_splits = []
        self.hole_diameter = 3.2
        self.hole_offset_left_x = 30
        self.hole_offset_right_x = 30
        self.hole_offset_top_y = 30
        self.hole_offset_bottom_y = 30
        self.hole_spacing = 150
        self.flange_width = 20
        self.overlap_width = 40
        self.hole_offset_left_x = 30
        self.hole_offset_left_y = 30
        self.hole_offset_right_x = 30
        self.hole_offset_right_y = 30
        self.hole_offset_top_x = 30
        self.hole_offset_top_y = 30
        self.hole_offset_bottom_x = 30
        self.hole_offset_bottom_y = 30

        self.flange_left = True
        self.flange_right = True
        self.flange_top = True
        self.flange_bottom = True
        self.overlap_left = False
        self.overlap_right = False
        self.overlap_top = False
        self.overlap_bottom = False

        self.split_overlaps = {}

    def as_dict(self):
        return {
            'name': self.name,
            'width': self.width,
            'height': self.height,
            'vertical_splits': self.vertical_splits,
            'horizontal_splits': self.horizontal_splits,
            'hole_diameter': self.hole_diameter,
            'hole_offset_left_x': self.hole_offset_left_x,
            'hole_offset_right_x': self.hole_offset_right_x,
            'hole_offset_top_y': self.hole_offset_top_y,
            'hole_offset_bottom_y': self.hole_offset_bottom_y,
            'hole_spacing': self.hole_spacing,
            'flange_width': self.flange_width,
            'overlap_width': self.overlap_width,
            'hole_offset_left_x': self.hole_offset_left_x,
            'hole_offset_left_y': self.hole_offset_left_y,
            'hole_offset_right_x': self.hole_offset_right_x,
            'hole_offset_right_y': self.hole_offset_right_y,
            'hole_offset_top_x': self.hole_offset_top_x,
            'hole_offset_top_y': self.hole_offset_top_y,
            'hole_offset_bottom_x': self.hole_offset_bottom_x,
            'hole_offset_bottom_y': self.hole_offset_bottom_y,
            'flange_left': self.flange_left,
            'flange_right': self.flange_right,
            'flange_top': self.flange_top,
            'flange_bottom': self.flange_bottom,
            'overlap_left': self.overlap_left,
            'overlap_right': self.overlap_right,
            'overlap_top': self.overlap_top,
            'overlap_bottom': self.overlap_bottom,
            'split_overlaps': {
                k: {'index': v.index, 'orientation': v.orientation, 'enabled': v.enabled}
                for k, v in self.split_overlaps.items()
            }
        }

    def from_dict(self, d):
        self.name = d.get('name', self.name)
        self.width = d.get('width', self.width)
        self.height = d.get('height', self.height)
        self.vertical_splits = d.get('vertical_splits', [])
        self.horizontal_splits = d.get('horizontal_splits', [])
        self.hole_diameter = d.get('hole_diameter', 3.2)
        self.hole_offset_left_x = d.get('hole_offset_left_x', 30)
        self.hole_offset_right_x = d.get('hole_offset_right_x', 30)
        self.hole_offset_top_y = d.get('hole_offset_top_y', 30)
        self.hole_offset_bottom_y = d.get('hole_offset_bottom_y', 30)
        self.hole_spacing = d.get('hole_spacing', 150)
        self.flange_width = d.get('flange_width', 20)
        self.overlap_width = d.get('overlap_width', 40)
        self.hole_offset_left_x = d.get('hole_offset_left_x', 30)
        self.hole_offset_left_y = d.get('hole_offset_left_y', 30)
        self.hole_offset_right_x = d.get('hole_offset_right_x', 30)
        self.hole_offset_right_y = d.get('hole_offset_right_y', 30)
        self.hole_offset_top_x = d.get('hole_offset_top_x', 30)
        self.hole_offset_top_y = d.get('hole_offset_top_y', 30)
        self.hole_offset_bottom_x = d.get('hole_offset_bottom_x', 30)
        self.hole_offset_bottom_y = d.get('hole_offset_bottom_y', 30)
        self.flange_left = d.get('flange_left', True)
        self.flange_right = d.get('flange_right', True)
        self.flange_top = d.get('flange_top', True)
        self.flange_bottom = d.get('flange_bottom', True)
        self.overlap_left = d.get('overlap_left', False)
        self.overlap_right = d.get('overlap_right', False)
        self.overlap_top = d.get('overlap_top', False)
        self.overlap_bottom = d.get('overlap_bottom', False)
        if 'split_overlaps' in d:
            for key, val in d['split_overlaps'].items():
                so = SplitOverlap(val['index'], val['orientation'])
                so.enabled = val['enabled']
                self.split_overlaps[key] = so
