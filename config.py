# Application Global Variables
# This module serves as a way to share variables across different
# modules (global variables).

import os
import adsk.core

# Flag that indicates to run in Debug mode or not. When running in Debug mode
# more information is written to the Text Command window. Generally, it's useful
# to set this to True while developing an add-in and set it to False when you
# are ready to distribute it.
DEBUG = True

# Gets the name of the add-in from the name of the folder the py file is in.
# This is used when defining unique internal names for various UI elements 
# that need a unique name. It's also recommended to use a company name as 
# part of the ID to better ensure the ID is unique.
ADDIN_NAME = os.path.basename(os.path.dirname(__file__))
COMPANY_NAME = 'TManiac'

# Palettes
addin_palette_id = f'{COMPANY_NAME}_{ADDIN_NAME}_palette_id'

# FIXME add good comments
design_workspace = 'FusionSolidEnvironment'
tools_tab_id = "ToolsTab"
my_tab_name = None  # Only used if creating a custom Tab


# use any other name to build a new Tab
my_panel_id = ADDIN_NAME
my_panel_name = 'Sizes'
my_panel_after = ''

##############
# some global things
#############

APP = adsk.core.Application.get()
"""
Access to the application
"""

UI = APP.userInterface
"""
The User Interface of the Application
"""

UI_LANG = "de"
"""
The language of the UI

Using gettext localization
Today we have english (en) and german (de)
"""

ADDIN_FOLDER = os.path.dirname(os.path.abspath(__file__))
"""
The path to the addin.
So we can access all inside this
"""

SPLIT_SYMPOL = ' - '
"""
This is a global sympol to split connected strings
"""

PRECISION_SHOWN = 3
"""
Count of digits after point
"""