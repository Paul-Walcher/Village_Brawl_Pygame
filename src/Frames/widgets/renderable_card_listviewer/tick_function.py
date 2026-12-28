"""
Provides the tick function for RenderableCardListviewer.
"""
from __future__ import annotations
from typing import Type, Any, Callable, override, TYPE_CHECKING

import pygame

import camera
import graphics
from event_queue_manager import Event
from constants import KeyAlternatives
from context_data import ContextData
from copy import deepcopy

from Frames.frame import Frame
from Frames.widgets.popup import Popup
from Frames.widgets.text_input import TextInput
from Frames.cardinfo_frames import (
                                        CardinfoFrame,
                                        ExplorerInfoFrame,
                                        map_cardinfo_to_info_frame
                                    )
from Frames.widgets.renderable_card_listviewer import keypress_functions

from Frames.widgets.renderable_card_listviewer.states import *
from Frames.widgets.renderable_card_listviewer import card_amount_managing_functions
from Frames.widgets.renderable_card_listviewer.fading_info_text_palette import FadingInfoTextPalette

from Frames.widgets.renderable_card_listviewer import shortcuts

if TYPE_CHECKING:
    from Frames.widgets.renderable_card_listviewer.renderable_card_listviewer import RenderableCardListviewer

def tick(rclv: RenderableCardListviewer) -> None:
    """
    Tick function.
    """

    if rclv.intro_delay_clock.elapsed() >= rclv.intro_delay:
        rclv.manage_pygame_events()

    if rclv.exit_flag_raised():
        return None

    rclv.fading_info_text_frame.tick()

    if rclv.searching_active:
        rclv.searching_text_input.tick()

        for event in rclv.searching_text_input.poll_events():

            if event.type == Frame.EventTypes.VISUAL_UPDATE:
                rclv.raise_prerender_flag()
            elif event.type == TextInput.EventTypes.TEXT_CHANGED:
                if rclv.group_feature_state.search_while_typing:
                    rclv.create_searchgroup(
                                                searchstring=rclv.searching_text_input.get_text()
                                                )
                    rclv.reload_current_group(keep_current_state=False)


    if rclv.is_focused():

        """
        INFO TEXT
        """

        """
        DROPDOWN MENU
        """

        if rclv.state == DROPDOWN_MENU_ACTIVE:
            rclv.dropdown_menu.tick()

            # dropdown events
            dropdown_events = rclv.dropdown_menu.poll_events()

            for event in dropdown_events:
                rclv.handle_dropdown_menu_selection(event)

        """
        STATE ACTIONS
        """
        # non input accepting states
        if rclv.state == MOVING_ONE_ROW_UP:
            rclv.move_one_row_up()
        elif rclv.state == MOVING_ONE_ROW_DOWN:
            rclv.move_one_row_down()
        elif rclv.state == MOVING_ALL_ROWS_UP:
            rclv.move_all_rows_up()
        elif rclv.state == FULL_IMAGE_SHOWN:
            if not rclv.key_pressed(KeyAlternatives.SHOW_IMAGE_KEY):
                rclv.state = MAIN_LIST_FOCUSED
        elif rclv.state == DECKNAME_SELECTED_ANIMATION:
            rclv.deckname_selected_animation()
        elif rclv.state == MENU_BUTTON_SELECTED_ANIMATION:
            rclv.menu_button_selected_animation()
        elif rclv.state == INITIALIZE_DECK_RENAMING_FRAME:
            rclv.initialize_deck_renaming_frame()
        elif rclv.state == CARD_SNAPBACK_ANIMATION:
            rclv.card_snapback_animation()
        elif rclv.state == ENTER_PRESSED:
            if not (rclv.key_pressed(pygame.K_RETURN) or rclv.key_pressed(KeyAlternatives.ENTER_ALTERNATIVE)):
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
            else:
                if rclv.prev_state == MAIN_LIST_FOCUSED and rclv.n_cards_shown > 0:
                    rclv.card_pressed_animation()

        elif rclv.state == MOUSE_ENTER_PRESSED:

            if rclv.prev_state == MAIN_LIST_FOCUSED and rclv.n_cards_shown > 0:
                rclv.card_pressed_animation()

        elif rclv.state == MANAGING_CARD_AMOUNT:

            if rclv.key_clock.elapsed() >= rclv.palette.card_amount_key_delay:

                if rclv.key_pressed(pygame.K_LEFT) or rclv.key_pressed(KeyAlternatives.LEFT_ALTERNATIVE):

                    if rclv.key_pressed(pygame.K_LSHIFT):
                        keypress_functions.card_amount_managing_left_and_shift_pressed(rclv)
                    else:
                        keypress_functions.card_amount_managing_left_pressed(rclv)

                    rclv.key_clock.start()

                elif rclv.key_pressed(pygame.K_RIGHT) or rclv.key_pressed(KeyAlternatives.RIGHT_ALTERNATIVE):

                    if rclv.key_pressed(pygame.K_LSHIFT):
                        keypress_functions.card_amount_managing_right_and_shift_pressed(rclv)
                    else:
                        keypress_functions.card_amount_managing_right_pressed(rclv)

                    rclv.key_clock.start()

                elif rclv.key_pressed(pygame.K_ESCAPE) or rclv.key_pressed(KeyAlternatives.BACK_KEY):
                    rclv.finalize_managing_card_amount(change_card_amount=False)

                elif rclv.key_pressed(pygame.K_RETURN) or rclv.key_pressed(KeyAlternatives.ENTER_ALTERNATIVE):
                    rclv.finalize_managing_card_amount(change_card_amount=True)

        else:

            if (rclv.state == MAIN_LIST_FOCUSED or rclv.state == SEARCHING_ACTIVE):
                if (rclv.group_feature_state.mouse_wheel_scrolling_enabled):
                    if (rclv.wheel_pressed_initial_pos is not None):
                        if (type(rclv.data) == ContextData and rclv.data.mouse_enabled):

                            mpos: point_t = camera.global_camera.get_mouse_position()
                            mpos = graphics.position_relative_point(anchor_point=rclv.frame_dim.topleft, make_relative_point=mpos)

                            scroll_amount = (rclv.main_list_cheight + rclv.main_list_vseparator_size)
                            show_row_amount = scroll_amount // 2
                            max_cy: int = ((len(rclv.main_list_cards) // rclv.palette.cards_per_line) - rclv.palette.cards_per_column + 1) * scroll_amount
                            max_cy = max(max_cy, 0)

                            limit_yscroll: Callable[[int], int] = lambda ys: min(0, max(-max_cy, ys))

                            y_diff: int = (mpos[1] - rclv.wheel_pressed_initial_pos[1])
                            y_diff = max(-rclv.wheel_pressed_yscroll_full_speed_distance, min(y_diff, rclv.wheel_pressed_yscroll_full_speed_distance))

                            yscroll_p: float = y_diff / rclv.wheel_pressed_yscroll_full_speed_distance
                            yscroll_off: int = int(yscroll_p * rclv.palette.yscroll_speed_multiplier * rclv.palette.max_wheel_pressed_scroll_speed_multiplier)

                            rclv.main_list_yscroll -= yscroll_off
                            rclv.main_list_yscroll = limit_yscroll(rclv.main_list_yscroll)



            # accept inputs

            if rclv.key_clock.elapsed() > rclv.key_delay:

                if rclv.key_pressed(pygame.K_ESCAPE):
                    rclv.escape_pressed()
                    rclv.key_clock.start()

                if rclv.key_pressed(pygame.K_LEFT) or rclv.key_pressed(KeyAlternatives.LEFT_ALTERNATIVE):
                    rclv.left_pressed()
                    rclv.key_clock.start()

                if rclv.key_pressed(pygame.K_RIGHT) or rclv.key_pressed(KeyAlternatives.RIGHT_ALTERNATIVE):
                    rclv.right_pressed()
                    rclv.key_clock.start()

                if rclv.key_pressed(pygame.K_UP) or rclv.key_pressed(KeyAlternatives.UP_ALTERNATIVE):
                    rclv.up_pressed()
                    rclv.key_clock.start()

                if rclv.key_pressed(pygame.K_DOWN) or rclv.key_pressed(KeyAlternatives.DOWN_ALTERNATIVE):
                    rclv.down_pressed()
                    rclv.key_clock.start()

                if rclv.key_pressed(KeyAlternatives.SHOW_IMAGE_KEY):
                    rclv.state = FULL_IMAGE_SHOWN
                    rclv.prerender_full_image()
                    rclv.key_clock.start()

                if rclv.key_pressed(pygame.K_RETURN) or rclv.key_pressed(KeyAlternatives.ENTER_ALTERNATIVE):

                    if rclv.state == MAIN_LIST_FOCUSED and rclv.n_cards_shown > 0:
                        rclv.cards_dict_before_enter = rclv.main_list_cards_dict[
                            rclv.selected_card_index]
                        # the cy
                        rclv.cards_rects_before_enter = rclv.main_list_cards_rects[
                            rclv.cards_dict_before_enter[3]]
                        rclv.cards_rects_before_enter_index = [i for i in range(len(
                            rclv.cards_rects_before_enter)) if rclv.cards_rects_before_enter[i][0] == rclv.selected_card_index][0]
                    rclv.state = ENTER_PRESSED
                    rclv.enter_clock.start()
                    rclv.key_clock.start()

                if rclv.key_pressed(pygame.K_BACKSPACE) or rclv.key_pressed(KeyAlternatives.BACK_KEY):
                    rclv.back_pressed()
                    rclv.key_clock.start()

                #shortcuts
                for (combination, func) in shortcuts.shortcut_function_mapping.items():

                    if (all([rclv.key_pressed(K) for K in combination])):
                        func(rclv)
                        rclv.key_clock.start()
                        break
    """
    SUBFRAMES ACTIVE
    """
    if rclv.state == DECK_RENAMING_FRAME_ACTIVE:
        ret = rclv.focused_text_input_subframe.tick()

        if ret is None:

            # setting the groupname
            if rclv.focused_text_input_subframe.exit_with_enter():

                text = rclv.focused_text_input_subframe.get_input_text()

                if not text or text in list(rclv.groups.keys()):

                    rclv.fading_info_text_frame.set_info_text(FadingInfoTextPalette.DECKNAME_ALREADY_EXISTS_INFO_TEXT)


                    rclv.focused_text_input_subframe.reset_exit_flag()
                    rclv.focused_text_input_subframe.reset_exit_type()

                else:

                    data_cp = deepcopy(rclv.groups[rclv.shown_group])
                    del rclv.groups[rclv.shown_group]
                    rclv.shown_group = rclv.focused_text_input_subframe.get_input_text()
                    rclv.groups[rclv.shown_group] = data_cp
                    rclv.focused_text_input_subframe = None
                    rclv.focus()
                    rclv.state = MENU_DECKNAME_FOCUSED
                    rclv.create_deckname_text()
                    rclv.create_dropdown_menu()

            elif rclv.focused_text_input_subframe.exit_with_escape():
                rclv.focused_text_input_subframe = None
                rclv.state = MENU_DECKNAME_FOCUSED

            rclv.focus()

            rclv.key_clock.start()

    elif rclv.state == DECK_CREATION_FRAME_ACTIVE:
        ret = rclv.focused_text_input_subframe.tick()

        if ret is None:
            rclv.finalize_deck_creation_frame()

    elif rclv.state == GROUP_DELETION_POPUP_SHOWN:

        ret: Frame = rclv.group_deletion_popup.tick()

        if ret is None:
            rclv.group_deletion_popup = None
            rclv.group_to_delete = None
            rclv.state = MAIN_LIST_FOCUSED

        else:

            for event in rclv.group_deletion_popup.poll_events():

                if event.type == Popup.EventTypes.OPTION_SELECTED:

                    # checking the option
                    if event.option_index == 0:
                        # YES
                        rclv.delete_group(rclv.group_to_delete)

                    # normal state
                    rclv.focus()
                    rclv.group_deletion_popup = None

                    rclv.state = MAIN_LIST_FOCUSED

                    rclv.group_to_delete = None

        rclv.key_clock.start()

    elif rclv.state == GROUP_IMPORTING_POPUP_SHOWN:

        ret: Frame = rclv.group_importing_popup.tick()

        if ret is None:
            rclv.group_importing_popup = None
            rclv.state = MAIN_LIST_FOCUSED

        else:

            for event in rclv.group_importing_popup.poll_events():

                if event.type == Popup.EventTypes.OPTION_SELECTED:

                    # checking the option
                    if event.option_index == 0:
                        # YES
                        rclv.trigger_group_importing()

                    # normal state
                    rclv.focus()
                    rclv.group_importing_popup = None

                    rclv.state = MAIN_LIST_FOCUSED

        rclv.key_clock.start()

    # ==========================
    # CARDINFO
    # ==========================

    elif rclv.state == CARDINFO_SLIDING_IN:

        ret = rclv.cardinfo_frame.tick()

        if ret is not rclv.cardinfo_frame:
            # start sliding back from the current position
            rclv.cardinfo_frame.set_slide_positions(start_pos=(
                rclv.width // 2, 0), end_pos=(rclv.cardinfo_frame.x, rclv.cardinfo_frame.y))
            rclv.cardinfo_frame.start_sliding_out()

            rclv.state = CARDINFO_SLIDING_OUT

        for event in rclv.cardinfo_frame.poll_events():

            if event.type == CardinfoFrame.EventTypes.SLIDING_IN_FINISHED:
                rclv.cardinfo_frame.finalize_sliding_in()
                rclv.state = CARDINFO_SHOWN

    elif rclv.state == CARDINFO_SHOWN:

        ret = rclv.cardinfo_frame.tick()

        if ret is not rclv.cardinfo_frame:

            rclv.cardinfo_frame.start_sliding_out()
            rclv.cardinfo_frame.reset_exit_flag()
            rclv.state = CARDINFO_SLIDING_OUT

        events: list[Event] = rclv.cardinfo_frame.poll_events()

        for event in events:

            if event.type == Frame.EventTypes.VISUAL_UPDATE:
                rclv.raise_prerender_flag()

    elif rclv.state == CARDINFO_SLIDING_OUT:

        rclv.cardinfo_frame.tick()

        for event in rclv.cardinfo_frame.poll_events():

            if event.type == CardinfoFrame.EventTypes.SLIDING_OUT_FINISHED:
                rclv.cardinfo_frame.finalize_sliding_out()
                rclv.state = MAIN_LIST_FOCUSED

                rclv.cardinfo_frame = None

    elif rclv.state == MANAGING_CARD_AMOUNT_FINAL_POPUP_SHOWN:

        ret: Frame = rclv.amount_managed_final_popup.tick()

        if (ret is None):
            rclv.finalize_managing_card_amount(change_card_amount=False)

        else:
            for event in rclv.amount_managed_final_popup.poll_events():

                if event.type == Frame.EventTypes.VISUAL_UPDATE:
                    rclv.raise_prerender_flag()

                elif event.type == Popup.EventTypes.OPTION_SELECTED:

                    card_amount_managing_functions.handle_final_popup_decision(
                                                                                rclv=rclv,
                                                                                decision_idx=event.option_index
                                                                                )

    # Only redraw when visible state changed, an explicit invalidation was
    # raised elsewhere, or a continuously animated element needs a new frame.
    render_signature = rclv._get_render_signature()
    if (
        render_signature != rclv._last_render_signature
        or rclv._needs_continuous_prerender()
    ):
        rclv.raise_prerender_flag()
    rclv._last_render_signature = render_signature

    # prerendering
    if rclv.prerender_flag_raised():
        rclv.prerender()
        rclv.reset_prerender_flag()

    return rclv
