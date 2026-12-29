"""Builds the Overpass query and turns the reply into QGIS-readable layers."""

import os
from urllib.parse import quote

from osgeo import gdal
from qgis.core import (QgsBlockingNetworkRequest, QgsNetworkAccessManager,
                       QgsProcessingException, QgsProcessingUtils, QgsVectorLayer)
from qgis.PyQt.QtCore import QUrl
from qgis.PyQt.QtNetwork import QNetworkRequest

DEFAULT_SERVER = 'https://overpass-api.de/api/interpreter'
OSMCONF = os.path.join(os.path.dirname(__file__), 'osmconf.ini')


def build_query(style, lat, lon, radius, timeout):
    """Ask only for tags the chosen style draws."""
    around = f'(around:{radius},{lat:.6f},{lon:.6f})'
    tags = {}
    for area in style['areas']:
        for key, values in area['tags'].items():
            tags.setdefault(key, set()).update(values)
    tags.pop('highway', None)  # every highway is requested below

    parts = []
    for key in sorted(tags):
        pattern = '|'.join(sorted(tags[key]))
        parts.append(f'  wr["{key}"~"^({pattern})$"]{around};')
    parts.append(f'  wr["building"]{around};')
    parts.append(f'  wr["highway"]{around};')
    if style['railway']:
        parts.append(f'  way["railway"]{around};')
    return '[out:xml][timeout:{}];\n(\n{}\n);\n(._;>;);\nout body;'.format(
        timeout, '\n'.join(parts))


def server_timeout():
    """Seconds, kept just under QGIS's own network timeout."""
    return max(25, min(180, QgsNetworkAccessManager.timeout() // 1000 - 5))


def fetch(server, query, feedback):
    """Download to a temporary .osm file and return its path."""
    request = QNetworkRequest(QUrl(server))
    request.setRawHeader(b'Content-Type', b'application/x-www-form-urlencoded')
    blocking = QgsBlockingNetworkRequest()
    blocking.post(request, ('data=' + quote(query)).encode(), True, feedback)
    if feedback.isCanceled():
        return None

    reply = blocking.reply()
    code = reply.attribute(QNetworkRequest.Attribute.HttpStatusCodeAttribute)
    if code in (429, 504):
        raise QgsProcessingException(
            f'The Overpass server is busy (HTTP {code}). Wait a minute and try '
            'again, use a smaller radius, or set another server under Advanced.')
    if blocking.errorMessage():
        raise QgsProcessingException(f'Download failed: {blocking.errorMessage()}')

    content = bytes(reply.content())
    if b'<osm' not in content[:2000]:
        raise QgsProcessingException('The server did not return OSM data. '
                                     'Check the Overpass server address.')
    # Overpass reports a timeout or full memory inside a normal HTTP 200 reply.
    if b'<remark>' in content[-2000:] and b'error' in content[-2000:]:
        raise QgsProcessingException('Overpass could not finish the query. '
                                     'Try a smaller radius.')
    path = QgsProcessingUtils.generateTempFilename('prettymaps.osm')
    with open(path, 'wb') as f:
        f.write(content)
    return path


def _convert(osm_path, layer_name, where=None):
    out = QgsProcessingUtils.generateTempFilename(f'{layer_name}.gpkg')
    source = gdal.OpenEx(osm_path, gdal.OF_VECTOR, allowed_drivers=['OSM'],
                         open_options=[f'CONFIG_FILE={OSMCONF}'])
    if source is None:
        raise QgsProcessingException('The downloaded OSM file could not be read.')
    result = gdal.VectorTranslate(out, source, format='GPKG', layers=[layer_name],
                                  where=where)
    if result is None:
        raise QgsProcessingException('The downloaded OSM file could not be converted.')
    del result, source  # closes the files
    layer = QgsVectorLayer(f'{out}|layername={layer_name}', layer_name, 'ogr')
    if not layer.isValid():
        raise QgsProcessingException('The converted OSM data could not be opened.')
    return layer


def read_layers(osm_path):
    return (_convert(osm_path, 'multipolygons'),
            _convert(osm_path, 'lines', 'highway IS NOT NULL OR railway IS NOT NULL'))
