"""
This file provides the featurestate, used for
the renderable card listviewer.
"""
from __future__ import annotations
from typing import Type, Any, Callable, override

class FeatureState:
    """
    This class provides the variables for the features,
    defining what is possible and what not.
    """

    def __init__(
                    self,
                    group_selection_enabled: bool = True,
                    group_creation_enabled: bool = True,
                    group_deletion_enabled: bool = True,
                    group_importing_enabled: bool =  True,
                    group_searching_enabled: bool = True,
                    group_editing_enabled: bool = True,
                    group_renaming_enabled: bool = True,
                    card_moving_enabled: bool = True,
                    main_list_state_info_panel_shown: bool = True,
                    selection_main_list_state_enabled: bool = True,
                    search_while_typing: bool = True,
                    mouse_wheel_scrolling_enabled: bool = True
                ):

        # all state variables
        self.group_selection_enabled: bool = group_selection_enabled
        self.group_creation_enabled: bool = group_creation_enabled
        self.group_deletion_enabled: bool = group_deletion_enabled
        self.group_importing_enabled: bool = group_importing_enabled
        self.group_searching_enabled: bool = group_searching_enabled
        self.group_editing_enabled: bool = group_editing_enabled
        self.group_renaming_enabled: bool = group_renaming_enabled

        #if card moving is enabled
        self.card_moving_enabled: bool = card_moving_enabled
        # if the info panel for the main list is shown,
        self.main_list_state_info_panel_shown: bool = main_list_state_info_panel_shown
        # info state is always enabled, but if selection is possible
        #this should be true
        self.selection_main_list_state_enabled: bool = selection_main_list_state_enabled
        # if searching while typing is enabled
        self.search_while_typing: bool = search_while_typing
        #if scrolling with the mousewheel is activated
        self.mouse_wheel_scrolling_enabled: bool = mouse_wheel_scrolling_enabled
