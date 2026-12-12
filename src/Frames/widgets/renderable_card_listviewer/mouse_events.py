from __future__ import annotations
from typing import Type, Any, Callable, override, TYPE_CHECKING

import pygame

import calculations
import graphics
import camera
from bisect import (bisect_left, bisect_right)
from constants import (Mouse)

from Frames.widgets.renderable_card_listviewer.states import *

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

        else:

            rclv.selected_card_index = -1
            rclv.state = NOTHING_FOCUSED
            rclv.raise_prerender_flag()

def mouse_motion(rclv: RenderableCardListviewer, event: pygame.event.Event, data: Any) -> None:
    """
    Defines what happens on mouse motion.
    """

    mpos: point_t = camera.global_camera.get_mouse_position()

    if (rclv.state == NOTHING_FOCUSED):
        _select_hovered_card(rclv)
    elif (rclv.state == MAIN_LIST_FOCUSED):
        _select_hovered_card(rclv)

def mouse_wheel(rclv: RenderableCardListviewer, event: pygame.event.Event, data: Any) -> None:
    """
    Defines what happens on mouse motion.
    """

    mpos: point_t = camera.global_camera.get_mouse_position()

    precise_x_scroll: float = event.precise_x
    precise_y_scroll: float = event.precise_y

    x_scroll: int = int(precise_x_scroll * rclv.palette.xscroll_speed_multiplier)
    y_scroll: int = (precise_y_scroll * rclv.palette.yscroll_speed_multiplier)

    max_cy: int = max(rclv.main_list_row_positions)

    limit_yscroll: Callable[[int], int] = lambda ys: min(0, max(-max_cy, ys))

    if (rclv.state == NOTHING_FOCUSED):

        rclv.main_list_yscroll += y_scroll
        rclv.main_list_yscroll = limit_yscroll(rclv.main_list_yscroll)
        _select_hovered_card(rclv)

    elif (rclv.state == MAIN_LIST_FOCUSED):
        rclv.main_list_yscroll += y_scroll
        rclv.main_list_yscroll = limit_yscroll(rclv.main_list_yscroll)
        _select_hovered_card(rclv)


def mouse_button_down(rclv: RenderableCardListviewer, event: pygame.event.Event, data: Any) -> None:
    """
    Defines what happens on mouse motion.
    """

    mpos: point_t = camera.global_camera.get_mouse_position()

    sindex: int = (rclv.selected_card_index if (len(rclv.main_list_cards) > 0 and rclv.selected_card_index >= 0) else None)

    if (event.button == Mouse.LEFT_BUTTON):
        if (rclv.state == MAIN_LIST_FOCUSED):

            if (rclv.main_list_state == MainListState.INFO_STATE):

                if (sindex is not None):
                    if rclv.card_moving_active:
                        if rclv.key_pressed(pygame.K_LSHIFT):
                            rclv.add_current_card_to_moving_cards()
                        elif rclv.key_pressed(pygame.K_LCTRL):
                            rclv.dump_moving_cards(n_cards=1)
                        else:
                            rclv.dump_moving_cards(n_cards=len(rclv.moving_indices))
                    else:

                        rclv.initialize_cardinfo_frame()


def mouse_button_up(rclv: RenderableCardListviewer, event: pygame.event.Event, data: Any) -> None:
    """
    Defines what happens on mouse motion.
    """

    mpos: point_t = camera.global_camera.get_mouse_position()
