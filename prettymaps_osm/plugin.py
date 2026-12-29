from qgis.core import QgsApplication, QgsVectorLayer, QgsWkbTypes
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAction

from .algorithms import ICON
from .provider import PrettymapsProvider
from .styler import line_renderer, polygon_renderer
from .styles import STYLES

MENU = 'Prettymaps OSM'


class PrettymapsPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.provider = None
        self.actions = []

    def initProcessing(self):
        self.provider = PrettymapsProvider()
        QgsApplication.processingRegistry().addProvider(self.provider)

    def initGui(self):
        self.initProcessing()
        self._add_action('Style OSM layers…', self.open_style, toolbar=True)
        self._add_action('Download OSM data and style it…', self.open_download)

    def _add_action(self, text, slot, toolbar=False):
        action = QAction(QIcon(ICON), text, self.iface.mainWindow())
        action.triggered.connect(slot)
        self.iface.addPluginToMenu(MENU, action)
        if toolbar:
            self.iface.addToolBarIcon(action)
        self.actions.append((action, toolbar))

    def unload(self):
        for action, toolbar in self.actions:
            self.iface.removePluginMenu(MENU, action)
            if toolbar:
                self.iface.removeToolBarIcon(action)
            action.deleteLater()
        self.actions = []
        if self.provider:
            QgsApplication.processingRegistry().removeProvider(self.provider)
            self.provider = None

    def open_style(self):
        import processing
        parameters = {}
        # Preselect the topmost layers that hold OSM tags.
        for layer in self.iface.mapCanvas().layers():
            if not isinstance(layer, QgsVectorLayer):
                continue
            kind = layer.geometryType()
            if kind == QgsWkbTypes.PolygonGeometry and polygon_renderer(layer, STYLES[0]):
                parameters.setdefault('POLYGON_LAYER', layer.id())
            elif kind == QgsWkbTypes.LineGeometry and line_renderer(layer, STYLES[0]):
                parameters.setdefault('LINE_LAYER', layer.id())
        processing.execAlgorithmDialog('prettymaps:applystyle', parameters)

    def open_download(self):
        import processing
        parameters = {}
        canvas = self.iface.mapCanvas()
        crs = canvas.mapSettings().destinationCrs()
        if canvas.layerCount() and crs.isValid():
            c = canvas.center()
            parameters['CENTER'] = f'{c.x()},{c.y()} [{crs.authid()}]'
        processing.execAlgorithmDialog('prettymaps:downloadandstyle', parameters)
