# Application Global Variables
# This module serves as a way to share variables across different
# modules (global variables).

import os
import adsk.core

MAX_RECURSION_DEPTH = 10
"""
We use a recursion to show child occurrences.
This global number will limit the possible recursion depth.
"""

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
""" Specify the workspace where the command will be """
tools_tab_ids = None
my_tab_name = None  # Only used if creating a custom Tab


# use any other name to build a new Tab
my_panel_ids = ['InspectPanel','ToolsInspectPanel']
""" 
Specify a list of panels where the command will be grouped.
Each Toolbar Tab has its own panels with unique PANEL_ID.
Keep the list empty to create a new panel.
"""
my_panel_name = None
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