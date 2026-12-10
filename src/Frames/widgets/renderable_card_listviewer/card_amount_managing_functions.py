from __future__ import annotations
from typing import Type, Any, Callable, override, TYPE_CHECKING

import pygame

from templates.renderable_cardinfo import Renderable_CardInfo
from templates.playset_entity import PlaysetEntity
from cardgroup import Cardgroup

from Frames.widgets.renderable_card_listviewer.states import *
from Frames.widgets.renderable_card_listviewer.constants import *

if TYPE_CHECKING:
    from Frames.widgets.renderable_card_listviewer import RenderableCardListviewer
    from cardgroup import (group_t, cardlist_t, cardorder_t)

def initialize_managing_card_amount(rclv: RenderableCardListviewer) -> None:
    """
    Initializes the managing card amount pipeline.
    """

    #getting the managed card
    ple: Type[PlaysetEntity] = None
    amount: int = None

    ple, amount = rclv.get_selected_card_with_amount()

    rclv.amount_managed_card = ple
    rclv.amount_managed_card_current_amount = amount

    #getting the max. amount
    full_cardgroup: group_t = rclv.groups[FULL_CARDLIST_NAME]
    fclist: cardlist_t = Cardgroup.cardlist(full_cardgroup)
    rclv.amount_managed_card_max_amount = fclist[rclv.amount_managed_card]

    #copying the background
    rclv.managing_amount_background_surface = rclv.surface.copy()

    rclv.state = MANAGING_CARD_AMOUNT

def finalize_managing_card_amount(
                                    rclv: RenderableCardListviewer,
                                    change_card_amount: bool = False
                                    ) -> None:
    """
    Deinitializes the managing card amount pipeline.
    If change_card_amount == True, the amount in the shown group will be changed.
    """

    if change_card_amount:

        cgroup: group_t = rclv.groups[rclv.shown_group]
        old_clist: cardlist_t = Cardgroup.cardlist(cgroup)
        old_amount: int = old_clist[rclv.amount_managed_card]

        new_group: group_t = None

        if (rclv.amount_managed_card_current_amount < old_amount):

            new_group = Cardgroup.remove_first_n_of_same_type_from_group(
                                                                            group=cgroup,
                                                                            type_to_remove=rclv.amount_managed_card,
                                                                            amount_to_remove=(old_amount - rclv.amount_managed_card_current_amount)
                                                                            )
        elif (rclv.amount_managed_card_current_amount > old_amount):

            added_cards: int = rclv.amount_managed_card_current_amount - old_amount

            new_group = Cardgroup.add_cards_to_group(
                                                        group=cgroup,
                                                        cardlist={rclv.amount_managed_card: added_cards}
                                                        )


        if (new_group is not None):
            rclv.groups[rclv.shown_group] = new_group

    rclv.amount_managed_card = None
    rclv.amount_managed_card_current_amount = None
    rclv.amount_managed_card_max_amount = None

    rclv.managing_amount_background_surface = None
    rclv.managing_card_amount_final_popup = None

    rclv.state = NOTHING_FOCUSED
    rclv.selected_card_index = -1
