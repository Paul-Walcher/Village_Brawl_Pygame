"""
This file handles all animation functions
of RenderableCardListviewer.
"""
from __future__ import annotations
from typing import Type, Any, Callable, override, TYPE_CHECKING

import pygame

import graphics
from constants import fequal

from Frames.widgets.renderable_card_listviewer.states import *
from Frames.widgets.renderable_card_listviewer.focused_text_input_frame import FocusedTextInputFrame
from templates.playset_entity import PlaysetEntity
from templates.renderable_cardinfo import Renderable_CardInfo
from Frames.cardinfo_frames import (
                                        CardinfoFrame,
                                        ExplorerInfoFrame,
                                        map_cardinfo_to_info_frame
                                    )
from Frames.widgets.renderable_card_listviewer.constants import *
from Frames.widgets.renderable_card_listviewer.fading_info_text_palette import FadingInfoTextPalette

if TYPE_CHECKING:
    from Frames.widgets.renderable_card_listviewer.renderable_card_listviewer import RenderableCardListviewer
    from templates.renderable_cardinfo import Renderable_CardInfo

def initialize_move_one_row_up(rclv: RenderableCardListviewer) -> None:

    # starting up
    rclv.main_list_yscroll_copy = rclv.main_list_yscroll
    # starting the clock
    rclv.rowscrolling_clock.start()

def move_one_row_up(rclv: RenderableCardListviewer) -> None:

    # getting the percentage moved
    percentage = rclv.rowscrolling_clock.elapsed() / rclv.palette.rowscrolling_duration

    scroll_amount = rclv.main_list_cheight + rclv.main_list_vseparator_size

    if percentage >= 1.0:
        rclv.finalize_move_one_row_up()
    else:

        rclv.main_list_yscroll = rclv.main_list_yscroll_copy + \
            int(percentage * scroll_amount)

def finalize_move_one_row_up(rclv: RenderableCardListviewer) -> None:

    rclv.main_list_yscroll = rclv.main_list_yscroll_copy + \
        rclv.main_list_cheight + rclv.main_list_vseparator_size
    rclv.main_list_yscroll_copy = 0

    rclv.selected_card_index -= rclv.palette.cards_per_line

    # printing the row info
    current_row: int = rclv.selected_card_index // rclv.palette.cards_per_line
    max_rows: int = len(rclv.main_list_cards_rects)

    rclv.fading_info_text_frame.set_info_text(FadingInfoTextPalette.GET_CURRENT_ROW_SHOWN_INFO_TEXT(current_row+1, max_rows))

    rclv.state = MAIN_LIST_FOCUSED

# move down

def initialize_move_one_row_down(rclv: RenderableCardListviewer) -> None:

    # starting up
    rclv.main_list_yscroll_copy = rclv.main_list_yscroll
    # starting the clock
    rclv.rowscrolling_clock.start()

def move_one_row_down(rclv: RenderableCardListviewer) -> None:

    # getting the percentage moved
    percentage = rclv.rowscrolling_clock.elapsed() / rclv.palette.rowscrolling_duration

    scroll_amount = rclv.main_list_cheight + rclv.main_list_vseparator_size

    if percentage >= 1.0:
        rclv.finalize_move_one_row_down()
    else:

        rclv.main_list_yscroll = rclv.main_list_yscroll_copy - \
            int(percentage * scroll_amount)

def finalize_move_one_row_down(rclv: RenderableCardListviewer) -> None:

    rclv.main_list_yscroll = rclv.main_list_yscroll_copy - \
        rclv.main_list_cheight - rclv.main_list_vseparator_size
    rclv.main_list_yscroll_copy = 0

    rclv.selected_card_index += rclv.palette.cards_per_line

    # printing the row info
    current_row: int = rclv.selected_card_index // rclv.palette.cards_per_line
    max_rows: int = len(rclv.main_list_cards_rects)

    rclv.fading_info_text_frame.set_info_text(FadingInfoTextPalette.GET_CURRENT_ROW_SHOWN_INFO_TEXT(current_row+1, max_rows))

    rclv.state = MAIN_LIST_FOCUSED

# moving all rows up
def initialize_move_all_rows_up(rclv: RenderableCardListviewer) -> None:

    # starting up
    rclv.main_list_yscroll_copy = rclv.main_list_yscroll
    # starting the clock
    rclv.rowscrolling_clock.start()

def move_all_rows_up(rclv: RenderableCardListviewer) -> None:

    # getting the percentage moved
    percentage = rclv.rowscrolling_clock.elapsed() / rclv.palette.rowscrolling_all_duration

    if percentage >= 1.0:
        rclv.finalize_move_all_rows_up()
    else:

        rclv.main_list_yscroll = int(
            (1.0 - percentage) * rclv.main_list_yscroll_copy)

def finalize_move_all_rows_up(rclv: RenderableCardListviewer) -> None:

    rclv.main_list_yscroll = 0
    rclv.main_list_yscroll_copy = 0

    # printing the row info
    current_row: int = rclv.selected_card_index // rclv.palette.cards_per_line
    max_rows: int = len(rclv.main_list_cards_rects)

    rclv.fading_info_text_frame.set_info_text(FadingInfoTextPalette.GET_CURRENT_ROW_SHOWN_INFO_TEXT(current_row+1, max_rows))

    rclv.state = MAIN_LIST_FOCUSED

def initialize_deckname_selected_animation(rclv: RenderableCardListviewer) -> None:

    rclv.deckname_rendered_and_positions_copy = rclv.deckname_rendered_and_positions
    rclv.deckname_selected_animation_clock.start()

def deckname_selected_animation(rclv: RenderableCardListviewer) -> None:

    percentage = rclv.deckname_selected_animation_clock.elapsed()\
                    / rclv.palette.menu_palette.deckname_selected_animation_duration

    deckname_animation_frame = None

    if percentage >= 1.0:
        rclv.finalize_deckname_selected_animation()
        return

    elif percentage <= 0.5:

        rp = percentage * 2
        deckname_animation_frame = graphics.apply_margins(
            rclv.deckname_frame, 0.5 * rp, 0.5 * rp)

    else:

        rp = (percentage - 0.5) * 2
        deckname_animation_frame = graphics.apply_margins(
            rclv.deckname_frame, 0.5 * (1.0 - rp), 0.5 * (1.0 - rp))

    rclv.deckname_rendered_and_positions = graphics.render_page_from_chars_color(
        font=rclv.palette.font,
        page=[[(rclv.shown_group, rclv.palette.menu_palette.menu_label_text_color)]],
        frame=deckname_animation_frame,
        text_color=rclv.palette.menu_palette.menu_label_text_color,
        centered=True,
        vertical_centered=True
    )

def finalize_deckname_selected_animation(rclv: RenderableCardListviewer) -> None:

    rclv.deckname_rendered_and_positions = rclv.deckname_rendered_and_positions_copy
    rclv.state = INITIALIZE_DECK_RENAMING_FRAME

def initialize_menu_button_selected_animation(rclv: RenderableCardListviewer) -> None:

    rclv.menu_button_focused_image_rendered_copy = rclv.menu_button_focused_image_rendered.copy()
    rclv.menu_button_focused_image_rendered_pos_copy = rclv.menu_button_focused_image_rendered_pos
    rclv.menu_button_frame_copy = rclv.menu_button_frame.copy()
    rclv.menu_button_selected_animation_clock.start()

def menu_button_selected_animation(rclv: RenderableCardListviewer) -> None:

    percentage = rclv.menu_button_selected_animation_clock.elapsed() / rclv.palette.menu_palette.menu_button_selected_animation_duration

    menu_button_animation_frame = None

    if percentage >= 1.0:
        rclv.finalize_menu_button_selected_animation()
        return

    elif percentage <= 0.5:

        rp = percentage * 2
        menu_button_animation_frame = graphics.apply_margins(
            rclv.menu_button_frame_copy, 0.5 * rp, 0.5 * rp)

    else:

        rp = (percentage - 0.5) * 2
        menu_button_animation_frame = graphics.apply_margins(
            rclv.menu_button_frame_copy, 0.5 * (1.0 - rp), 0.5 * (1.0 - rp))

    rclv.menu_button_frame = menu_button_animation_frame
    rclv.menu_button_focused_image_rendered, rclv.menu_button_focused_image_rendered_pos = graphics.img_load_and_position_smoothscale(
        rclv.palette.menu_palette.menu_button_focused_image, rclv.menu_button_frame)

def finalize_menu_button_selected_animation(rclv: RenderableCardListviewer) -> None:

    rclv.menu_button_focused_image_rendered = rclv.menu_button_focused_image_rendered_copy
    rclv.menu_button_focused_image_rendered_pos = rclv.menu_button_focused_image_rendered_pos_copy
    rclv.menu_button_frame = rclv.menu_button_frame_copy
    rclv.state = DROPDOWN_MENU_ACTIVE
    rclv.dropdown_menu.unselect_options()

def initialize_deck_renaming_frame(rclv: RenderableCardListviewer) -> None:

    rclv.focused_text_input_subframe = FocusedTextInputFrame(
                                                                frame_dim=rclv.frame_dim,
                                                                focus_group=SUBFRAME_FOCUS_GROUP,
                                                                parent_frame=rclv,
                                                                data=rclv.data
                                                            )
    rclv.focused_text_input_subframe.set_input_text(rclv.shown_group)
    rclv.state = DECK_RENAMING_FRAME_ACTIVE

    rclv.clear_pygame_events()

def initialize_deck_creation_frame(rclv: RenderableCardListviewer) -> None:

    rclv.focused_text_input_subframe = FocusedTextInputFrame(
                                                                frame_dim=rclv.frame_dim,
                                                                focus_group=SUBFRAME_FOCUS_GROUP,
                                                                parent_frame=rclv,
                                                                data=rclv.data
                                                            )
    rclv.focused_text_input_subframe.set_input_text("")
    rclv.state = DECK_CREATION_FRAME_ACTIVE

    rclv.clear_pygame_events()

def finalize_deck_creation_frame(rclv: RenderableCardListviewer) -> None:

    if rclv.focused_text_input_subframe.exit_with_escape():
        rclv.focused_text_input_subframe = None
        rclv.state = NOTHING_FOCUSED

    elif rclv.focused_text_input_subframe.exit_with_enter():

        text = rclv.focused_text_input_subframe.get_input_text()

        if not text\
                or text in list(rclv.groups.keys()):

            rclv.fading_info_text_frame.set_info_text(RenderableCardListviewer.DECKNAME_ALREADY_EXISTS_INFO_TEXT)

            rclv.focused_text_input_subframe.reset_exit_flag()
            rclv.focused_text_input_subframe.reset_exit_type()

        else:

            rclv.focused_text_input_subframe = None

            rclv.add_group(
                text,
                cardlist={},
                is_mutable=True,
                is_copylist=False,
                is_renamable=True
            )

            rclv.shown_group = text
            rclv.reload_current_group()
            rclv.reload_dropdown_menu_with_progress()

            rclv.state = NOTHING_FOCUSED
            rclv.focus()

def card_pressed_animation(rclv: RenderableCardListviewer) -> None:

    percentage = rclv.enter_clock.elapsed() / rclv.palette.time_until_long_enter_pressed
    percentage = min(percentage, 1.0)

    rclv.enter_pressed_on_card_percentage = percentage
    # changing the frame dimensions

    main_list_index, img_rect, txt_rect, cy = rclv.cards_dict_before_enter
    card_id_index, main_list_cards_index, _1, _2 = rclv.cards_rects_before_enter[
        rclv.cards_rects_before_enter_index]

    size_margin = rclv.palette.card_pressed_size_change_percentage * percentage
    img_rect = graphics.apply_margins(img_rect, size_margin, size_margin)
    txt_rect = graphics.apply_margins(txt_rect, size_margin, size_margin)

    rclv.main_list_cards_dict[card_id_index] = (
        main_list_index, img_rect, txt_rect, cy)
    rclv.main_list_cards_rects[cy][rclv.cards_rects_before_enter_index] = (
        card_id_index, main_list_cards_index, img_rect, txt_rect)

def initialize_card_snapback_animation(rclv: RenderableCardListviewer) -> None:
    rclv.card_snapback_clock.start()

def card_snapback_animation(rclv: RenderableCardListviewer) -> None:

    percentage = rclv.card_snapback_clock.elapsed() / rclv.palette.card_snapback_duration

    if percentage >= 1.0:
        rclv.finalize_card_snapback_animation()
    else:

        main_list_index, img_rect, txt_rect, cy = rclv.cards_dict_before_enter
        card_id_index, main_list_cards_index, _1, _2 = rclv.cards_rects_before_enter[
            rclv.cards_rects_before_enter_index]

        size_margin = (rclv.enter_pressed_on_card_percentage *
                       rclv.palette.card_pressed_size_change_percentage) * (1.0 - percentage)
        img_rect = graphics.apply_margins(
            img_rect, size_margin, size_margin)
        txt_rect = graphics.apply_margins(
            txt_rect, size_margin, size_margin)

        rclv.main_list_cards_dict[card_id_index] = (
            main_list_index, img_rect, txt_rect, cy)
        rclv.main_list_cards_rects[cy][rclv.cards_rects_before_enter_index] = (
            card_id_index, main_list_cards_index, img_rect, txt_rect)

def finalize_card_snapback_animation(rclv: RenderableCardListviewer) -> None:

    main_list_index, img_rect, txt_rect, cy = rclv.cards_dict_before_enter
    card_id_index, main_list_cards_index, _1, _2 = rclv.cards_rects_before_enter[
        rclv.cards_rects_before_enter_index]

    rclv.main_list_cards_dict[card_id_index] = rclv.cards_dict_before_enter
    rclv.main_list_cards_rects[cy][rclv.cards_rects_before_enter_index] = (
        card_id_index, main_list_cards_index, img_rect, txt_rect)

    rclv.state = MAIN_LIST_FOCUSED

    if fequal(rclv.enter_pressed_on_card_percentage, 1.0):
        rclv.long_enter_pressed()
    else:
        rclv.enter_pressed()

def initialize_cardinfo_frame(rclv: RenderableCardListviewer) -> None:
    """
    Initializes the cardinfo frame by sliding in.
    """

    # getting the class and most specific info
    cclass: Type[PlaysetEntity] = rclv.main_list_cards[rclv.selected_card_index][0]
    # getting the info class
    cinfo: Renderable_CardInfo = cclass.info()
    cinfo_class: Type[Renderable_CardInfo] = type(cinfo)
    # now getting the most specific cardinfo class
    cinfo_frame_class: Type[CardinfoFrame] = map_cardinfo_to_info_frame(
        cinfo_class=cinfo_class)
    # now initializing the cardinfo
    if issubclass(cinfo_frame_class, ExplorerInfoFrame):
        # special initialization
        rclv.cardinfo_frame = cinfo_frame_class(
            explorer_enum=cinfo.card_enum,
            modules=rclv.modules,
            frame_dim=pygame.Rect(0, 0, rclv.width, rclv.height),
            data=rclv.data,
            parent_frame=rclv,
            focus_group=rclv.focus_group,
            has_focus=True,

            shown_side=CardinfoFrame.RIGHT_SIDE,
            start_position=(rclv.width // 2, 0),
            end_position=(0, 0),
            slide_duration=rclv.palette.cardinfo_frame_sliding_duration
        )

    elif issubclass(cinfo_frame_class, CardinfoFrame):
        # normal cardinfo frame initialization
        rclv.cardinfo_frame = cinfo_frame_class(
            cardinfo=cinfo,
            frame_dim=pygame.Rect(0, 0, rclv.width, rclv.height),
            data=rclv.data,
            parent_frame=rclv,
            focus_group=rclv.focus_group,
            has_focus=True,

            shown_side=CardinfoFrame.RIGHT_SIDE,
            start_position=(rclv.width // 2, 0),
            end_position=(0, 0),
            slide_duration=rclv.palette.cardinfo_frame_sliding_duration
        )

    # sliding in, and setting state
    rclv.cardinfo_frame.start_sliding_in()
    rclv.state = CARDINFO_SLIDING_IN
