import adsk.core, adsk.fusion
import os, math, csv
import xml.etree.ElementTree as xmlElementTree
from ...lib import fusionAddInUtils as futil
from ... import config

# Resource location for command icons, here we assume a sub folder in this directory named "resources".
COMMAND_FOLDER = os.path.dirname(os.path.abspath(__file__))
RES_FOLDER = os.path.join(COMMAND_FOLDER, 'resources', '')
ICON_FOLDER = os.path.join(RES_FOLDER, 'icons', '')

COMMAND_ENTRY = os.path.basename(COMMAND_FOLDER)

futil.log(f' Command Entry: {COMMAND_ENTRY}')

############################
# translation
import gettext

gettext.bindtextdomain("commandText, locales")
gettext.textdomain("commandText")

LANG_FOLDER = os.path.join(RES_FOLDER, 'locales', '')
lang = gettext.translation("commandText", localedir=LANG_FOLDER, fallback=True, languages=[config.UI_LANG])
#lang = gettext.translation("messages", localedir=LANG_FOLDER, languages=[config.UI_LANG])
lang.install()

_ = lang.gettext
"""
function mapping for the translation
"""

# we need a special non ASCI character to have utf-8
umlaute = _('Ähm')

splitSymbol = config.SPLIT_SYMPOL

###############################
# Globals 
APP = config.APP
""" The object to access the application """

UI = config.UI
""" The object to access the user interface of the application """

# TODO *** Specify the command identity information. ***
CMD_ID = f'{config.COMPANY_NAME}_{config.ADDIN_NAME}_{COMMAND_ENTRY}'
CMD_NAME = _('List of object sizes')
CMD_Description = _('Show a list with the boxed sizes of all (or selected) elements')

# Specify that the command will be promoted to the panel.
IS_PROMOTED = True
# TODO *** Define the location where the command button will be created. ***
# This is done by specifying the workspace, the tab, and the panel, and the 
# command it will be inserted beside. Not providing the command to position it
# will insert it at the end.
#  WORKSPACE_ID = 'FusionSolidEnvironment'

WORKSPACE_ID = config.design_workspace
TAB_ID = config.tools_tab_id
TAB_NAME = config.my_tab_name

PANEL_ID = config.my_panel_id
PANEL_NAME = config.my_panel_name
PANEL_AFTER = config.my_panel_after

# to bring in design and user params
design = adsk.fusion.Design.cast(APP.activeProduct)
userParams = design.userParameters
rootComp = design.rootComponent
unitsMgr = design.unitsManager

# Executed when add-in is run.
def start():
    """ 
    add the command to the user interface
    """
    futil.log(f'Icon Folder: {ICON_FOLDER}')
    # Create a command Definition.
    cmd_def = UI.commandDefinitions.addButtonDefinition(CMD_ID, CMD_NAME, CMD_Description, ICON_FOLDER)

    # Define an event handler for the command created event. It will be called when the button is clicked.
    futil.add_handler(cmd_def.commandCreated, command_created)

    # ******** Add a button into the UI so the user can run the command. ********

    # Get the target workspace the button will be created in.
    workspace = UI.workspaces.itemById(WORKSPACE_ID)

    # Get target toolbar tab for the command and create the tab if necessary.
    toolbar_tab = workspace.toolbarTabs.itemById(TAB_ID)
    if toolbar_tab is None:
        UI.messageBox('Create new Toolbar Tab')
        toolbar_tab = workspace.toolbarTabs.add(TAB_ID, TAB_NAME)

    # Get target panel for the command or create the panel if necessary.
    panel = workspace.toolbarPanels.itemById(PANEL_ID)
    if panel is None:
        panel = toolbar_tab.toolbarPanels.add(PANEL_ID, PANEL_NAME, PANEL_AFTER, False)

    # Create the button command control in the UI after the specified existing command.
    #control = panel.controls.addCommand(cmd_def, COMMAND_BESIDE_ID, False)
    control = panel.controls.addCommand(cmd_def)

    # Specify if the command is promoted to the main toolbar. 
    control.isPromoted = IS_PROMOTED


# Executed when add-in is stopped.
def stop():
    """ 
    remove the command from user interface
    """
    # Get the various UI elements for this command
    workspace = UI.workspaces.itemById(WORKSPACE_ID)
    panel = workspace.toolbarPanels.itemById(PANEL_ID)
    command_control = panel.controls.itemById(CMD_ID)
    if ( command_control ):
        command_cast = adsk.core.CommandControl.cast(command_control)
        command_definition = command_cast.commandDefinition

    # Delete the button command control
        command_control.deleteMe()
    # Delete the command definition
        if command_definition:
            command_definition.deleteMe()

def command_created():
    pass