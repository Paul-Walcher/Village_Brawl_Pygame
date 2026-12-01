"""
Provides the functions for group importing.
"""
from __future__ import annotations
from typing import Any, Type, Callable, override, TYPE_CHECKING

import pygame

import graphics
from constants import Colors
from cardgroup import Cardgroup
from Frames.widgets.popup import Popup

from Frames.widgets.renderable_card_listviewer.states import *

if TYPE_CHECKING:
    from Frames.widgets.renderable_card_listviewer import RenderableCardListviewer
    from cardgroup import (cardlist_t, cardorder_t, group_t)


def initialize_group_importing(rclv: RenderableCardListviewer) -> None:
    """
    Initializes group importing.
    Creates the popup, then changes the state.
    """

    if rclv.group_import_tuple is None:
        return

    import_into_group, import_from_group = rclv.group_import_tuple

    rclv.group_importing_popup = Popup(
        frame_dim=rclv.popup_frame_dim,
        data=None,
        parent_frame=rclv,
        focus_group=rclv.focus_group,
        has_focus=True,
        font=rclv.palette.font,
        text=[
            [("Do you really want", Colors.WHITE)],
            [("to import group",
              Colors.WHITE)],
            [(f"{import_from_group} into",
              Colors.WHITE)],
            [(f"{import_into_group}?",
              Colors.WHITE)]
        ],
        background_color=Colors.BLACK,
        options=[
            Popup.Option(
                option_text=graphics.str_to_colored_page(
                    text="YES", text_color=Colors.WHITE),
                highlighted_option_text=graphics.str_to_colored_page(
                    text="YES", text_color=Colors.BLACK),
                background_color=Colors.BLACK,
                highlighted_background_color=Colors.CYAN
            ),
            Popup.Option(
                option_text=graphics.str_to_colored_page(
                    text="NO", text_color=Colors.WHITE),
                highlighted_option_text=graphics.str_to_colored_page(
                    text="NO", text_color=Colors.BLACK),
                background_color=Colors.BLACK,
                highlighted_background_color=Colors.CYAN
            )
        ]
    )

    rclv.clear_pygame_events()

    rclv.state = GROUP_IMPORTING_POPUP_SHOWN

def trigger_group_importing(rclv: RenderableCardListviewer) -> None:
    """
    Actually handles the group importing.
    This directly changes the group in rclv.groups.
    """

    import_into_groupname, import_from_groupname = rclv.group_import_tuple
    import_into_group, import_from_group = rclv.groups[
        import_into_groupname], rclv.groups[import_from_groupname]

    into_group_clist: cardlist_t = Cardgroup.cardlist(import_into_group)
    from_group_clist: cardlist_t = Cardgroup.cardlist(import_from_group)

    new_dict = into_group_clist.copy()

    for (cardclass, amount) in from_group_clist.items():

        if cardclass not in new_dict:
            new_dict[cardclass] = 0

        new_dict[cardclass] += amount

    # adding the new group
    Cardgroup.cardlist(group=import_into_group, cardlist=new_dict)

    # setting the cardorder
    prev_order: cardorder_t = Cardgroup.cardorder(import_into_group)
    if prev_order is None:
        prev_order = []
    from_order: cardorder_t = Cardgroup.cardorder(import_from_group)
    if from_order is None:
        from_order = []

    prev_order.extend(from_order)

    Cardgroup.cardorder(group=import_into_group, cardorder=prev_order)

    if import_into_groupname == rclv.shown_group:
        rclv.reload_current_group(keep_current_state=False)

    rclv.group_import_tuple = None
