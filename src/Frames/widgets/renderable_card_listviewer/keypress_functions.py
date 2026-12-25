"""
Provides the key press functions for
the renderable_card_listviewer.
"""
from __future__ import annotations
from typing import Any, Type, Callable, override, TYPE_CHECKING

import pygame

from cardgroup import Cardgroup

from Frames.widgets.renderable_card_listviewer.states import *
from Frames.widgets.renderable_card_listviewer import card_amount_managing_functions

if TYPE_CHECKING:
    from Frames.widgets.renderable_card_listviewer.renderable_card_listviewer import RenderableCardListviewer
    from Cardgroup import (cardlist_t, cardorder_t, group_t)

#==================================
# CARD MANAGING KEYPRESS FUNCTIONS
#==================================

def card_amount_managing_escape_pressed(rclv: RenderableCardListviewer) -> None:
    """
    Used internally in this file.
    """

    #comparing if amount changed
    camount: int = Cardgroup.cardlist(rclv.groups[rclv.shown_group])[rclv.amount_managed_card]

    if (camount == rclv.amount_managed_card_current_amount):
        #no change
        rclv.finalize_managing_card_amount()
    else:
        #change state, then continue
        card_amount_managing_functions.initialize_final_popup(rclv)


def card_amount_managing_left_pressed(rclv: RenderableCardListviewer) -> None:
    """
    Decreases card amount by 1
    """

    rclv.amount_managed_card_current_amount -= 1
    rclv.amount_managed_card_current_amount = max(rclv.amount_managed_card_current_amount, 0)

    rclv.render_managing_card_amount_text_surface()
    rclv.raise_prerender_flag()

def card_amount_managing_left_and_shift_pressed(rclv: RenderableCardListviewer) -> None:
    """
    Decreases card amount by 10
    """

    rclv.amount_managed_card_current_amount -= 10
    rclv.amount_managed_card_current_amount = max(rclv.amount_managed_card_current_amount, 0)

    rclv.render_managing_card_amount_text_surface()
    rclv.raise_prerender_flag()

def card_amount_managing_right_pressed(rclv: RenderableCardListviewer) -> None:
    """
    Increases card amount by 1
    """

    rclv.amount_managed_card_current_amount += 1
    rclv.amount_managed_card_current_amount = min(
                                                    rclv.amount_managed_card_current_amount,
                                                    rclv.amount_managed_card_max_amount
                                                    )

    rclv.render_managing_card_amount_text_surface()
    rclv.raise_prerender_flag()

def card_amount_managing_right_and_shift_pressed(rclv: RenderableCardListviewer) -> None:
    """
    Increases card amount by 10
    """

    rclv.amount_managed_card_current_amount += 10
    rclv.amount_managed_card_current_amount = min(
                                                    rclv.amount_managed_card_current_amount,
                                                    rclv.amount_managed_card_max_amount
                                                    )

    rclv.render_managing_card_amount_text_surface()
    rclv.raise_prerender_flag()

def left_pressed(rclv: RenderableCardListviewer):

    if rclv.state == NOTHING_FOCUSED:
        rclv.state = MAIN_LIST_FOCUSED
        rclv.selected_card_index = 0
    elif rclv.state == MAIN_LIST_FOCUSED:
        # if we're at the leftmost state, leave the main list focus
        if (rclv.selected_card_index % rclv.palette.cards_per_line) == 0:
            rclv.state = NOTHING_FOCUSED
            rclv.selected_card_index = -1
        else:
            rclv.selected_card_index -= 1
    elif rclv.state == MENU_BUTTON_FOCUSED:
        rclv.state = MENU_DECKSIZE_FOCUSED
    elif rclv.state == MENU_DECKSIZE_FOCUSED:
        rclv.state = MENU_DECKNAME_FOCUSED
    elif rclv.state == MENU_DECKNAME_FOCUSED:
        rclv.state = MENU_BUTTON_FOCUSED
    elif rclv.state == DROPDOWN_MENU_ACTIVE:
        rclv.dropdown_menu.move_left()

def right_pressed(rclv: RenderableCardListviewer):

    if rclv.state == NOTHING_FOCUSED:
        rclv.state = MAIN_LIST_FOCUSED
        rclv.selected_card_index = 0
    elif rclv.state == MAIN_LIST_FOCUSED:
        # if we're at the rightmost state, leave the main list focus
        if ((rclv.selected_card_index + 1) % rclv.palette.cards_per_line) == 0:
            rclv.state = NOTHING_FOCUSED
        else:
            if rclv.selected_card_index < rclv.n_cards_shown -1:
                rclv.selected_card_index += 1

    elif rclv.state == MENU_BUTTON_FOCUSED:
        rclv.state = MENU_DECKNAME_FOCUSED
    elif rclv.state == MENU_DECKNAME_FOCUSED:
        rclv.state = MENU_DECKSIZE_FOCUSED
    elif rclv.state == MENU_DECKSIZE_FOCUSED:
        rclv.state = MENU_BUTTON_FOCUSED
    elif rclv.state == DROPDOWN_MENU_ACTIVE:
        rclv.dropdown_menu.move_right()

def up_pressed(rclv: RenderableCardListviewer):

    if rclv.state == NOTHING_FOCUSED:
        rclv.state = MENU_BUTTON_FOCUSED

    elif rclv.state == MENU_BUTTON_FOCUSED\
            or rclv.state == MENU_DECKNAME_FOCUSED\
            or rclv.state == MENU_DECKSIZE_FOCUSED:

        rclv.state = NOTHING_FOCUSED

    elif rclv.state == MAIN_LIST_FOCUSED:

        if rclv.n_cards_shown == 0:
            rclv.state = MENU_BUTTON_FOCUSED
            return

        if rclv.key_pressed(pygame.K_LSHIFT):
            if not rclv.fastscroll_enabled:
                rclv.fastscroll_enabled = True
                rclv.rowscroll_copy = rclv.palette.rowscrolling_duration
                rclv.palette.rowscrolling_duration = rclv.palette.fastscroll_duration

        elif rclv.fastscroll_enabled:
            rclv.fastscroll_enabled = False
            rclv.palette.rowscrolling_duration = rclv.rowscroll_copy
        # check for going off, and if the index is in rendered rows
        if rclv.selected_card_index < rclv.palette.cards_per_line:
            if not rclv.card_moving_active and not rclv.searching_active:
                rclv.state = MENU_BUTTON_FOCUSED
            elif rclv.searching_active:
                rclv.state = SEARCHING_TEXTINPUT_FOCUSED
                #clearing the event queue
                rclv.clear_pygame_events()
                rclv.searching_text_input.focus()
        elif (rclv.selected_card_index - rclv.palette.cards_per_line) not in [x[1] for x in rclv.rendered_card_previews]:
            rclv.state = MOVING_ONE_ROW_UP
            rclv.initialize_move_one_row_up()
        else:
            rclv.selected_card_index -= rclv.palette.cards_per_line
            # printing the row info
            current_row: int = rclv.selected_card_index // rclv.palette.cards_per_line
            max_rows: int = len(rclv.main_list_cards_rects)

            rclv.fading_info_text_frame.set_info_text(rclv.GET_CURRENT_ROW_SHOWN_INFO_TEXT(current_row+1, max_rows))


    elif rclv.state == DROPDOWN_MENU_ACTIVE:
        rclv.dropdown_menu.move_up()

def down_pressed(rclv: RenderableCardListviewer):

    if rclv.state == NOTHING_FOCUSED:
        rclv.state = MENU_BUTTON_FOCUSED

    elif rclv.state == MENU_BUTTON_FOCUSED\
            or rclv.state == MENU_DECKNAME_FOCUSED\
            or rclv.state == MENU_DECKSIZE_FOCUSED:

        rclv.state = MAIN_LIST_FOCUSED
        rclv.selected_card_index = 0
        rclv.main_list_yscroll = 0

    elif rclv.state == MAIN_LIST_FOCUSED:

        if rclv.n_cards_shown == 0:
            rclv.state = NOTHING_FOCUSED
            return
        # check for going off, and if the index is in rendered rows
        if rclv.key_pressed(pygame.K_LSHIFT):
            if not rclv.fastscroll_enabled:
                rclv.fastscroll_enabled = True
                rclv.rowscroll_copy = rclv.palette.rowscrolling_duration
                rclv.palette.rowscrolling_duration = rclv.palette.fastscroll_duration
        elif rclv.fastscroll_enabled:
            rclv.fastscroll_enabled = False
            rclv.palette.rowscrolling_duration = rclv.rowscroll_copy

        if rclv.selected_card_index >= (rclv.n_cards_shown - rclv.palette.cards_per_line):
            rclv.selected_card_index += rclv.palette.cards_per_line
            rclv.selected_card_index %= (rclv.n_cards_shown)
            rclv.selected_card_index -= (rclv.palette.cards_per_line -
                                         rclv.n_cards_shown % rclv.palette.cards_per_line)
            if rclv.selected_card_index < rclv.palette.cards_per_line:
                rclv.state = MOVING_ALL_ROWS_UP
                rclv.initialize_move_all_rows_up()
        elif len(rclv.rendered_card_previews) < (rclv.palette.cards_per_line * rclv.palette.cards_per_column):
            rclv.selected_card_index += rclv.palette.cards_per_line
            rclv.selected_card_index %= rclv.n_cards_shown
            # printing the row info
            current_row: int = rclv.selected_card_index // rclv.palette.cards_per_line
            max_rows: int = len(rclv.main_list_cards_rects)

            rclv.fading_info_text_frame.set_info_text(rclv.GET_CURRENT_ROW_SHOWN_INFO_TEXT(current_row+1, max_rows))

        elif (rclv.selected_card_index + rclv.palette.cards_per_line) not in [x[1] for x in rclv.rendered_card_previews]:

            rclv.state = MOVING_ONE_ROW_DOWN
            rclv.initialize_move_one_row_down()
        else:
            rclv.selected_card_index += rclv.palette.cards_per_line
            # printing the row info
            current_row: int = rclv.selected_card_index // rclv.palette.cards_per_line
            max_rows: int = len(rclv.main_list_cards_rects)

            rclv.fading_info_text_frame.set_info_text(rclv.GET_CURRENT_ROW_SHOWN_INFO_TEXT(current_row+1, max_rows))

    elif rclv.state == DROPDOWN_MENU_ACTIVE:
        rclv.dropdown_menu.move_down()

def enter_pressed(rclv: RenderableCardListviewer):

    # checking for deck renaming
    if rclv.state == MENU_DECKNAME_FOCUSED:
        if (not rclv.group_feature_state.group_editing_enabled):
            return
        if Cardgroup.is_renamable(rclv.groups[rclv.shown_group]):
            rclv.state = DECKNAME_SELECTED_ANIMATION
            rclv.initialize_deckname_selected_animation()
        else:

            rclv.fading_info_text_frame.set_info_text(RenderableCardListviewer.RENAMING_NOT_POSSIBLE_INFO_TEXT)

    elif rclv.state == MENU_BUTTON_FOCUSED:
        rclv.state = MENU_BUTTON_SELECTED_ANIMATION
        rclv.initialize_menu_button_selected_animation()
    elif rclv.state == DROPDOWN_MENU_ACTIVE:
        rclv.dropdown_menu.select()

    elif rclv.state == MAIN_LIST_FOCUSED:

        if (rclv.main_list_state == MainListState.EDITING_STATE):
            rclv.initialize_managing_card_amount()
            return

        if rclv.searching_active:

            if (rclv.main_list_state == MainListState.INFO_STATE):
                #adding potential card from full-cardlist
                rclv.try_add_card_from_full_cardlist_in_search()
            elif (rclv.main_list_state == MainListState.SELECTION_STATE):

                if (rclv.selected_card_index not in rclv.missing_cards_from_full_cardlist_indices):
                    rclv.card_selection_triggered(select_all=False)

            return


        # depends on the main list state
        if rclv.main_list_state == MainListState.INFO_STATE:
            # show the cardinfo
            if rclv.card_moving_active:
                if rclv.key_pressed(pygame.K_LSHIFT):
                    rclv.add_current_card_to_moving_cards()
                elif rclv.key_pressed(pygame.K_LCTRL):
                    rclv.dump_moving_cards(n_cards=1)
                else:
                    rclv.dump_moving_cards(n_cards=len(rclv.moving_indices))
            else:

                rclv.initialize_cardinfo_frame()

        elif rclv.main_list_state == MainListState.SELECTION_STATE:

            rclv.card_selection_triggered(select_all=False)

def long_enter_pressed(rclv: RenderableCardListviewer):

    if rclv.state == MAIN_LIST_FOCUSED:

        if (rclv.main_list_state == MainListState.EDITING_STATE):
            rclv.initialize_managing_card_amount()
            return
        # if the selection main list state is active, select all
        if rclv.main_list_state == MainListState.INFO_STATE:

            if rclv.main_list_view_state != SHOW_WITH_AMOUNT:
                if not rclv.card_moving_active:
                    rclv.initialize_card_moving()
                else:
                    # getting the cardclass, trying to delete
                    if rclv.selected_card_index not in rclv.moving_indices:

                        # try to delete the selected cardclass
                        mlist_idx: int = rclv.main_list_cards_dict[rclv.selected_card_index][0]
                        cclass, amount = rclv.main_list_cards[mlist_idx]

                        rclv.remove_last_added_card_with_same_cardclass_from_moving_cards(
                            cclass)

        elif rclv.main_list_state == MainListState.SELECTION_STATE:

            if (rclv.searching_active and (rclv.selected_card_index in rclv.missing_cards_from_full_cardlist_indices)):
                return
            rclv.card_selection_triggered(select_all=True)

def back_pressed(rclv: RenderableCardListviewer):

    if rclv.state == DROPDOWN_MENU_ACTIVE:
        rclv.state = NOTHING_FOCUSED
    elif rclv.state == MANAGING_CARD_AMOUNT:
        card_amount_managing_back_pressed(rclv)

def escape_pressed(rclv: RenderableCardListviewer):

    if rclv.card_moving_active:
        rclv.finalize_moving_cards()

    if rclv.state == NOTHING_FOCUSED:
        if rclv.searching_active:
            rclv.finalize_card_searching()
            rclv.searching_active = False
        else:
            rclv.raise_exit_flag()
    elif rclv.state == MANAGING_CARD_AMOUNT:
        card_amount_managing_escape_pressed(rclv)
        return
    else:

        rclv.state = NOTHING_FOCUSED
