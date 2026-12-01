"""
Provides the functions to operate on groups inside the renderable card listviewer.
"""
from __future__ import annotations
from typing import Any, Type, Callable, override, TYPE_CHECKING

type listviewer_cardlist_element_t = tuple[Type[Renderable_CardInfo], int]
type listviewer_cardlist_t = list[listviewer_cardlist_element_t]

import graphics
from cardgroup import Cardgroup
from constants import (
                        INFINITE,
                        Colors
                        )
from Frames.widgets.popup import Popup
from Frames.cardinfo_frames import *
from templates.renderable_cardinfo import Renderable_CardInfo
from templates.playset_entity import PlaysetEntity

from Frames.widgets.renderable_card_listviewer.states import *

if TYPE_CHECKING:
    from Frames.widgets.renderable_card_listviewer.renderable_card_listviewer import RenderableCardListviewer
    from cardgroup import cardlist_t, cardorder_t, group_t

def reload_current_group(rclv: RenderableCardListviewer, keep_current_state: bool = False) -> None:
    """
    Does all rerendering needed after
    changing the current group,
    or anything in the current group.
    """

    rclv.create_deckname_text()
    rclv.create_decksize_text()
    rclv.recalculate_main_list_positions(keep_current_state=keep_current_state)

    rclv.raise_prerender_flag()

def get_shown_group_decksize(rclv: RenderableCardListviewer) -> int:
    """
    Returns the number of cards in the currently shown group.
    """
    return sum(Cardgroup.cardlist(rclv.groups[rclv.shown_group]).values())

def add_group(
                rclv,
                groupname: str,
                cardlist: cardlist_t = None,
                is_mutable: bool = True,
                is_copylist: bool = False,
                is_renamable: bool = True,

                max_cards_selected: int = INFINITE,
                max_size: int = INFINITE

                ) -> bool:
    """
    This creates a mew group with the given variables.
    Returns True on success, False on failure.
    """

    if not groupname or groupname in list(rclv.groups.keys()):
        return False

    if len(rclv.groups) - 1 >= rclv.max_group_number:
        # create info
        rclv.fading_info_text_frame.set_info_text(rclv.MAX_GROUP_NUMBER_REACHED_INFO_TEXT)

    if cardlist is None:
        cardlist = {}

    group: group_t = Cardgroup.create_group(
        cardlist=cardlist,
        is_copylist=is_copylist,
        is_mutable=is_mutable,
        is_renamable=is_renamable,
        max_cards_selected=max_cards_selected,
        max_size=max_size
    )

    rclv.groups[groupname] = group

    return True

def initialize_group_deletion(rclv: RenderableCardListviewer, group_to_delete: str) -> None:
    """
    Initializes group deletion.
    Creates the popup, then changes the state.
    """

    rclv.group_deletion_popup = Popup(
        frame_dim=rclv.popup_frame_dim,
        data=None,
        parent_frame=rclv,
        focus_group=rclv.focus_group,
        has_focus=True,
        font=rclv.palette.font,
        text=[
            [("Do you really want", Colors.WHITE)],
            [("to delete group",
              Colors.WHITE)],
            [(f"{group_to_delete}?",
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

    rclv.group_to_delete = group_to_delete
    rclv.state = GROUP_DELETION_POPUP_SHOWN

def delete_group(rclv: RenderableCardListviewer, group_to_delete: str) -> None:
    """
    Deletes the current group.
    """

    if group_to_delete in rclv.selection_state_selected_indices:
        del rclv.selection_state_selected_indices[group_to_delete]

    del rclv.groups[group_to_delete]

    if rclv.shown_group == group_to_delete:
        # any random group will do. At least the full cardlist will be available.
        rclv.shown_group = list(rclv.groups.keys())[0]
        rclv.rerender()

    else:
        # only reconstruct the dropdownmenu
        rclv.create_dropdown_menu()

    rclv.group_to_delete = None

# ==================================
# EXTERNAL USER ACTIONS
# ==================================

def save_current_group_state(
    rclv: RenderableCardListviewer
    ) -> None:
    """
    Saves the current group state into rclv.groups.
    Be aware that rclv.groups is only a deepcopy of the given
    groups in __init__.
    """

    group_dict: group_t = rclv.groups[rclv.shown_group]
    # creating the cardlist
    cardlist_dict: cardlist_t = {}
    # filling the cardlist.
    # Filling is independent from the cardlist, since the values
    # for each cardclass will be summed.
    for (cardclass, amount) in rclv.main_list_cards:

        if cardclass not in cardlist_dict:
            cardlist_dict[cardclass] = 0

        cardlist_dict[cardclass] += amount

    new_group: group_t = Cardgroup.copy_group(
        rclv.groups[rclv.shown_group])
    Cardgroup.cardlist(group=new_group, cardlist=cardlist_dict)
    # setting the cardorder
    last_cardorder: cardorder_t = Cardgroup.cardorder(group_dict)
    Cardgroup.cardorder(group=new_group, cardorder=last_cardorder)

    # saving to the current groups
    rclv.groups[rclv.shown_group] = new_group

    # we do not need to change anything else, since all changes would have
    # been registered in the current variables.

def increase_selected_card_amount(rclv: RenderableCardListviewer, amount: int) -> bool:
    """
    Increases the selected card amount by amount.
    Returns True if possible (if the amount stays equal or below
    the cardamount listed for the cardclass in the full cardlist)
    """

    if amount < 0 or rclv.n_cards_shown == 0:
        return False

    if rclv.main_list_view_state in [SHOW_EACH_CARD] and amount > 1:
        # only one decrease possible
        return False

    group_ref: group_t = rclv.groups[rclv.shown_group]

    # checking not to increase over the max size
    groupsize: int = Cardgroup.groupsize(group=group_ref)
    max_size: int = Cardgroup.max_size(group=group_ref)

    if (groupsize + amount > max_size):
        return False

    if Cardgroup.is_copylist(group=group_ref)\
            or not Cardgroup.is_mutable(group=group_ref):

        return False

    # checking if the current list is mutable or a copylists
    main_list_cards_index, \
        img_rect, \
        text_rect, \
        cy = rclv.main_list_cards_dict[rclv.selected_card_index]

    cardclass, current_amount = rclv.main_list_cards[main_list_cards_index]

    max_amount = rclv.groups[FULL_CARDLIST_NAME][cardclass]

    if (current_amount + amount > max_amount):
        # not possible
        return False
    else:

        rclv.main_list_cards[main_list_cards_index] = (
            cardclass, current_amount + amount)

    # we need prerendering
    if rclv.main_list_view_state in [SHOW_WITH_AMOUNT]:
        rclv.raise_prerender_flag()
        rclv.create_decksize_text()
    elif rclv.main_list_view_state in [SHOW_EACH_CARD]:
        # recalculating the rects, but saving yscroll
        rclv.recalculate_main_list_positions(keep_current_state=True)
        rclv.raise_prerender_flag()

    return True

def decrease_selected_card_amount(rclv: RenderableCardListviewer, amount: int) -> bool:
    """
    Decreases the selected card amount by amount.
    Returns True if possible (if the amount stays above or equal to 0)
    else False.
    """

    if amount < 0 or rclv.n_cards_shown == 0:
        return False

    if rclv.main_list_view_state in [SHOW_EACH_CARD] and amount > 1:
        # only one decrease possible
        return False

    group_ref: group_t = rclv.groups[rclv.shown_group]

    if (Cardgroup.is_copylist(group=group_ref) and amount > 1)\
            or not Cardgroup.is_mutable(group=group_ref):

        return False

    main_list_cards_index, \
        img_rect, \
        text_rect, \
        cy = rclv.main_list_cards_dict[rclv.selected_card_index]

    cardclass, current_amount = rclv.main_list_cards[main_list_cards_index]

    if (current_amount - amount < 0):
        # not possible
        return False
    else:
        if (current_amount - amount) == 0:
            # remove the entry
            rclv.main_list_cards.pop(main_list_cards_index)
            if rclv.main_list_view_state in [SHOW_WITH_AMOUNT]:
                rclv.selected_card_index -= 1
        else:
            rclv.main_list_cards[main_list_cards_index] = (
                cardclass, current_amount - amount)

    # the selected index needs to mov

    # we need prerendering
    if rclv.main_list_view_state in [SHOW_WITH_AMOUNT]:
        rclv.raise_prerender_flag()
        rclv.create_decksize_text()
    elif rclv.main_list_view_state in [SHOW_EACH_CARD]:
        rclv.selected_card_index -= 1
        # recalculating the rects, but saving yscroll
        rclv.recalculate_main_list_positions(keep_current_state=True)

    return True

def get_selected_card_with_amount(rclv: RenderableCardListviewer) -> tuple[Type[Renderable_CardInfo], int]:
    """
    Uses card_selection_functions.get_selected_card_with_amount
    Returns the currently selected cardclass with amount.
    """

    if rclv.n_cards_shown == 0:
        return None

    main_list_cards_index, \
        img_rect, \
        text_rect, \
        cy = rclv.main_list_cards_dict[rclv.selected_card_index]

    if rclv.main_list_view_state in [SHOW_WITH_AMOUNT]:
        return rclv.main_list_cards[main_list_cards_index]
    elif rclv.main_list_view_state in [SHOW_EACH_CARD]:
        cclass: Type[Renderable_CardInfo] = None
        amount: int = -1

        cclass, amount = rclv.main_list_cards[main_list_cards_index]

        return (cclass, 1)

def cardorder_from_main_list_cards(rclv: RenderableCardListviewer) -> cardorder_t:
    """
    Returns a cardorder constructed from rclv.main_list_cards.
    """

    if rclv.main_list_cards is None:
        return None

    new_order: cardorder_t = []

    current_cardclass: Type[PlaysetEntity] = None
    current_sum: int = 0

    for (cclass, amount) in rclv.main_list_cards:

        if current_cardclass is None:

            current_cardclass = cclass
            current_sum = 0

        elif current_cardclass != cclass:

            #new entry
            new_order.append( (current_cardclass, current_sum) )

            current_cardclass = cclass
            current_sum = amount

        else:

            #same class
            current_sum += amount

    #now if anything is left append it as well
    if current_cardclass is not None and current_sum > 0:

        new_order.append( (current_cardclass, current_sum) )

    return new_order
