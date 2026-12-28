from __future__ import annotations
from typing import Type, Any, Callable, override, TYPE_CHECKING

from cardgroup import Cardgroup
from templates.renderable_cardinfo import Renderable_CardInfo

from Frames.widgets.renderable_card_listviewer.constants import *
from Frames.widgets.renderable_card_listviewer.fading_info_text_palette import FadingInfoTextPalette

if TYPE_CHECKING:
    from Frames.widgets.renderable_card_listviewer.renderable_card_listviewer import RenderableCardListviewer
    from cardgroup import (group_t, cardlist_t, cardorder_t)

def card_selection_triggered(rclv: RenderableCardListviewer, select_all: bool = False) -> None:
    """
    When a card is supposed to be selected during
    cardselection state.

    If select all all cards of the same cardclass
    inside the group will be selected if the
    current card is not selected, otherwise unselected.
    """
    cgroup: group_t = rclv.groups[rclv.shown_group]
    # getting max selection amount
    max_selected: int = Cardgroup.max_cards_selected(cgroup)

    if rclv.shown_group not in rclv.selection_state_selected_indices:
        rclv.selection_state_selected_indices[rclv.shown_group] = {}
        rclv.selection_state_selected_indices[rclv.shown_group][SELECTED_CARDS_AMOUNT_KEY] = 0
        rclv.selected_cards_to_amount[rclv.shown_group] = {}

    gsdict = rclv.selection_state_selected_indices[rclv.shown_group]
    cadict = rclv.selected_cards_to_amount[rclv.shown_group]
    current_amount = gsdict[SELECTED_CARDS_AMOUNT_KEY]

    # getting the main list index
    mlist_idx = rclv.main_list_cards_dict[rclv.selected_card_index][0]

    cardclass: Type[Renderable_CardInfo] = rclv.main_list_cards[mlist_idx][0]

    amount: int = -1  # amount of cards selected.

    select_state: bool = False

    if rclv.selected_card_index in gsdict:
        select_state = gsdict[rclv.selected_card_index]

    if select_all:

        amount = 0
        for i in range(rclv.n_cards_shown):

            if (rclv.searching_active and i in rclv.missing_cards_from_full_cardlist_indices):
                continue

            cmain_idx: int = rclv.main_list_cards_dict[i][0]
            cclass: Type[Renderable_CardInfo] = rclv.main_list_cards[cmain_idx][0]

            gs_state: bool = False
            if i in gsdict:
                gs_state = gsdict[i]

            if cclass == cardclass and gs_state != select_state:  # we want a select change
                amount += rclv.main_list_cards[cmain_idx][1]

    else:
        amount = rclv.main_list_cards[mlist_idx][1]

    if rclv.selected_card_index not in gsdict\
            or not gsdict[rclv.selected_card_index]:

        if (current_amount + amount) > max_selected:

            rclv.fading_info_text_frame.set_info_text(FadingInfoTextPalette.GET_MAX_SELECTED_CARDS_REACHED_INFO_TEXT(current_amount, max_selected))

        else:

            # select all
            if select_all:

                for i in range(rclv.n_cards_shown):

                    cmain_idx: int = rclv.main_list_cards_dict[i][0]
                    cclass: Type[Renderable_CardInfo] = rclv.main_list_cards[cmain_idx][0]

                    if cclass == cardclass:
                        gsdict[i] = True

            else:
                gsdict[rclv.selected_card_index] = True

            gsdict[SELECTED_CARDS_AMOUNT_KEY] += amount
            if (rclv.searching_active):
                rclv.card_selection_during_searching[cardclass] += amount

            else:

                if (cardclass not in cadict):
                    cadict[cardclass] = 0

                cadict[cardclass] += amount

            rclv.raise_prerender_flag()

    else:

        # select all
        if select_all:

            for i in range(rclv.n_cards_shown):

                cmain_idx: int = rclv.main_list_cards_dict[i][0]
                cclass: Type[Renderable_CardInfo] = rclv.main_list_cards[cmain_idx][0]

                if cclass == cardclass:
                    gsdict[i] = False

        else:
            gsdict[rclv.selected_card_index] = False

        gsdict[SELECTED_CARDS_AMOUNT_KEY] -= amount
        if (rclv.searching_active):
            rclv.card_selection_during_searching[cardclass] -= amount

        else:
            
            if (cardclass not in cadict):
                cadict[cardclass] = 0

            cadict[cardclass] += amount

        rclv.raise_prerender_flag()

def get_selected_cards(rclv: RenderableCardListviewer) -> dict[str, dict[Type[Renderable_CardInfo], int]]:
    """
    Returns a dictionary like:

    {
        groupname: {
                    cardclass: amount
                        }
    },

    which is the selected cards, grouped by groupname and mapped to
    the amount of the same class selected.
    """

    cards_dict: dict[str, dict[Type[Renderable_CardInfo], int]] = {}

    for (groupname, select_dict) in rclv.selection_state_selected_indices.items():

        new_dict: dict[Type[Renderable_CardInfo], int] = {}

        for (id_index, select_state) in select_dict.items():

            if id_index == SELECTED_CARDS_AMOUNT_KEY:
                continue
            # map it to the main list index if it is a selected card
            if select_state:
                main_list_idx: int = rclv.main_list_cards_dict[id_index][0]

                cclass, _ = rclv.main_list_cards[main_list_idx]

                if cclass not in new_dict:
                    new_dict[cclass] = 0

                new_dict[cclass] += 1

        if len(new_dict) > 0:
            cards_dict[groupname] = new_dict

    return cards_dict
