"""Turns the definitions in styles.py into QGIS renderers."""

from qgis.core import (QgsFeatureRequest, QgsFillSymbol, QgsLineSymbol,
                       QgsProject, QgsRuleBasedRenderer)
from qgis.PyQt.QtGui import QColor


def _tag(fields, key):
    """Expression reading an OSM tag, or None if the layer can't hold it.

    A filter that names a missing field fails as a whole in QGIS, so tags the
    layer lacks must be left out rather than written into the filter.
    """
    if key in fields:
        return f'"{key}"'
    if 'other_tags' in fields:  # .osm / .pbf files opened directly
        return f"map_get(hstore_to_map(\"other_tags\"), '{key}')"
    return None


def _in(expr, values):
    return '{} IN ({})'.format(expr, ', '.join(f"'{v}'" for v in values))


def _tags_filter(fields, tags):
    parts = [_in(_tag(fields, k), v) for k, v in tags.items() if _tag(fields, k)]
    return ' OR '.join(parts)


def _building_filter(fields):
    tag = _tag(fields, 'building')
    return f"{tag} IS NOT NULL AND {tag} NOT IN ('no', '')" if tag else ''


def _building_id(fields):
    """A whole number per feature. IDs may be text, empty or negative."""
    ids = [f'try(to_int("{f}"))' for f in ('osm_id', 'osm_way_id') if f in fields]
    return 'abs(coalesce({}))'.format(', '.join(ids + ['$id']))


def _rule(symbol, expression, label):
    return QgsRuleBasedRenderer.Rule(symbol, 0, 0, expression, label)


def _fill(fill, spec):
    symbol = QgsFillSymbol.createSimple({
        'color': fill, 'style': 'solid', 'outline_color': spec['edge'],
        'outline_width': str(spec['edge_width']), 'outline_width_unit': 'MM',
        'outline_style': 'solid'})
    symbol.setOpacity(spec['opacity'])
    return symbol


def _line(color, width, level, pen='solid'):
    symbol = QgsLineSymbol.createSimple({
        'line_color': color, 'line_width': str(width), 'line_width_unit': 'MM',
        'line_style': pen, 'capstyle': 'round', 'joinstyle': 'round'})
    symbol.symbolLayer(0).setRenderingPass(level)
    return symbol


def polygon_renderer(layer, style):
    """Renderer for a polygon layer, or None if it has no usable OSM tags."""
    fields = set(layer.fields().names())
    root = QgsRuleBasedRenderer.Rule(None)

    for area in style['areas']:
        expression = _tags_filter(fields, area['tags'])
        if expression:
            root.appendChild(_rule(_fill(area['fill'], area), expression, area['label']))

    building = _building_filter(fields)
    if building:
        spec = style['buildings']
        count = len(spec['fills'])
        for i, fill in enumerate(spec['fills']):
            expression, label = building, 'Buildings'
            if count > 1:
                expression = f'({building}) AND {_building_id(fields)} % {count} = {i}'
                label = f'Buildings {i + 1}'
            root.appendChild(_rule(_fill(fill, spec), expression, label))

    if not root.children():
        return None
    renderer = QgsRuleBasedRenderer(root)

    # Large areas first and buildings last, so a park never hides what is in it.
    Clause = QgsFeatureRequest.OrderByClause
    clauses = [Clause('area($geometry)', False)]
    if building:
        clauses.insert(0, Clause(f'CASE WHEN {building} THEN 1 ELSE 0 END', True))
    renderer.setOrderBy(QgsFeatureRequest.OrderBy(clauses))
    renderer.setOrderByEnabled(True)
    return renderer


def line_renderer(layer, style):
    """Renderer for a line layer, or None if it has no usable OSM tags."""
    fields = set(layer.fields().names())
    root = QgsRuleBasedRenderer.Rule(None)

    railway = _tag(fields, 'railway')
    if style['railway'] and railway:
        spec = style['railway']
        root.appendChild(_rule(_line(spec['color'], spec['width'], 0, 'dash'),
                               f"{railway} IS NOT NULL AND {railway} != ''", 'Railway'))

    highway = _tag(fields, 'highway')
    if highway:
        roads = style['roads']
        known = [v for road in roads for v in road['values'] or []]
        for i, road in enumerate(roads):
            if road['values']:
                expression = _in(highway, road['values'])
            else:
                expression = f"{highway} != '' AND NOT {_in(highway, known)}"
            # Listed from major to minor: major roads are drawn on top.
            symbol = _line(road['color'], road['width'], len(roads) - i)
            root.appendChild(_rule(symbol, expression, road['label']))

    if not root.children():
        return None
    renderer = QgsRuleBasedRenderer(root)
    renderer.setUsingSymbolLevels(True)
    return renderer


def _iface():
    try:
        from qgis.utils import iface
        return iface
    except ImportError:
        return None


def apply_renderer(layer, renderer):
    """Main thread only."""
    layer.setRenderer(renderer)
    layer.triggerRepaint()
    iface = _iface()
    if iface and iface.layerTreeView():
        iface.layerTreeView().refreshLayerSymbology(layer.id())


def apply_background(style, project=None):
    """Main thread only."""
    color = QColor(style['background'])
    (project or QgsProject.instance()).setBackgroundColor(color)
    iface = _iface()
    if iface and iface.mapCanvas():
        iface.mapCanvas().setCanvasColor(color)
        iface.mapCanvas().refresh()
