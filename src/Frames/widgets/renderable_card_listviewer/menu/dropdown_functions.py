"""
Handles the dropdown menu in RenderableCardListviewer.
"""
from __future__ import annotations
from typing import Type, Callable, Any, override, TYPE_CHECKING

import pygame

from constants import Colors

from cardgroup import Cardgroup
from Frames.frame import Frame
from Frames.widgets.scrollable_dropdown_menu import ScrollableDropdownMenu

from Frames.widgets.renderable_card_listviewer.states import *
from Frames.widgets.renderable_card_listviewer.menu.menu_options import MENU_OPTIONS
from Frames.widgets.renderable_card_listviewer.sorting_functions import SortingFunctions

if TYPE_CHECKING:

    from constants import id_t
    from Frames.widgets.scrollable_dropdown_menu import (
                                                            scrollable_option_trace_element_t,
                                                            scrollable_option_trace_t,
                                                            scrollable_tuple_options_t,
                                                            scrollable_dropdown_options_t
                                                        )
    from cardgroup import (group_t, cardorder_t, cardlist_t)


def create_dropdown_menu_dict(rclv: RenderableCardListviewer) -> scrollable_tuple_options_t:
    """
    Creates the tuple options for the own dropdown menu.
    """

    mdict = {
        ScrollableDropdownMenu.N_OPTIONS_SHOWN_KEY: MENU_OPTIONS.SHOWN_AMOUNT
    }

    groups_dict = {
                    (G,): None for G in rclv.groups.keys()
                    if G != ScrollableDropdownMenu.N_OPTIONS_SHOWN_KEY
                    }
    # dropdown dict with all current groups shown

    if len(groups_dict) > 0:

        if rclv.group_feature_state.group_selection_enabled:

            selection_groups_dict = groups_dict.copy()
            selection_groups_dict[ScrollableDropdownMenu.N_OPTIONS_SHOWN_KEY] = MENU_OPTIONS.SELECT_GROUP_OPTIONS_SHOWN_AMOUNT
            mdict[MENU_OPTIONS.SELECT_GROUP_OPTION_KEY] = selection_groups_dict

        if rclv.group_feature_state.group_deletion_enabled:

            deletion_group_dict = groups_dict.copy()
            deletion_group_dict[ScrollableDropdownMenu.N_OPTIONS_SHOWN_KEY] = MENU_OPTIONS.DELETE_GROUP_OPTIONS_SHOWN_AMOUNT
            mdict[MENU_OPTIONS.DELETE_GROUP_OPTION_KEY] = deletion_group_dict

        if rclv.group_feature_state.group_importing_enabled:

            importing_group_dict = groups_dict.copy()
            importing_group_dict[ScrollableDropdownMenu.N_OPTIONS_SHOWN_KEY] = MENU_OPTIONS.IMPORT_GROUP_OPTIONS_SHOWN_AMOUNT
            mdict[MENU_OPTIONS.IMPORT_GROUP_OPTION_KEY] = importing_group_dict

    if rclv.group_feature_state.group_searching_enabled:

        mdict[MENU_OPTIONS.START_SEARCH_KEY] = None

    if rclv.group_feature_state.group_creation_enabled:

        mdict[MENU_OPTIONS.CREATE_GROUP_OPTION_KEY] = None

    # sorting types
    sorting_options_dict = {
        MENU_OPTIONS.RANDOMIZED_SORTING: None,
        MENU_OPTIONS.NAME_DESCENDING_SORTING: None,
        MENU_OPTIONS.NAME_ASCENDING_SORTING: None,
        ScrollableDropdownMenu.N_OPTIONS_SHOWN_KEY: MENU_OPTIONS.SORTING_OPTIONS_SHOWN_AMOUNT
    }

    if rclv.main_list_view_state == SHOW_WITH_AMOUNT:

        sorting_options_dict[MENU_OPTIONS.AMOUNT_DESCENDING_SORTING] = None
        sorting_options_dict[MENU_OPTIONS.AMOUNT_ASCENDING_SORTING] = None

    mdict[MENU_OPTIONS.SORTING_OPTION_KEY] = sorting_options_dict

    # display types
    display_options_dict = {
        MENU_OPTIONS.SHOW_EACH_CARD_DISPLAY_TYPE: None,
        MENU_OPTIONS.SHOW_WITH_AMOUNT_DISPLAY_TYPE: None
    }

    if rclv.main_list_view_state == SHOW_EACH_CARD:
        del display_options_dict[MENU_OPTIONS.SHOW_EACH_CARD_DISPLAY_TYPE]
    elif rclv.main_list_view_state == SHOW_WITH_AMOUNT:
        del display_options_dict[MENU_OPTIONS.SHOW_WITH_AMOUNT_DISPLAY_TYPE]

    if len(display_options_dict) > 0:

        display_options_dict[ScrollableDropdownMenu.N_OPTIONS_SHOWN_KEY] = MENU_OPTIONS.DISPLAY_OPTIONS_SHOWN_AMOUNT
        mdict[MENU_OPTIONS.DISPLAY_TYPE_KEY] = display_options_dict

    # main list states
    main_list_state_dict = {}

    if rclv.group_feature_state.main_list_state_info_panel_shown:

        if rclv.palette.main_list_state_info_panel_shown:

            main_list_state_dict[MENU_OPTIONS.HIDE_MAIN_LIST_STATE_KEY] = None

        else:

            main_list_state_dict[MENU_OPTIONS.SHOW_MAIN_LIST_STATE_KEY] = None

    if len(main_list_state_dict) > 0:

        main_list_state_dict[ScrollableDropdownMenu.N_OPTIONS_SHOWN_KEY] = MENU_OPTIONS.MAIN_LIST_STATE_ACTION_SHOWN_AMOUNT

        mdict[MENU_OPTIONS.MAIN_LIST_STATE_INFO_PANEL_KEY] = main_list_state_dict

    # any other state needs to be possible
    if rclv.group_feature_state.selection_main_list_state_enabled and not rclv.searching_active:

        change_main_list_state_dict = {}

        if rclv.main_list_state != MainListState.INFO_STATE:

            change_main_list_state_dict[MENU_OPTIONS.CHANGE_EDITING_TO_INFO_STATE_KEY] = None

        if (rclv.group_feature_state.selection_main_list_state_enabled
                and rclv.main_list_state != MainListState.SELECTION_STATE):

            change_main_list_state_dict[MENU_OPTIONS.CHANGE_EDITING_TO_SELECTION_STATE_KEY] = None

        if (rclv.group_feature_state.group_editing_enabled and rclv.main_list_state != MainListState.EDITING_STATE):

            change_main_list_state_dict[MENU_OPTIONS.CHANGE_EDITING_TO_EDITING_STATE_KEY] = None

        # adding the shown amount key
        change_main_list_state_dict[ScrollableDropdownMenu.N_OPTIONS_SHOWN_KEY] = MENU_OPTIONS.CHANGE_EDITING_STATE_SHOWN_AMOUNT

        # adding the dict to the main dict

        mdict[MENU_OPTIONS.CHANGE_EDITING_STATE_KEY] = change_main_list_state_dict

    return mdict

def handle_dropdown_menu_selection(rclv: RenderableCardListviewer, event: pygame.event.Event) -> None:
    """
    Handles actions taken when a event
    from the own dropdown menu is received.
    """

    if event.type == Frame.EventTypes.VISUAL_UPDATE:
        rclv.raise_prerender_flag()
        return

    if event.type == ScrollableDropdownMenu.EventTypes.SELECT_ANIMATION_ENDED:
        # selection was done
        if rclv.state == DROPDOWN_MENU_ACTIVE:
            # getting the selected instance
            full_trace: list[tuple[str]] = event.selected_option_tuples
            selection: tuple[str] = full_trace[-1]

            if selection == MENU_OPTIONS.RANDOMIZED_SORTING:
                rclv.sorting_function = SortingFunctions.randomized
                rclv.recalculate_main_list_positions()
            elif selection == MENU_OPTIONS.NAME_DESCENDING_SORTING:
                if rclv.sorting_function is not SortingFunctions.name_descending:
                    rclv.sorting_function = SortingFunctions.name_descending
                    rclv.recalculate_main_list_positions()
            elif selection == MENU_OPTIONS.NAME_ASCENDING_SORTING:
                if rclv.sorting_function is not SortingFunctions.name_ascending:
                    rclv.sorting_function = SortingFunctions.name_ascending
                    rclv.recalculate_main_list_positions()
            elif selection == MENU_OPTIONS.AMOUNT_DESCENDING_SORTING:
                if rclv.sorting_function is not SortingFunctions.amount_descending:
                    rclv.sorting_function = SortingFunctions.amount_descending
                    rclv.recalculate_main_list_positions()
            elif selection == MENU_OPTIONS.AMOUNT_ASCENDING_SORTING:
                if rclv.sorting_function is not SortingFunctions.amount_ascending:
                    rclv.sorting_function = SortingFunctions.amount_ascending
                    rclv.recalculate_main_list_positions()
            # display types
            elif selection == MENU_OPTIONS.SHOW_EACH_CARD_DISPLAY_TYPE:
                if rclv.main_list_view_state != SHOW_EACH_CARD:
                    rclv.main_list_view_state = SHOW_EACH_CARD
                    rclv.create_dropdown_menu()
                    rclv.recalculate_main_list_positions()

            elif selection == MENU_OPTIONS.SHOW_WITH_AMOUNT_DISPLAY_TYPE:
                if rclv.main_list_view_state != SHOW_WITH_AMOUNT:
                    rclv.main_list_view_state = SHOW_WITH_AMOUNT
                    rclv.create_dropdown_menu()
                    rclv.recalculate_main_list_positions()

            # group selection
            elif full_trace[0] == MENU_OPTIONS.SELECT_GROUP_OPTION_KEY:

                rclv.shown_group = selection[0]

                rclv.reload_current_group()

            elif full_trace[0] == MENU_OPTIONS.DELETE_GROUP_OPTION_KEY:

                dgroup = selection[0]
                # initializes group deletion
                if Cardgroup.is_deleteable(group=rclv.groups[dgroup]):
                    rclv.initialize_group_deletion(group_to_delete=dgroup)
                else:

                    rclv.fading_info_text_frame.set_info_text(RenderableCardListviewer.GROUP_UNDELETABLE_INFO_TEXT)

            elif full_trace[0] == MENU_OPTIONS.IMPORT_GROUP_OPTION_KEY:

                rclv.group_import_tuple = (rclv.shown_group, selection[0])
                rclv.initialize_group_importing()

            elif full_trace[0] == MENU_OPTIONS.START_SEARCH_KEY:

                rclv.initialize_searching()
                rclv.raise_prerender_flag()

            elif full_trace[0] == MENU_OPTIONS.MAIN_LIST_STATE_INFO_PANEL_KEY:

                # main list state
                if selection == MENU_OPTIONS.SHOW_MAIN_LIST_STATE_KEY:
                    rclv.palette.main_list_state_info_panel_shown = True
                    rclv.state = MAIN_LIST_FOCUSED
                    rclv.create_dropdown_menu()
                    rclv.raise_prerender_flag()
                elif selection == MENU_OPTIONS.HIDE_MAIN_LIST_STATE_KEY:
                    rclv.palette.main_list_state_info_panel_shown = False
                    rclv.state = MAIN_LIST_FOCUSED
                    rclv.create_dropdown_menu()
                    rclv.raise_prerender_flag()

            elif full_trace[0] == MENU_OPTIONS.CHANGE_EDITING_STATE_KEY:

                # new state
                new_state: id_t = None

                if selection == MENU_OPTIONS.CHANGE_EDITING_TO_INFO_STATE_KEY:
                    new_state = MainListState.INFO_STATE
                elif selection == MENU_OPTIONS.CHANGE_EDITING_TO_SELECTION_STATE_KEY:
                    new_state = MainListState.SELECTION_STATE
                elif selection == MENU_OPTIONS.CHANGE_EDITING_TO_EDITING_STATE_KEY:
                    new_state = MainListState.EDITING_STATE

                rclv.main_list_state = new_state

            elif selection == MENU_OPTIONS.CREATE_GROUP_OPTION_KEY:
                rclv.initialize_deck_creation_frame()

def create_dropdown_menu(rclv: RenderableCardListviewer) -> None:
    """
    Creates the own dropdown menu.
    """
    rclv.dropdown_menu_tuple_options_dict = rclv.create_dropdown_menu_dict()

    if len(rclv.dropdown_menu_tuple_options_dict) == 0:

        rclv.dropdown_menu_tuple_options_dict = None
        return

    rclv.dropdown_menu_options_dict, \
        rclv.dropdown_menu_tuple_dropdownkey_dict = ScrollableDropdownMenu.page_keys_to_dropdownkey(
            rclv.dropdown_menu_tuple_options_dict,
            Colors.WHITE,
            Colors.BLACK
        )
    # creating the dropdown menu
    rclv.dropdown_menu_frame = pygame.Rect(
        rclv.inner_area.x,
        rclv.inner_area.y + rclv.menu_label_height,
        int(rclv.palette.menu_palette.dropdown_menu_hlen_p * rclv.inner_area.width),
        int(rclv.palette.menu_palette.dropdown_menu_vlen_p * rclv.inner_area.height)
    )

    rclv.dropdown_menu = ScrollableDropdownMenu(
        frame_dim=rclv.dropdown_menu_frame,
        options=rclv.dropdown_menu_options_dict,
        parent_frame=rclv,
        background_color=Colors.BLACK,
        highlighted_background_color=Colors.WHITE
    )

def reload_dropdown_menu_with_progress(rclv: RenderableCardListviewer) -> None:
    """
    Reloads the dropdown menu whilst keeping the
    selection state the same.
    """
    if rclv.dropdown_menu is not None:

        trace: scrollable_option_trace_t = rclv.dropdown_menu.get_option_trace()
        rclv.create_dropdown_menu()
        rclv.dropdown_menu.select_option_expanded(trace)
