def classFactory(iface):
    from .click_info_plugin import ClickInfoPlugin

    return ClickInfoPlugin(iface)
