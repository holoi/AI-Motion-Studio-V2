import importlib.util
from pathlib import Path


def load_builder():
    root = Path(__file__).resolve().parents[2]
    p = root / 'tools' / 'v2_scene_build.py'
    spec = importlib.util.spec_from_file_location('v2_scene_build_stage1b3', p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_portrait_defaults_moved_below_legs():
    b = load_builder()
    v = b.CAPTION_DEFAULTS['vertical']
    assert v['topPercent'] == 83
    assert v['fontSize'] == 46
    assert v['padding'] == 8
    assert v['widthPercent'] == 86
    assert v['safeMargins']['bottom'] == 180
    # 83% of 1920 = 1593.6 -> 1594px, safely below observed foot area (~1600) and above 1740 limit
    top_y = 1920 * v['topPercent'] / 100
    assert top_y >= 1580
    assert top_y + (2 * v['fontSize'] * 1.25 + v['padding'] * 2) <= 1920 - v['safeMargins']['bottom']


def test_landscape_defaults_unchanged():
    b = load_builder()
    l = b.CAPTION_DEFAULTS['landscape']
    assert l['topPercent'] is None
    assert l['bottomPercent'] == 5
    assert l['fontSize'] == 44
    assert l['padding'] == 10
    assert l['widthPercent'] == 72
    assert l['safeMargins']['bottom'] == 48


def test_caption_layout_applies_portrait_overrides():
    b = load_builder()
    scene = {'orientation': 'vertical', 'width': 1080, 'height': 1920}
    layout = b.caption_layout(scene)
    assert layout['topPercent'] == 83
    assert layout['fontSize'] == 46
    assert layout['orientation'] == 'vertical'


def test_caption_layout_keeps_1080p_landscape():
    b = load_builder()
    scene = {'orientation': 'landscape', 'width': 1920, 'height': 1080}
    layout = b.caption_layout(scene)
    assert layout['bottomPercent'] == 5
    assert layout['fontSize'] == 44
    assert layout['widthPercent'] == 72
    assert layout['orientation'] == 'landscape'


def test_caption_layout_uses_compact_720p_landscape():
    b = load_builder()
    scene = {'orientation': 'landscape', 'width': 1280, 'height': 720}
    layout = b.caption_layout(scene)
    assert layout['fontSize'] == 30
    assert layout['widthPercent'] == 24
    assert layout['maxLines'] == 3
    assert layout['orientation'] == 'landscape'


def test_compact_720p_caption_box_fits_safe_area():
    b = load_builder()
    scene = {'orientation': 'landscape', 'width': 1280, 'height': 720}
    layout = b.caption_layout(scene)
    margins = layout['safeMargins']
    box_h = layout['fontSize'] * 1.25 * layout['maxLines'] + layout['padding'] * 2
    bottom = max(round(720 * layout['bottomPercent'] / 100), margins['bottom'])
    top = 720 - bottom - box_h
    box_w = 1280 * layout['widthPercent'] / 100
    left = (1280 - box_w) / 2
    right = left + box_w
    assert top >= margins['top']
    assert bottom <= 720 - margins['bottom']
    assert left >= margins['left']
    assert 1280 - right >= margins['right']


def test_apply_caption_layout_720p_uses_safe_bottom():
    b = load_builder()
    scene = {'orientation': 'landscape', 'width': 1280, 'height': 720}
    layout = b.caption_layout(scene)
    html = '<html><head><style>#caption { position:absolute; bottom:0; }</style></head><body><div id="caption"></div></body></html>'
    out = b.apply_caption_layout(html, layout, 1280, 720)
    assert 'bottom: 48px;' in out
    assert 'width: 24.00%;' in out
    assert 'font: 600 30px/1.25' in out


def test_apply_caption_layout_1080p_landscape_unchanged():
    b = load_builder()
    scene = {'orientation': 'landscape', 'width': 1920, 'height': 1080}
    layout = b.caption_layout(scene)
    html = '<html><head><style>#caption { position:absolute; bottom:0; }</style></head><body><div id="caption"></div></body></html>'
    out = b.apply_caption_layout(html, layout, 1920, 1080)
    assert 'bottom: 54px;' in out
    assert 'width: 72.00%;' in out
    assert 'font: 600 44px/1.25' in out


def test_apply_caption_layout_vertical_position():
    b = load_builder()
    scene = {'orientation': 'vertical', 'width': 1080, 'height': 1920}
    layout = b.caption_layout(scene)
    html = '<html><head><style>#caption { position:absolute; top:0; }</style></head><body><div id="caption"></div></body></html>'
    out = b.apply_caption_layout(html, layout, 1080, 1920)
    assert 'top: 1594px;' in out or 'top: 1593px;' in out or 'top: 1594' in out
    assert 'width: 86.00%;' in out
    assert 'font: 600 46px/1.25' in out
