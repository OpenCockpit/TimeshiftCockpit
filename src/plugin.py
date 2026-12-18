# Copyright (C) 2018-2026 by xcentaurix
# License: GNU General Public License v3.0


import os
from Plugins.Plugin import PluginDescriptor
from Components.config import config
import Screens.InfoBar
from Screens.ServiceScan import ServiceScan
from .__init__ import _
from .Debug import logger
from .Version import VERSION
from .ConfigInit import populateChannelChoices
from .InfoBar import InfoBar, releaseTuners
from .SetupScreen import SetupScreen
from .FileUtils import deleteFiles
from .SkinUtils import loadPluginSkin


loadPluginSkin("TimeshiftOverview")


def openSettings(session, **__):
    logger.info("...")
    session.open(SetupScreen)


def menuHook(menuid, **__):
    # Menu / Setup / Recordings, Playback & Timeshift: next to Recording (weight 10), Playback (12) and Timeshift (15).
    # The id must not be "timeshift_setup": an entry of a plugin with the id of an existing one replaces it.
    if menuid == "rec":
        return [("TimeshiftCockpit", openSettings, "timeshiftcockpit_setup", 16)]
    return []


def hookServiceScan():
    # A service scan allocates a tuner of its own, the timeshifts (which record on the tuners, the one of the live service
    # as well) are stopped before it starts: otherwise the scan fails with "allocating raw channel failed".
    org_init = ServiceScan.__init__

    def init(self, session, scanList):
        releaseTuners()
        org_init(self, session, scanList)

    ServiceScan.__init__ = init


def autoStart(reason, **__):
    if reason == 0:  # startup
        if config.plugins.timeshiftcockpit.enabled.value:
            logger.info("+++ Version: %s starts...", VERSION)
            Screens.InfoBar.InfoBar = InfoBar
            hookServiceScan()
    elif reason == 1:  # shutdown
        logger.info("--- shutdown")
        deleteFiles(os.path.join(
            config.usage.timeshift_path.value, "*Timeshift*"))


def sessionStart(reason, session, **__):  # pylint: disable=unused-argument
    # the list of channels for the fixed channels is built here, not while the plugin is imported (see ConfigInit)
    populateChannelChoices()


def Plugins(**__):
    descriptors = [
        PluginDescriptor(
            where=[
                PluginDescriptor.WHERE_AUTOSTART
            ],
            fnc=autoStart
        ),
        PluginDescriptor(
            where=[
                PluginDescriptor.WHERE_SESSIONSTART
            ],
            fnc=sessionStart
        ),
        PluginDescriptor(
            name="TimeshiftCockpit" + " - " + _("Setup"),
            description=_("Configure timeshift modes and channels"),
            icon="plugin.png",
            where=[
                PluginDescriptor.WHERE_PLUGINMENU,
                PluginDescriptor.WHERE_EXTENSIONSMENU,
            ],
            fnc=openSettings
        ),
        PluginDescriptor(
            name="TimeshiftCockpit",
            description=_("Configure timeshift modes and channels"),
            where=PluginDescriptor.WHERE_MENU,
            needsRestart=False,
            fnc=menuHook
        ),
    ]
    try:
        descriptors += [
            PluginDescriptor(
                where=PluginDescriptor.WHERE_SKINCHANGE,
                fnc=loadPluginSkin
            )
        ]
    except Exception:
        pass

    return descriptors
