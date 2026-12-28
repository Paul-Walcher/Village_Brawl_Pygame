"""
Defines the shortcuts that can be used in
renderable_card_listviewer.
"""

from __future__ import annotations
from typing import Type, Any, Callable, TYPE_CHECKING

import pygame

from Frames.widgets.renderable_card_listviewer.states import *
from Frames.widgets.renderable_card_listviewer.sorting_functions import SortingFunctions

if TYPE_CHECKING:
    from constants import id_t
    from Frames.widgets.renderable_card_listviewer.renderable_card_listviewer import RenderableCardListviewer
    from Frames.widgets.renderable_card_listviewer.sorting_functions import cardlist_sorting_function_t

#switching main list state
def switch_main_list_state(
                            rclv: RenderableCardListviewer,
                            new_main_list_state: id_t
                            ) -> None:
    """
    Switches the main list state.
    """

    if (rclv.main_list_state != new_main_list_state):
        rclv.main_list_state = new_main_list_state
        rclv.reload_current_group(keep_current_state=True)

def toggle_view_state(
                        rclv: RenderableCardListviewer
                        ) -> None:
    """
    Switches the view state.
    """

    new_view_state: id_t = (SHOW_EACH_CARD if rclv.main_list_view_state == SHOW_WITH_AMOUNT else SHOW_WITH_AMOUNT)

    rclv.main_list_view_state = new_view_state
    rclv.create_dropdown_menu()
    rclv.recalculate_main_list_positions()

def activate_search(rclv: RenderableCardListviewer) -> None:
    """
    Activates the search.
    """
    rclv.initialize_searching()
    rclv.raise_prerender_flag()

def activate_sort(
                    rclv: RenderableCardListviewer,
                    sort_f: cardlist_sorting_function_t
                    ) -> None:

    if (sort_f is not SortingFunctions.no_order):

        rclv.sorting_function = sort_f
        rclv.reload_current_group(keep_current_state=False)

"""
Shortcuts and their functions.

All keys inside the tuple have to be pressed in order for the shortcut to activate.
"""

shortcut_function_mapping: dict[ tuple[int, ...], Callable[[RenderableCardListviewer], None] ] = {

    #main list state
    (pygame.K_LCTRL, pygame.K_i): (lambda rclv: switch_main_list_state(rclv, MainListState.INFO_STATE)),
    (pygame.K_LCTRL, pygame.K_s): (lambda rclv: switch_main_list_state(rclv, MainListState.SELECTION_STATE)),
    (pygame.K_LCTRL, pygame.K_e): (lambda rclv: switch_main_list_state(rclv, MainListState.EDITING_STATE)),

    #searching
    (pygame.K_LCTRL, pygame.K_RETURN): activate_search,

    #view state
    (pygame.K_LCTRL, pygame.K_v): toggle_view_state,

    #sorting
    (pygame.K_LCTRL, pygame.K_KP_1): (lambda rclv: activate_sort(rclv, SortingFunctions.randomized)),
    (pygame.K_LCTRL, pygame.K_KP_2): (lambda rclv: activate_sort(rclv, SortingFunctions.name_ascending)),
    (pygame.K_LCTRL, pygame.K_KP_3): (lambda rclv: activate_sort(rclv, SortingFunctions.name_descending)),
    (pygame.K_LCTRL, pygame.K_KP_4): (lambda rclv: activate_sort(rclv, SortingFunctions.amount_ascending)),
    (pygame.K_LCTRL, pygame.K_KP_5): (lambda rclv: activate_sort(rclv, SortingFunctions.amount_descending))

}
