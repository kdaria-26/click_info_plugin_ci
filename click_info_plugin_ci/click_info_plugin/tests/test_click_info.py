# Лекция 15. Практическое задание

import os
import tempfile

import pytest

from qgis.core import (
    Qgis,
    QgsProject,
    QgsPointXY,
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsVectorLayer,
    QgsRasterLayer
)

from qgis.PyQt.QtCore import Qt

from click_info_plugin.click_info_plugin import (
    ClickInfoPlugin,
    ClickInfoMapTool
)


class FakeMouseEvent:

    def __init__(
        self,
        button=Qt.LeftButton,
        point=None
    ):

        self._button = button

        self._point = (
            point
            if point is not None
            else QgsPointXY(100, 100)
        )

    def button(self):
        return self._button

    def mapPoint(self):
        return self._point


def get_messages(iface):

    return "\n".join(
        item[1]
        for item in iface.message_bar.messages
    )


# Тест 1. Инициализация плагина

def test_init_gui_creates_action(fake_iface, clean_project):

    plugin = ClickInfoPlugin(fake_iface)

    plugin.initGui()

    assert plugin.action is not None

    assert plugin.action.text() == "Click Info Tool"

    assert "Получить координаты" in plugin.action.toolTip()

    assert len(fake_iface.menu_actions) == 1

    assert fake_iface.toolbar_actions == [
        plugin.action
    ]

    plugin.unload()


# Тест 2. Активация и деактивация инструмента

def test_toggle_tool(fake_iface, clean_project):

    plugin = ClickInfoPlugin(fake_iface)

    plugin.initGui()

    plugin.toggle_tool()

    assert fake_iface.mapCanvas().mapTool() is plugin.map_tool

    plugin.toggle_tool()

    assert fake_iface.mapCanvas().mapTool() is not plugin.map_tool

    assert len(fake_iface.message_bar.messages) == 2

    assert "отключён" in get_messages(fake_iface)

    plugin.unload()


# Тест 3. Создание собственного инструмента карты

def test_map_tool_initialization(fake_iface, clean_project):

    plugin = ClickInfoPlugin(fake_iface)

    plugin.initGui()

    assert isinstance(
        plugin.map_tool,
        ClickInfoMapTool
    )

    assert plugin.map_tool.canvas is fake_iface.mapCanvas()

    assert plugin.map_tool.plugin is plugin

    plugin.unload()


# Тест 4. Обработка щелчка левой кнопкой мыши

def test_left_click_processes_coordinates(fake_iface, clean_project):

    plugin = ClickInfoPlugin(fake_iface)

    plugin.initGui()

    plugin.toggle_tool()

    point = QgsPointXY(37.6, 55.7)

    event = FakeMouseEvent(
        Qt.LeftButton,
        point
    )

    plugin.map_tool.canvasReleaseEvent(event)

    messages = get_messages(fake_iface)

    assert "Координаты точки:" in messages

    assert "X: 37.600000" in messages

    assert "Y: 55.700000" in messages

    assert len(plugin.marker_records) == 1

    plugin.unload()


# Тест 5. Игнорирование щелчка правой кнопкой мыши

def test_right_click_is_ignored(fake_iface, clean_project):

    plugin = ClickInfoPlugin(fake_iface)

    plugin.initGui()

    event = FakeMouseEvent(
        Qt.RightButton,
        QgsPointXY(10, 20)
    )

    plugin.map_tool.canvasReleaseEvent(event)

    assert fake_iface.message_bar.messages == []

    assert plugin.marker_records == []

    plugin.unload()


# Тест 6. Преобразование координат EPSG:3857 в WGS84

def test_coordinate_conversion_to_wgs84(fake_iface, clean_project):

    project = QgsProject.instance()

    source_crs = QgsCoordinateReferenceSystem(
        "EPSG:3857"
    )

    destination_crs = QgsCoordinateReferenceSystem(
        "EPSG:4326"
    )

    fake_iface.mapCanvas().setDestinationCrs(
        source_crs
    )

    transform = QgsCoordinateTransform(
        destination_crs,
        source_crs,
        project
    )

    original_point = QgsPointXY(
        37.6,
        55.7
    )

    mercator_point = transform.transform(
        original_point
    )

    plugin = ClickInfoPlugin(fake_iface)

    plugin.initGui()

    plugin.process_click(mercator_point)

    messages = get_messages(fake_iface)

    assert "WGS84:" in messages

    assert "Долгота:" in messages

    assert "Широта:" in messages

    plugin.unload()


# Тест 7. Работа при CRS карты EPSG:4326

def test_wgs84_coordinates_are_not_transformed_again(
    fake_iface,
    clean_project
):

    fake_iface.mapCanvas().setDestinationCrs(
        QgsCoordinateReferenceSystem("EPSG:4326")
    )

    plugin = ClickInfoPlugin(fake_iface)

    plugin.initGui()

    plugin.process_click(
        QgsPointXY(37.6, 55.7)
    )

    messages = get_messages(fake_iface)

    assert "CRS карты: EPSG:4326" in messages

    assert "WGS84:" not in messages

    plugin.unload()


# Тест 8. Обработка отсутствия активного слоя

def test_click_without_active_layer(fake_iface, clean_project):

    plugin = ClickInfoPlugin(fake_iface)

    plugin.initGui()

    plugin.process_click(
        QgsPointXY(10, 20)
    )

    messages = get_messages(fake_iface)

    assert "Активный слой не выбран." in messages

    plugin.unload()


# Тест 9. Обработка векторного активного слоя

def test_click_with_vector_layer(fake_iface, clean_project):

    vector_layer = QgsVectorLayer(
        "Point?crs=EPSG:3857",
        "test_points",
        "memory"
    )

    assert vector_layer.isValid()

    fake_iface.active_layer = vector_layer

    fake_iface.mapCanvas().setDestinationCrs(
        QgsCoordinateReferenceSystem("EPSG:3857")
    )

    plugin = ClickInfoPlugin(fake_iface)

    plugin.initGui()

    plugin.process_click(
        QgsPointXY(10, 20)
    )

    messages = get_messages(fake_iface)

    assert "Активный слой не является растровым." in messages

    plugin.unload()


# Тест 10. Чтение значения растрового пикселя

def test_click_with_raster_layer(fake_iface, clean_project):

    import numpy as np
    from osgeo import gdal, osr

    temp_file = tempfile.NamedTemporaryFile(
        suffix=".tif",
        delete=False
    )

    raster_path = temp_file.name

    temp_file.close()

    dataset = gdal.GetDriverByName("GTiff").Create(
        raster_path,
        10,
        10,
        1,
        gdal.GDT_Float32
    )

    dataset.SetGeoTransform(
        (-500, 100, 0, 500, 0, -100)
    )

    spatial_ref = osr.SpatialReference()
    spatial_ref.ImportFromEPSG(3857)

    dataset.SetProjection(
        spatial_ref.ExportToWkt()
    )

    band = dataset.GetRasterBand(1)

    band.WriteArray(
        np.full(
            (10, 10),
            42,
            dtype=np.float32
        )
    )

    dataset.FlushCache()
    dataset = None

    raster_layer = QgsRasterLayer(
        raster_path,
        "test_raster",
        "gdal"
    )

    assert raster_layer.isValid()

    fake_iface.active_layer = raster_layer

    fake_iface.mapCanvas().setDestinationCrs(
        QgsCoordinateReferenceSystem("EPSG:3857")
    )

    plugin = ClickInfoPlugin(fake_iface)

    plugin.initGui()

    plugin.process_click(
        QgsPointXY(-450, 450)
    )

    messages = get_messages(fake_iface)

    assert "Значение первого канала:" in messages

    assert "42" in messages

    assert "test_raster" in messages

    plugin.unload()

    del raster_layer

    try:
        os.remove(raster_path)
    except PermissionError:
        pass


# Тест 11. Удаление маркера по таймеру

def test_marker_timeout_removes_marker(fake_iface, clean_project):

    plugin = ClickInfoPlugin(fake_iface)

    plugin.initGui()

    plugin.create_marker(
        QgsPointXY(10, 20)
    )

    assert len(plugin.marker_records) == 1

    marker, timer = plugin.marker_records[0]

    assert timer.isActive()

    timer.timeout.emit()

    assert plugin.marker_records == []

    plugin.unload()


# Тест 12. Выгрузка плагина

def test_unload_removes_all_actions(fake_iface, clean_project):

    plugin = ClickInfoPlugin(fake_iface)

    plugin.initGui()

    plugin.toggle_tool()

    plugin.create_marker(
        QgsPointXY(10, 20)
    )

    timer = plugin.marker_records[0][1]

    assert len(fake_iface.menu_actions) == 1

    assert len(fake_iface.toolbar_actions) == 1

    plugin.unload()

    assert plugin.action is None

    assert plugin.map_tool is None

    assert plugin.marker_records == []

    assert not timer.isActive()

    assert fake_iface.menu_actions == []

    assert fake_iface.toolbar_actions == []