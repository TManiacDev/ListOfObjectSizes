import adsk.core, adsk.fusion
import os, math, traceback, csv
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

IS_PROMOTED = True
""" Specify that the command will be promoted to the panel. """
WORKSPACE_ID = config.design_workspace
""" Specify the workspace where the command will be """
PANEL_ID_LIST = config.my_panel_ids
""" 
Specify a list of panels where the command will be grouped.
Each Toolbar Tab has its own panels with unique PANEL_ID.
"""

# to bring in design and user params
design = None
rootComp = None

# Local list of event handlers used to maintain a reference so
# they are not released and garbage collected.
local_handlers = []

class BoxedSizedObject:
    """
    a simple class to hold the data to be shown and saved
    """
    def __init__(self, 
                 name:str, 
                 level: int,
                 length: float,
                 width: float, 
                 height: float):
        self.name = name
        self.level = level
        self.length = length
        self.width = width
        self.height = height
    
boxedSizedObjectsList = []
"""
The list of boxed sized objects to show and save
"""

def componentToBoxedObject(occ: adsk.fusion.Component, level: int) -> BoxedSizedObject:
    """
    converts the autodesk fusion occurrence to a little object

    try to include this to the class below :-/
    """
    occBox = occ.preciseBoundingBox
    if occBox == None:
        occBox = occ.boundingBox
    
    sizes = [ occBox.maxPoint.x-occBox.minPoint.x, 
              occBox.maxPoint.y-occBox.minPoint.y, 
              occBox.maxPoint.z-occBox.minPoint.z]
    sizes.sort(reverse=True)
    boxedobject = BoxedSizedObject(name = occ.name, 
                                   level = level, 
                                   length = sizes[0],
                                   width = sizes[1],
                                   height = sizes[2])
    
    return boxedobject


# Executed when add-in is run.
def start():
    """ 
    add the command to the user interface
    """
    futil.log(f'Icon Folder: {ICON_FOLDER}')


    # ******** Add a button into the UI so the user can run the command. ********

    # Get the target workspace the button will be created in.
    workspace = UI.workspaces.itemById(WORKSPACE_ID)

    for PANEL_ID in PANEL_ID_LIST:
        # Create a command Definition.
        COMMAND_ID = f'{PANEL_ID}_{CMD_ID}'
        cmd_def = UI.commandDefinitions.itemById(COMMAND_ID)
        if cmd_def == None:
            cmd_def = UI.commandDefinitions.addButtonDefinition(COMMAND_ID, CMD_NAME, CMD_Description, ICON_FOLDER)
        
        # Define an event handler for the command created event. It will be called when the button is clicked.
        futil.add_handler(cmd_def.commandCreated, command_created)

        # Get target panel for the command or create the panel if necessary.
        panel = workspace.toolbarPanels.itemById(PANEL_ID)
        if panel is None:
            UI.messageBox('The Panel doesnt exist')
            
            # # Get target toolbar tab for the command and create the tab if necessary.
            # futil.log(f'Search for {TAB_ID} toolbar')
            # toolbar_tab = workspace.toolbarTabs.itemById(TAB_ID)
            # if toolbar_tab is None:
            #     toolbar_tab = workspace.toolbarTabs.add(TAB_ID, TAB_NAME)
            # panel = toolbar_tab.toolbarPanels.add(PANEL_ID, PANEL_NAME, PANEL_AFTER, False)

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
    for PANEL_ID in PANEL_ID_LIST:
        panel = workspace.toolbarPanels.itemById(PANEL_ID)
        COMMAND_ID = f'{PANEL_ID}_{CMD_ID}'
        command_control = panel.controls.itemById(COMMAND_ID)
        if ( command_control ):
            command_cast = adsk.core.CommandControl.cast(command_control)
            command_definition = command_cast.commandDefinition

        # Delete the button command control
            command_control.deleteMe()
        # Delete the command definition
            if command_definition:
                command_definition.deleteMe()

def command_created(args: adsk.core.CommandCreatedEventArgs):
    """ 
    to create the command dialog

    TODO: we need the translation inside this function
    """
    
    futil.log(f'{CMD_NAME} Command Created Event')

    global boxedSizedObjectsList, design, rootComp
    design = adsk.fusion.Design.cast(APP.activeProduct)
    rootComp = design.rootComponent
    boxedSizedObjectsList.clear()
    
    commandInputs = args.command.commandInputs

    selectInp = commandInputs.addSelectionInput('selectComp',
                                                'selectComp',
                                                _('Select Component'))
    selectInp.setSelectionLimits(1, 1) 
    selectInp.addSelectionFilter('RootComponents') 
    selectInp.addSelectionFilter('Occurrences') 
    #  

    boolInp= commandInputs.addBoolValueInput('onlyVisibleObjects', 
                                             _('List visible Cmpnents only'), 
                                             True)

    initSubLevels = 3
    spinInp = commandInputs.addIntegerSpinnerCommandInput('showedLevels', 
                                                          _('How many sublevels should be shown'),
                                                          1,
                                                          10,
                                                          1,
                                                          initSubLevels)

    tableInput = commandInputs.addTableCommandInput('overviewTable',_('Overview'), 5, '1:5:2:2:2' )

    #table.minimumVisibleRows = 5
    #table.columnSpacing = 1
    #table.rowSpacing = 1
    tableInput.tablePresentationStyle = adsk.core.TablePresentationStyles.itemBorderTablePresentationStyle
    
    futil.log(f'Try to find childs')
    futil.log(f'Comp Name: {rootComp.name}')

    add_header_row_to_table(tableInput, 'Component Boxing Dimensions', True)
    rootBox = rootComp.preciseBoundingBox
    rootObj = componentToBoxedObject(rootComp, 0)
    boxedSizedObjectsList.append(rootObj)
    add_row_to_table(tableInput, 
                     'root_id',
                    rootComp.name, 0, 
                    rootBox.maxPoint.x-rootBox.minPoint.x, 
                    rootBox.maxPoint.y-rootBox.minPoint.y, 
                    rootBox.maxPoint.z-rootBox.minPoint.z)
    
    add_row_to_table(tableInput, 
                     'Test_ID',
                    'Test Me with ', rootComp.occurrences.count, 
                    100, 200, 300)
    
    add_childs_to_table(tableInput, rootComp.occurrences)
    
    buttonInp= commandInputs.addBoolValueInput('saveCsv', 
                                             _('Save List as CSV File'),
                                             False)
    buttonInp.isFullWidth = True
    
    futil.add_handler(args.command.execute, command_execute, local_handlers=local_handlers)
    futil.add_handler(args.command.inputChanged, command_input_changed, local_handlers=local_handlers)

    
    
def command_execute(args: adsk.core.CommandEventArgs):
    """
    the OK button was pressed

    This event handler is called when the user clicks the OK button in the command dialog or 
    is immediately called after the created event not command inputs were created for the dialog.
    This event will be skipped if the executePreview returns args.areInputsValid = True  
    """
    # General logging for debug.
    futil.log(f'{CMD_NAME} Command Execute Event')
    inputs = args.command.commandInputs

def command_input_changed(args: adsk.core.InputChangedEventArgs):
    """ 
    This function will be called when the user changes anything in the command dialog.
    """
    changed_input = args.input
    inputs = args.input.parentCommand.commandInputs
    futil.log(f'{CMD_NAME} Input Changed Event fired from a change to {changed_input.id}')

    if changed_input.id == 'saveCsv':
        saveListToFile()

def add_childs_to_table(table_input: adsk.core.TableCommandInput, occurrences: adsk.fusion.Occurrences, level = 0):
    
    global boxedSizedObjectsList
    count_childs_for_id = 0

    for child in occurrences:
        childLevel = level + 1
        
        boxObject = componentToBoxedObject(child.component, childLevel)
        boxedSizedObjectsList.append(boxObject)
        
        childBox = child.preciseBoundingBox
        if childBox == None:
            childBox = child.boundingBox

        levelFill = '-'
        levelUp = f'{levelFill:{levelFill}>{childLevel*2}}'
        rowId = f'{childLevel}_{count_childs_for_id}'
        add_row_to_table(table_input, 
                         rowId,
                         f'{levelUp} {boxObject.name}', 
                         boxObject.level, 
                         boxObject.length, 
                         boxObject.width, 
                         boxObject.height)
        
        childComp = child.component
        if childComp.occurrences != None:
            add_childs_to_table(table_input, childComp.occurrences,childLevel)
        
        count_childs_for_id += 1
            
    
#########################
# table helper functions
#########################        

# Adds a header row to the table.
def add_header_row_to_table(table_input: adsk.core.TableCommandInput, name: str, showFirstHeader: bool = False):
    """
    build up the header of the coordination table
    """
    inputs = adsk.core.CommandInputs.cast(table_input.commandInputs)
    column_names = ['Level', name, 'Length', 'Width', 'Height']

    for i in range(len(column_names)):
        column_name = f'<b>{column_names[i]}</b>'
        if (i == 0) & (showFirstHeader == False):
            text_input = inputs.addTextBoxCommandInput(f'header_{i}', '', '', 1, True)
        else:
            text_input = inputs.addTextBoxCommandInput(f'header_{i}', '', column_name, 1, True)
        table_input.addCommandInput(text_input, 0, i)


# Adds a new row to the table.
def add_row_to_table(table_input: adsk.core.TableCommandInput, row_id:str, name: str, level, length, width, height):
    """
    add a line to the coordination table

    table_input: name the group where the CommandInput and the construction point belongs to
    name: name the position inside the group
    point: the Point3D element holds the coordinate values
    """
    unitsMgr = design.unitsManager
    # Get the CommandInputs object associated with the parent command.
    inputs = adsk.core.CommandInputs.cast(table_input.commandInputs)
    
    futil.log(f'Add Row for {name} is there any ä {name.find('ä')}')

    # Create new command inputs.
    #level_value = adsk.core.ValueInput.createByReal(level)
    level_input = inputs.addTextBoxCommandInput(f'level_input_name_{str(level)}', '', str(level), 1, True)
    #row_name = f'<b>Item {ROW_NUMBER}</b>'
    if (name.find('ä') > 0) | (name.find('ü') > 0) | (name.find('ö') > 0) | (name.find('(') > 0):
        text_input = inputs.addTextBoxCommandInput(f'text_input_name_help', '', name, 1, True)
        name = 'helpMe'
    
    else: 
        text_input = inputs.addTextBoxCommandInput(f'text_input_name_{row_id}', '', name, 1, True)

    x_value = adsk.core.ValueInput.createByReal(length)
    y_value = adsk.core.ValueInput.createByReal(width)
    z_value = adsk.core.ValueInput.createByReal(height)
    x_name = f'{table_input.name}{splitSymbol}{row_id}{splitSymbol}X{splitSymbol}input' # f'{table_input.name}{splitSymbol}{name}{splitSymbol}X{splitSymbol}input'
    y_name = f'{table_input.name}{splitSymbol}{row_id}{splitSymbol}Y{splitSymbol}input'
    z_name = f'{table_input.name}{splitSymbol}{row_id}{splitSymbol}Z{splitSymbol}input'
    xCoordInput = inputs.addValueInput(x_name, 'X Value', unitsMgr.defaultLengthUnits, x_value)
    yCoordInput = inputs.addValueInput(y_name, 'Y Value', unitsMgr.defaultLengthUnits, y_value)
    zCoordInput = inputs.addValueInput(z_name, 'Z Value', unitsMgr.defaultLengthUnits, z_value)
    
    # Add the inputs to the table.
    row = table_input.rowCount
    table_input.addCommandInput(level_input, row, 0)
    table_input.addCommandInput(text_input, row, 1)
    table_input.addCommandInput(xCoordInput, row, 2)
    table_input.addCommandInput(yCoordInput, row, 3)
    table_input.addCommandInput(zCoordInput, row, 4)

    if table_input.rowCount > table_input.maximumVisibleRows:
        table_input.maximumVisibleRows = table_input.rowCount

#####################################################
# file saving functions
#####################################################

def saveListToFile():
    """
    The Save button was pressed
    """
    try:   
        fileDialog = UI.createFileDialog()
        fileDialog.isMultiSelectEnabled = False
        fileDialog.title = "Get the file to read from or the file to save the parameters to"
        fileDialog.filter = 'Text files (*.csv)'
        fileDialog.filterIndex = 0
        dialogResult = fileDialog.showSave()
             
        if dialogResult == adsk.core.DialogResults.DialogOK:
            filename = fileDialog.filename
        else:
            return

        writeObjectListToFile(filename, boxedSizedObjectsList)

    except:
        if UI:
            UI.messageBox('Failed:\n{}'.format(traceback.format_exc())) 

def writeObjectListToFile(filePath, objectList):
    app = adsk.core.Application.get()
                      
    with open(filePath, 'w', newline='') as csvFile:
        csvWriter = csv.writer(csvFile, dialect=csv.excel)
        header = [f'lvl', 'name', f'length', f'width', f'height']
        # numbers are right hand aligned and
        # textes are left hand aligned with an additional space at start
        csvWriter.writerow( [f'{header[0]:>3}', 
                             f' {header[1]:<20}', 
                             f'{header[2]:>10}', 
                             f'{header[3]:>10}', 
                             f'{header[4]:>10}']) 
        for object in objectList:            
            writeObjectToFile(csvWriter, object) 
    
    # get the name of the file without the path    
    partsOfFilePath = filePath.split("/")
    UI.messageBox('Parameters written to ' + partsOfFilePath[-1])       

def writeObjectToFile(csvWriter, object: BoxedSizedObject):
    """
    numbers are right hand aligned and
    textes are left hand aligned with an additional space at start

    fusion uses cm so we must multiply by 10
    """

    csvWriter.writerow([f'{object.level:>3}', 
                        f' {object.name:<20}', 
                        f'{object.length*10:>10.3f}', 
                        f'{object.width*10:>10.3f}', 
                        f'{object.height*10:>10.3f}']) 