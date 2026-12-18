
from qgis.core import (
    QgsProject,
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsMapLayerType,
    QgsPointXY,
    Qgis
)

from qgis.gui import (
    QgsMapTool,
    QgsVertexMarker
)

from qgis.PyQt.QtCore import Qt, QTimer
from qgis.PyQt.QtGui import (
    QAction,
    QIcon,
    QColor,
    QCursor
)

from qgis.PyQt.QtWidgets import QMessageBox

import os


class ClickInfoMapTool(QgsMapTool):
    """
    Собственный инструмент для получения информации по клику на карте.
    """

    def __init__(self, canvas, plugin):

        super().__init__(canvas)

        self.canvas = canvas
        self.plugin = plugin

        self.setCursor(
            QCursor(Qt.CrossCursor)
        )

    def canvasReleaseEvent(self, event):
        """
        Обработка нажатия мыши на карте.
        """

        if event.button() != Qt.LeftButton:
            return

        point = event.mapPoint()

        self.plugin.process_click(point)


class ClickInfoPlugin:
    """
    Основной класс ClickInfoPlugin.
    """

    def __init__(self, iface):

        self.iface = iface
        self.canvas = iface.mapCanvas()

        self.action = None
        self.map_tool = None

        self.marker_records = []

        self.menu = "Click Info Plugin"

        self.wgs84 = QgsCoordinateReferenceSystem(
            "EPSG:4326"
        )

    def initGui(self):
        """
        Добавление кнопки плагина.
        """

        icon_path = os.path.join(
            os.path.dirname(__file__),
            "icon.png"
        )

        self.action = QAction(
            QIcon(icon_path),
            "Click Info Tool",
            self.iface.mainWindow()
        )

        self.action.setToolTip(
            "Получить координаты и значение растра при клике по карте"
        )

        self.action.triggered.connect(
            self.toggle_tool
        )

        self.iface.addPluginToMenu(
            self.menu,
            self.action
        )

        self.iface.addToolBarIcon(
            self.action
        )

        self.map_tool = ClickInfoMapTool(
            self.canvas,
            self
        )

    def toggle_tool(self):
        """
        Активация или деактивация инструмента.
        """

        if self.canvas.mapTool() == self.map_tool:

            self.canvas.unsetMapTool(
                self.map_tool
            )

            self.canvas.unsetCursor()

            self.iface.messageBar().pushMessage(
                "Click Info",
                "Инструмент отключён.",
                level=Qgis.Info,
                duration=3
            )

        else:

            self.canvas.setMapTool(
                self.map_tool
            )

            self.iface.messageBar().pushMessage(
                "Click Info",
                "Инструмент активирован. Нажмите на карту.",
                level=Qgis.Info,
                duration=5
            )

    def process_click(self, point):
        """
        Получение координат и значения растра.
        """

        project = QgsProject.instance()

        map_crs = self.canvas.mapSettings().destinationCrs()

        map_crs_id = map_crs.authid()

        # Координаты в CRS карты

        x = point.x()
        y = point.y()

        message_lines = []

        message_lines.append(
            "Координаты точки:"
        )

        message_lines.append(
            "X: {:.6f}".format(x)
        )

        message_lines.append(
            "Y: {:.6f}".format(y)
        )

        message_lines.append(
            "CRS карты: " + map_crs_id
        )

        # Преобразование в WGS84

        if map_crs != self.wgs84:

            try:

                transform = QgsCoordinateTransform(
                    map_crs,
                    self.wgs84,
                    project
                )

                wgs_point = transform.transform(
                    QgsPointXY(x, y)
                )

                message_lines.append(
                    "WGS84:"
                )

                message_lines.append(
                    "Долгота: {:.6f}".format(wgs_point.x())
                )

                message_lines.append(
                    "Широта: {:.6f}".format(wgs_point.y())
                )

            except Exception as error:

                message_lines.append(
                    "Ошибка преобразования WGS84: "
                    + str(error)
                )

        # Получение активного слоя

        active_layer = self.iface.activeLayer()

        if active_layer is None:

            message_lines.append(
                "Активный слой не выбран."
            )

        elif active_layer.type() == QgsMapLayerType.RasterLayer:

            try:

                # Преобразование точки в CRS растра

                if active_layer.crs() != map_crs:

                    raster_transform = QgsCoordinateTransform(
                        map_crs,
                        active_layer.crs(),
                        project
                    )

                    raster_point = raster_transform.transform(
                        QgsPointXY(x, y)
                    )

                else:

                    raster_point = QgsPointXY(x, y)

                provider = active_layer.dataProvider()

                sample_result = provider.sample(
                    raster_point,
                    1
                )

                value, ok = sample_result

                if ok:

                    message_lines.append(
                        "Значение первого канала: "
                        + str(value)
                    )

                else:

                    message_lines.append(
                        "В этой точке нет значения растра."
                    )

                message_lines.append(
                    "Растровый слой: "
                    + active_layer.name()
                )

            except Exception as error:

                message_lines.append(
                    "Ошибка чтения растра: "
                    + str(error)
                )

        else:

            message_lines.append(
                "Активный слой не является растровым."
            )

        # Создание маркера

        self.create_marker(
            QgsPointXY(x, y)
        )

        # Отображение уведомления

        message = "\n".join(message_lines)

        self.iface.messageBar().pushMessage(
            "Click Info",
            message,
            level=Qgis.Info,
            duration=10
        )

    def create_marker(self, point):
        """
        Создание маркера, исчезающего через 3 секунды.
        """

        marker = QgsVertexMarker(
            self.canvas
        )

        marker.setCenter(point)

        marker.setColor(
            QColor(255, 0, 0)
        )

        marker.setIconType(
            QgsVertexMarker.ICON_CIRCLE
        )

        marker.setIconSize(15)

        marker.setPenWidth(3)

        timer = QTimer(
            self.iface.mainWindow()
        )

        timer.setSingleShot(True)

        self.marker_records.append(
            (marker, timer)
        )

        def remove_marker():

            try:

                if marker.scene() is not None:

                    marker.scene().removeItem(marker)

            except RuntimeError:
                pass

            self.marker_records = [
                record
                for record in self.marker_records
                if record[0] is not marker
            ]

            timer.deleteLater()

        timer.timeout.connect(
            remove_marker
        )

        timer.start(3000)

    def unload(self):
        """
        Корректное освобождение ресурсов.
        """

        # Деактивация инструмента

        if self.map_tool is not None:

            if self.canvas.mapTool() == self.map_tool:

                self.canvas.unsetMapTool(
                    self.map_tool
                )

                self.canvas.unsetCursor()

            self.map_tool = None

        # Удаление маркеров и таймеров

        for marker, timer in self.marker_records:

            timer.stop()

            try:

                if marker.scene() is not None:

                    marker.scene().removeItem(marker)

            except RuntimeError:
                pass

            timer.deleteLater()

        self.marker_records.clear()

        # Удаление кнопки

        if self.action is not None:

            self.iface.removePluginMenu(
                self.menu,
                self.action
            )

            self.iface.removeToolBarIcon(
                self.action
            )

            self.action.deleteLater()

            self.action = None
