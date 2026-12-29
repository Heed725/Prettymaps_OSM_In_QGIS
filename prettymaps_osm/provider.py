from qgis.core import QgsProcessingProvider
from qgis.PyQt.QtGui import QIcon

from .algorithms import ICON, ApplyStyleAlgorithm, DownloadAlgorithm


class PrettymapsProvider(QgsProcessingProvider):
    def id(self):
        return 'prettymaps'

    def name(self):
        return 'Prettymaps OSM'

    def icon(self):
        return QIcon(ICON)

    def loadAlgorithms(self):
        self.addAlgorithm(ApplyStyleAlgorithm())
        self.addAlgorithm(DownloadAlgorithm())
