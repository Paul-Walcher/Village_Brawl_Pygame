from __future__ import annotations
from typing import Type, Any, Callable, override, TYPE_CHECKING

import pygame

import calculations
from calculations import get_collided_scrollable_dropdown_indices
import graphics
import camera
from bisect import (bisect_left, bisect_right)
from constants import (Mouse)

from Frames.widgets.renderable_card_listviewer.states import *
from Frames.widgets.renderable_card_listviewer import keypress_functions
from Frames.widgets.renderable_card_listviewer import card_amount_managing_functions
from Frames.widgets.popup import Popup

if TYPE_CHECKING:
    from Frames.widgets.renderable_card_listviewer import  RenderableCardListviewer
    from constants import (
                            point_t
                            )

def _get_hovered_card(rclv: RenderableCardListviewer) -> int:
    """
    Returns the id_index of the card that is currently being hovered over.
    If no card is hovered over, None is returned.
    """

    if (len(rclv.main_list_row_positions) == 0):
        return None

    mpos: point_t = camera.global_camera.get_mouse_position()
    mpos = graphics.position_relative_point(anchor_point=rclv.frame_dim.topleft, make_relative_point=mpos)

    visible_top = (
        rclv.inner_main_list_frame.y
        - rclv.main_list_yscroll
        - rclv.main_list_cheight
    )
    visible_bottom = (
        rclv.inner_main_list_frame.bottom
        - rclv.main_list_yscroll
    )

    first_row = bisect_left(rclv.main_list_row_positions, visible_top)
    after_last_row = bisect_right(rclv.main_list_row_positions, visible_bottom)

    row_cys: list[int] = rclv.main_list_row_positions[first_row:after_last_row]

    for cy in row_cys:
        for (id_index, main_list_cards_idx, img_rect, text_rect) in rclv.main_list_cards_rects[cy]:

            full_rect: pygame.Rect = pygame.Rect(
                                                    img_rect.x,
                                                    img_rect.y + rclv.main_list_yscroll,
                                                    img_rect.width,
                                                    img_rect.height + text_rect.height
                                                    )

            if (calculations.point_collides(point=mpos, rect=full_rect)):
                return id_index

    return None

def _select_hovered_card(rclv: RenderableCardListviewer) -> None:
    """
    Selects the currently hovered card if the state is right.
    """

    hovered_id: int = _get_hovered_card(rclv)

    if (rclv.state == NOTHING_FOCUSED):

        if (hovered_id is not None):
            rclv.selected_card_index = hovered_id
            rclv.raise_prerender_flag()
            rclv.state = MAIN_LIST_FOCUSED

    elif (rclv.state == MAIN_LIST_FOCUSED):
        if (hovered_id is not None):
            rclv.selected_card_index = hovered_id
            rclv.raise_prerender_flag()

        elif (not rclv.card_moving_active):

            rclv.selected_card_index = -1
            rclv.state = NOTHING_FOCUSED
            rclv.raise_prerender_flag()


def mouse_motion(rclv: RenderableCardListviewer, event: pygame.event.Event, data: Any) -> None:
    """
    Defines what happens on mouse motion.
    """

    mpos: point_t = camera.global_camera.get_mouse_position()
    mpos = graphics.position_relative_point(anchor_point=rclv.frame_dim.topleft, make_relative_point=mpos)

    #getting the state vy hovering
    standard_hovering_change_states: set[id_t] = {
                                                        NOTHING_FOCUSED,
                                                        MAIN_LIST_FOCUSED,
                                                        MENU_BUTTON_FOCUSED,
                                                        MENU_DECKNAME_FOCUSED,
                                                        MENU_DECKSIZE_FOCUSED
                                                    }

    if (rclv.state in standard_hovering_change_states):

        if (calculations.point_collides(mpos, rect=rclv.main_list_frame)):
            rclv.state = MAIN_LIST_FOCUSED

        elif (calculations.point_collides(mpos, rect=rclv.menu_label_frame)):

            menu_mpos: point_t = graphics.position_relative_point(anchor_point=rclv.menu_label_frame.topleft, make_relative_point=mpos)

            if (calculations.point_collides(menu_mpos, rect=rclv.menu_button_frame)):
                rclv.state = MENU_BUTTON_FOCUSED
            elif (calculations.point_collides(menu_mpos, rect=rclv.deckname_frame)):
                rclv.state = MENU_DECKNAME_FOCUSED
            elif (calculations.point_collides(menu_mpos, rect=rclv.decksize_frame)):
                rclv.state = MENU_DECKSIZE_FOCUSED

        else:

            rclv.state = NOTHING_FOCUSED
            rclv.selected_card_index = -1

    if (rclv.state == DROPDOWN_MENU_ACTIVE):

        #checking if any animation is playing
        if (rclv.dropdown_menu.animation_playing()):
            return

        dp_pos: point_t = graphics.position_relative_point(anchor_point=rclv.dropdown_menu.frame_dim.topleft, make_relative_point=mpos)
        sindices = get_collided_scrollable_dropdown_indices(pos=dp_pos, scrollable_dropdown_menu=rclv.dropdown_menu)

        if (sindices is not None):
            rclv.dropdown_menu.select_options_deferred(sindices)


    if (rclv.state == NOTHING_FOCUSED):
        _select_hovered_card(rclv)
    elif (rclv.state == MAIN_LIST_FOCUSED):
        _select_hovered_card(rclv)



def mouse_wheel(rclv: RenderableCardListviewer, event: pygame.event.Event, data: Any) -> None:
    """
    Defines what happens on mouse motion.
    """

    mpos: point_t = camera.global_camera.get_mouse_position()
    mpos = graphics.position_relative_point(anchor_point=rclv.frame_dim.topleft, make_relative_point=mpos)

    precise_x_scroll: float = event.precise_x
    precise_y_scroll: float = event.precise_y

    x_scroll: int = int(precise_x_scroll * rclv.palette.xscroll_speed_multiplier)
    y_scroll: int = (precise_y_scroll * rclv.palette.yscroll_speed_multiplier)

    scroll_amount = (rclv.main_list_cheight + rclv.main_list_vseparator_size)
    show_row_amount = scroll_amount // 2
    max_cy: int = ((len(rclv.main_list_cards) // rclv.palette.cards_per_line) - rclv.palette.cards_per_column + 1) * scroll_amount
    max_cy = max(max_cy, 0)

    limit_yscroll: Callable[[int], int] = lambda ys: min(0, max(-max_cy, ys))

    if (rclv.state == NOTHING_FOCUSED):

        rclv.main_list_yscroll += y_scroll
        rclv.main_list_yscroll = limit_yscroll(rclv.main_list_yscroll)
        _select_hovered_card(rclv)

        if (abs(y_scroll) > show_row_amount):

            current_row: int = rclv.selected_card_index // rclv.palette.cards_per_line
            max_rows: int = len(rclv.main_list_cards_rects)

            rclv.fading_info_text_frame.set_info_text(rclv.GET_CURRENT_ROW_SHOWN_INFO_TEXT(current_row+1, max_rows))

    elif (rclv.state == MAIN_LIST_FOCUSED):
        rclv.main_list_yscroll += y_scroll
        rclv.main_list_yscroll = limit_yscroll(rclv.main_list_yscroll)
        _select_hovered_card(rclv)

        if (abs(y_scroll) > show_row_amount):

            current_row: int = rclv.selected_card_index // rclv.palette.cards_per_line
            max_rows: int = len(rclv.main_list_cards_rects)

            rclv.fading_info_text_frame.set_info_text(rclv.GET_CURRENT_ROW_SHOWN_INFO_TEXT(current_row+1, max_rows))

    elif (rclv.state == DROPDOWN_MENU_ACTIVE):

        selected_indices: list[int] = rclv.dropdown_menu.get_selected_indices()
        scroll_indices: list[int] = rclv.dropdown_menu.get_scroll_indices()
        dmenus: list[ScrollableDropdownMenu] = rclv.dropdown_menu.get_active_deferred_dropdown_menus()

        sindices: list[int] = [selected_indices[i] + scroll_indices[i] for i in range(len(selected_indices))]

        last_n_options: int = dmenus[-1].n_options_shown

        if (y_scroll > 0):

            sindices[-1] = scroll_indices[-1]
            rclv.dropdown_menu.move_up()

        else:

            sindices[-1] = scroll_indices[-1] + last_n_options - 1
            rclv.dropdown_menu.move_down()

        rclv.raise_prerender_flag()

    elif (rclv.state == MANAGING_CARD_AMOUNT):

        if (y_scroll > 0):

            rclv.amount_managed_card_current_amount += 1
            rclv.amount_managed_card_current_amount = min(rclv.amount_managed_card_current_amount, rclv.amount_managed_card_max_amount)

        else:

            rclv.amount_managed_card_current_amount -= 1
            rclv.amount_managed_card_current_amount = max(rclv.amount_managed_card_current_amount, 0)

        rclv.render_managing_card_amount_text_surface()
        rclv.raise_prerender_flag()




def mouse_button_down(rclv: RenderableCardListviewer, event: pygame.event.Event, data: Any) -> None:
    """
    Defines what happens on mouse motion.
    """

    mpos: point_t = camera.global_camera.get_mouse_position()
    mpos = graphics.position_relative_point(anchor_point=rclv.frame_dim.topleft, make_relative_point=mpos)

    sindex: int = (rclv.selected_card_index if (len(rclv.main_list_cards) > 0 and rclv.selected_card_index >= 0) else None)

    if (event.button == Mouse.LEFT_BUTTON):

        if (rclv.state == DROPDOWN_MENU_ACTIVE):
            rclv.dropdown_menu.select()

        elif (rclv.state == MANAGING_CARD_AMOUNT):

            card_amount_managing_functions.finalize_managing_card_amount(rclv, change_card_amount=True)

        else:

            if rclv.state == MAIN_LIST_FOCUSED and rclv.n_cards_shown > 0:
                rclv.cards_dict_before_enter = rclv.main_list_cards_dict[rclv.selected_card_index]
                # the cy
                rclv.cards_rects_before_enter = rclv.main_list_cards_rects[rclv.cards_dict_before_enter[3]]
                rclv.cards_rects_before_enter_index = [i for i in range(len(rclv.cards_rects_before_enter)) if rclv.cards_rects_before_enter[i][0] == rclv.selected_card_index][0]

            rclv.state = MOUSE_ENTER_PRESSED
            rclv.enter_clock.start()
            rclv.key_clock.start()


    elif (event.button == Mouse.RIGHT_BUTTON):

        if (rclv.state == MANAGING_CARD_AMOUNT):

            card_amount_managing_functions.finalize_managing_card_amount(rclv, change_card_amount=False)

        else:
            keypress_functions.back_pressed(rclv)

    elif (event.button == Mouse.WHEEL):

        rclv.wheel_pressed_initial_pos = mpos

def mouse_button_up(rclv: RenderableCardListviewer, event: pygame.event.Event, data: Any) -> None:
    """
    Defines what happens on mouse motion.
    """

    mpos: point_t = camera.global_camera.get_mouse_position()
    mpos = graphics.position_relative_point(anchor_point=rclv.frame_dim.topleft, make_relative_point=mpos)

    if (event.button == Mouse.LEFT_BUTTON):
        if (rclv.state == MOUSE_ENTER_PRESSED):

            if rclv.prev_state == MAIN_LIST_FOCUSED and rclv.n_cards_shown > 0:
                # if a card was focused, we need to animate putting it back in its original state
                rclv.state = CARD_SNAPBACK_ANIMATION
                rclv.initialize_card_snapback_animation()
            else:
                rclv.state = rclv.prev_state
                if rclv.enter_clock.elapsed() >= rclv.palette.time_until_long_enter_pressed:
                    rclv.long_enter_pressed()
                else:
                    rclv.enter_pressed()
                rclv.key_clock.start()

    elif (event.button == Mouse.WHEEL):

        rclv.wheel_pressed_initial_pos = None
