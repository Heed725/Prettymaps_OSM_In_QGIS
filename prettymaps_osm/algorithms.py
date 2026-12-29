import os

from qgis.core import (QgsCoordinateReferenceSystem, QgsFeature, QgsFeatureSink,
                       QgsFields, QgsProcessing, QgsProcessingAlgorithm,
                       QgsProcessingException, QgsProcessingLayerPostProcessorInterface,
                       QgsProcessingParameterBoolean, QgsProcessingParameterDefinition,
                       QgsProcessingParameterEnum, QgsProcessingParameterFeatureSink,
                       QgsProcessingParameterNumber, QgsProcessingParameterPoint,
                       QgsProcessingParameterString, QgsProcessingParameterVectorLayer)
from qgis.PyQt.QtGui import QIcon

from . import overpass
from .styler import (apply_background, apply_renderer, line_renderer,
                     polygon_renderer)
from .styles import STYLE_NAMES, STYLES

ICON = os.path.join(os.path.dirname(__file__), 'icon.svg')


class _Base(QgsProcessingAlgorithm):
    STYLE = 'STYLE'
    BACKGROUND = 'BACKGROUND'

    def icon(self):
        return QIcon(ICON)

    def createInstance(self):
        return type(self)()

    def _add_style_parameters(self):
        self.addParameter(QgsProcessingParameterEnum(
            self.STYLE, 'Style', options=STYLE_NAMES, defaultValue=0))

    def _add_background_parameter(self):
        self.addParameter(QgsProcessingParameterBoolean(
            self.BACKGROUND, 'Set the map background colour to match',
            defaultValue=True))


class ApplyStyleAlgorithm(_Base):
    POLYGON_LAYER = 'POLYGON_LAYER'
    LINE_LAYER = 'LINE_LAYER'

    def name(self):
        return 'applystyle'

    def displayName(self):
        return 'Style OSM layers'

    def shortHelpString(self):
        return ('Applies a prettymaps-inspired style to OSM layers already in your '
                'project. Choose a polygon layer, a line layer, or both.\n\n'
                'Works with layers from QuickOSM, Overpass Turbo, or .osm and .pbf '
                'files. Layers need OSM tag columns such as building, landuse, '
                'natural, leisure and highway.\n\n'
                "This replaces each layer's current style.")

    def flags(self):
        # Changing a layer's style is only safe in the main thread.
        return super().flags() | QgsProcessingAlgorithm.FlagNoThreading

    def initAlgorithm(self, config=None):
        self._add_style_parameters()
        self.addParameter(QgsProcessingParameterVectorLayer(
            self.POLYGON_LAYER, 'Polygon layer (buildings, parks, water)',
            [QgsProcessing.TypeVectorPolygon], optional=True))
        self.addParameter(QgsProcessingParameterVectorLayer(
            self.LINE_LAYER, 'Line layer (streets, railways)',
            [QgsProcessing.TypeVectorLine], optional=True))
        self._add_background_parameter()

    def processAlgorithm(self, parameters, context, feedback):
        style = STYLES[self.parameterAsEnum(parameters, self.STYLE, context)]
        jobs = []
        for key, build in ((self.POLYGON_LAYER, polygon_renderer),
                           (self.LINE_LAYER, line_renderer)):
            layer = self.parameterAsVectorLayer(parameters, key, context)
            if layer is None:
                continue
            renderer = build(layer, style)
            if renderer is None:
                raise QgsProcessingException(
                    f'"{layer.name()}" has no OSM tag columns this style can use '
                    '(for example building, landuse or highway).')
            jobs.append((key, layer, renderer))
        if not jobs:
            raise QgsProcessingException('Choose a polygon layer, a line layer, or both.')

        results = {}
        for key, layer, renderer in jobs:
            apply_renderer(layer, renderer)
            feedback.pushInfo(f'Styled "{layer.name()}" with {style["name"]}')
            results[key] = layer.id()
        if self.parameterAsBoolean(parameters, self.BACKGROUND, context):
            apply_background(style, context.project())
        return results


class _StyleOnLoad(QgsProcessingLayerPostProcessorInterface):
    """Styles a downloaded layer once QGIS has added it (in the main thread)."""

    _alive = []  # QGIS doesn't own these, so Python must keep them

    def __init__(self, build, style, background):
        super().__init__()
        self.build, self.style, self.background = build, style, background
        self._alive.append(self)

    def postProcessLayer(self, layer, context, feedback):
        renderer = self.build(layer, self.style)
        if renderer:
            apply_renderer(layer, renderer)
        if self.background:
            apply_background(self.style, context.project())


class DownloadAlgorithm(_Base):
    CENTER = 'CENTER'
    RADIUS = 'RADIUS'
    SERVER = 'SERVER'
    POLYGONS = 'POLYGONS'
    LINES = 'LINES'

    def name(self):
        return 'downloadandstyle'

    def displayName(self):
        return 'Download OSM data and style it'

    def shortHelpString(self):
        return ('Downloads buildings, streets, green areas and water around a point '
                'from OpenStreetMap, then adds them to the project already styled.\n\n'
                'A radius of 1000 to 3000 m suits most towns. Large radii in dense '
                'cities can time out.\n\n'
                'Data © OpenStreetMap contributors (ODbL). Credit them on any map '
                'you publish.')

    def initAlgorithm(self, config=None):
        self.addParameter(QgsProcessingParameterPoint(self.CENTER, 'Centre of the map'))
        self.addParameter(QgsProcessingParameterNumber(
            self.RADIUS, 'Radius (metres)', QgsProcessingParameterNumber.Integer,
            defaultValue=1100, minValue=50, maxValue=20000))
        self._add_style_parameters()
        self._add_background_parameter()
        server = QgsProcessingParameterString(
            self.SERVER, 'Overpass server', defaultValue=overpass.DEFAULT_SERVER)
        server.setFlags(server.flags() | QgsProcessingParameterDefinition.FlagAdvanced)
        self.addParameter(server)
        # Polygons first, so that lines are added above them.
        self.addParameter(QgsProcessingParameterFeatureSink(
            self.POLYGONS, 'OSM polygons', QgsProcessing.TypeVectorPolygon))
        self.addParameter(QgsProcessingParameterFeatureSink(
            self.LINES, 'OSM lines', QgsProcessing.TypeVectorLine))

    def processAlgorithm(self, parameters, context, feedback):
        style = STYLES[self.parameterAsEnum(parameters, self.STYLE, context)]
        radius = self.parameterAsInt(parameters, self.RADIUS, context)
        background = self.parameterAsBoolean(parameters, self.BACKGROUND, context)
        server = self.parameterAsString(parameters, self.SERVER, context).strip()
        center = self.parameterAsPoint(parameters, self.CENTER, context,
                                       QgsCoordinateReferenceSystem('EPSG:4326'))
        if not (-90 <= center.y() <= 90 and -180 <= center.x() <= 180):
            raise QgsProcessingException('The centre is not a valid place on Earth. '
                                         'Check its coordinate system.')

        query = overpass.build_query(style, center.y(), center.x(), radius,
                                     overpass.server_timeout())
        feedback.pushInfo('Overpass query:')
        feedback.pushCommandInfo(query)
        path = overpass.fetch(server, query, feedback)
        if path is None:
            return {}
        feedback.setProgress(60)

        polygons, lines = overpass.read_layers(path)
        if not polygons.featureCount() and not lines.featureCount():
            raise QgsProcessingException('OpenStreetMap has nothing to draw here. '
                                         'Check the centre or use a larger radius.')
        results = {}
        for key, layer, build, order in (
                (self.POLYGONS, polygons, polygon_renderer, 0),
                (self.LINES, lines, line_renderer, 1)):
            results[key] = self._save(key, layer, parameters, context, feedback)
            if context.willLoadLayerOnCompletion(results[key]):
                details = context.layerToLoadOnCompletionDetails(results[key])
                details.setPostProcessor(_StyleOnLoad(build, style, background))
                if hasattr(details, 'layerSortKey'):
                    details.layerSortKey = order
        return results

    def _save(self, key, layer, parameters, context, feedback):
        """Copy to the output, giving each polygon a single osm_id column."""
        names = [n for n in layer.fields().names() if n not in ('fid', 'osm_way_id')]
        fields = QgsFields()
        for name in names:
            fields.append(layer.fields().field(name))
        sink, dest = self.parameterAsSink(parameters, key, context, fields,
                                          layer.wkbType(), layer.crs())
        if sink is None:
            raise QgsProcessingException(self.invalidSinkError(parameters, key))
        has_way_id = 'osm_way_id' in layer.fields().names()
        for source in layer.getFeatures():
            if feedback.isCanceled():
                break
            feature = QgsFeature(fields)
            feature.setGeometry(source.geometry())
            feature.setAttributes([source[n] for n in names])
            if has_way_id and not feature['osm_id']:
                feature['osm_id'] = source['osm_way_id']
            sink.addFeature(feature, QgsFeatureSink.FastInsert)
        feedback.pushInfo(f'{layer.featureCount()} {key.lower()}')
        return dest
