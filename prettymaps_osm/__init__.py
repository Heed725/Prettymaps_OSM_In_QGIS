def classFactory(iface):
    from .plugin import PrettymapsPlugin
    return PrettymapsPlugin(iface)
