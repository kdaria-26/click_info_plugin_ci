# Лекция 15. Практическое задание

import pytest

from qgis.testing import start_app
from qgis.core import QgsProject
from qgis.gui import QgsMapCanvas
from qgis.PyQt.QtWidgets import QMainWindow


@pytest.fixture(scope="session")
def qgis_app():
    app = start_app()
    return app


@pytest.fixture
def clean_project(qgis_app):

    project = QgsProject.instance()
    project.clear()

    yield project

    project.clear()


class FakeMessageBar:

    def __init__(self):
        self.messages = []

    def pushMessage(
        self,
        title,
        message,
        level=None,
        duration=0
    ):

        self.messages.append(
            (title, message, level, duration)
        )


class FakeIface:

    def __init__(self):

        self.window = QMainWindow()

        self.canvas = QgsMapCanvas(self.window)
        self.canvas.resize(640, 480)

        self.menu_actions = []
        self.toolbar_actions = []

        self.message_bar = FakeMessageBar()

        self.active_layer = None

    def mainWindow(self):
        return self.window

    def mapCanvas(self):
        return self.canvas

    def messageBar(self):
        return self.message_bar

    def activeLayer(self):
        return self.active_layer

    def addPluginToMenu(self, menu, action):
        self.menu_actions.append((menu, action))

    def addToolBarIcon(self, action):
        self.toolbar_actions.append(action)

    def removePluginMenu(self, menu, action):

        self.menu_actions = [
            entry
            for entry in self.menu_actions
            if entry[1] is not action
        ]

    def removeToolBarIcon(self, action):

        self.toolbar_actions = [
            item
            for item in self.toolbar_actions
            if item is not action
        ]


@pytest.fixture
def fake_iface(qgis_app):

    iface = FakeIface()

    yield iface

    iface.window.close()