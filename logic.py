from models import PanelConfig

def split_panel(w, h, cfg):
    v = sorted([x for x in cfg.vertical_splits if 0 < x < w])
    hsp = sorted([y for y in cfg.horizontal_splits if 0 < y < h])
    results = []
    # Overlap directions per split: {'left', 'right', 'top', 'bottom'}
    def _split(x0, y0, x1, y1, names, vsp, hsp, overlaps):
        # names: list of ints/letters (for naming)
        # overlaps: set of directions for this subpanel
        subcfg = PanelConfig(cfg.name)
        for k, vval in cfg.__dict__.items():
            setattr(subcfg, k, vval)
        subcfg.vertical_splits = [xs-x0 for xs in vsp if x0 < xs < x1]
        subcfg.horizontal_splits = [ys-y0 for ys in hsp if y0 < ys < y1]
        # More intelligent naming
        name = subcfg.name + "_" + "".join(str(n) for n in names) if names else subcfg.name
        results.append((name, subcfg, x0, y0, x1-x0, y1-y0, overlaps.copy()))
        # Recurse vertical then horizontal
        if vsp:
            vs = [x for x in vsp if x0 < x < x1]
            if vs:
                xcut = vs[0]
                # Per-split overlap config:
                # Left child: keeps left, top, bottom. Gets 'right'. Discards 'right' from parent.
                left_overlaps = {d for d in overlaps if d in {'left', 'top', 'bottom'}} | {'right'}
                # Right child: keeps right, top, bottom. Gets 'left'. Discards 'left' from parent.
                right_overlaps = {d for d in overlaps if d in {'right', 'top', 'bottom'}} | {'left'}
                
                _split(x0, y0, xcut, y1, names+[1], vsp, hsp, left_overlaps)
                _split(xcut, y0, x1, y1, names+[2], vsp, hsp, right_overlaps)
                return
        if hsp:
            hs = [y for y in hsp if y0 < y < y1]
            if hs:
                ycut = hs[0]
                # Top child: keeps top, left, right. Gets 'bottom'. Discards 'bottom' from parent.
                top_overlaps = {d for d in overlaps if d in {'top', 'left', 'right'}} | {'bottom'}
                # Bottom child: keeps bottom, left, right. Gets 'top'. Discards 'top' from parent.
                bottom_overlaps = {d for d in overlaps if d in {'bottom', 'left', 'right'}} | {'top'}
                
                _split(x0, y0, x1, ycut, names+['A'], vsp, hsp, top_overlaps)
                _split(x0, ycut, x1, y1, names+['B'], vsp, hsp, bottom_overlaps)
                return
    _split(0, 0, w, h, [], v, hsp, set())
    return results

def calc_hole_positions(length):
    min_space, max_space = 130, 180
    first, last = 30, length-30
    if last <= first: return [length/2]
    best_n = 2
    for n in range(2, 100):
        space = (last-first)/(n-1)
        if min_space <= space <= max_space:
            best_n = n
    return [first + i*((last-first)/(best_n-1)) for i in range(best_n)]
