"""
Provides the card moving functionality for
RenderableCardListviewer.
"""
from __future__ import annotations
from typing import Type, Any, Callable, override, TYPE_CHECKING

from Frames.widgets.renderable_card_listviewer.sorting_functions import SortingFunctions
from cardgroup import Cardgroup
from collections import OrderedDict
from itertools import islice

if TYPE_CHECKING:
    from Frames.widgets.renderable_card_listviewer.renderable_card_listviewer import RenderableCardListviewer
    from templates.playset_entity import PlaysetEntity
    from cardgroup import (group_t, cardlist_t, cardorder_t)

def initialize_card_moving(rclv: RenderableCardListviewer) -> None:
    """
    Initializes card movement.
    """

    if not rclv.group_feature_state.card_moving_enabled:
        return

    if rclv.searching_active:
        return

    rclv.moving_indices = OrderedDict()
    rclv.moving_indices[rclv.selected_card_index] = True

    rclv.rendered_moving_indices = [rclv.selected_card_index]

    rclv.card_moving_active = True

def add_current_card_to_moving_cards(rclv: RenderableCardListviewer) -> None:
    """
    Adds the current card to the moving cards.
    """

    if not rclv.card_moving_active\
            or (rclv.selected_card_index in rclv.moving_indices and rclv.moving_indices[rclv.selected_card_index]):

        return

    # otherwise add the card
    rclv.moving_indices[rclv.selected_card_index] = True
    if len(rclv.rendered_moving_indices) < (rclv.max_moving_cards_shown)-1:
        rclv.rendered_moving_indices.append(rclv.selected_card_index)

def remove_last_added_card_with_same_cardclass_from_moving_cards(
                                                                    rclv: RenderableCardListviewer,
                                                                    cardclass: Type[PlaysetEntity]
                                                                    ) -> None:
    """
    Removes the last card that was added that has the same cardclass
    as the class given.
    If no card has the same class, this method does nothing.
    """

    if not rclv.card_moving_active:
        return

    index_to_delete: int = None
    for (idx, moving) in reversed(rclv.moving_indices.items()):

        if index_to_delete is not None:
            break

        if moving:

            # getting the cardclass
            main_list_idx: int = rclv.main_list_cards_dict[idx][0]
            idx_cardclass, amount = rclv.main_list_cards[main_list_idx]

            if idx_cardclass == cardclass:
                index_to_delete = idx

    if index_to_delete is not None:
        # deleting
        del rclv.moving_indices[index_to_delete]

        # reforming the moving indices
        if index_to_delete in rclv.rendered_moving_indices:

            rclv.rendered_moving_indices.remove(index_to_delete)

            new_idx: int = -1
            moving: bool = False

            for new_idx, moving in islice(
                rclv.moving_indices.items(),
                rclv.max_moving_cards_shown - 1,
                None
            ):
                if moving:
                    rclv.rendered_moving_indices.append(new_idx)
                    break

        # if we deleted the last entry, finalize the moving
        if len(rclv.moving_indices) == 0:
            rclv.finalize_moving_cards()

def dump_moving_cards(rclv: RenderableCardListviewer, n_cards: int) -> None:
    """
    dumps the first selected n_cards moving cards onto the current card position.
    Starts with the first selected card.
    """

    if n_cards == 0 or not rclv.card_moving_active:
        return

    # getting the first indices
    first_n_indices: list[int] = []

    for (idx, moving) in (rclv.moving_indices.items()):

        if moving:
            first_n_indices.append(idx)

        if len(first_n_indices) == n_cards:
            break

    if len(first_n_indices) < n_cards:
        raise RuntimeError("Tried to dump more cards than selected.")

    # deleting the collected indices
    for idx in first_n_indices:
        del rclv.moving_indices[idx]

    #sorting the first n indices
    sorted_first_n_indices: list[int] = first_n_indices.copy()
    sorted_first_n_indices.sort()
    first_skip_idx: int = 0 #first index referencing the element at first_n_indices
                            #since first_n_indices is sorted, if we reach the element skip it
                            #the increase first_skip_idx by 1

    remaining_indices_mapped: OrderedDict[int, int] = OrderedDict()
    """
    Maps the remaining indices of the ordered dict into the new ones.
    """

    current_cardclass: Type[ PlaysetEntity ] = None
    current_sum: int = 0

    new_cardorder: cardorder_t = []

    id_index: int = 0
    true_idx: int = 0 #the true index for the remaining moving cards.

    while id_index < rclv.n_cards_shown:

        #if this is the dump spot
        if id_index == rclv.selected_card_index:

            if (first_skip_idx < len(sorted_first_n_indices) and sorted_first_n_indices[first_skip_idx] == id_index):
                first_skip_idx += 1
                true_idx -= 1 #since it will be increased  later, it gets a sub now
            else:

                #placing the current idx
                mlist_idx: int = rclv.main_list_cards_dict[id_index][0]
                cardclass, amount = rclv.main_list_cards[mlist_idx]

                if current_cardclass is None:
                    current_cardclass = cardclass
                    current_sum = amount

                elif current_cardclass != cardclass:

                    new_cardorder.append( (current_cardclass, current_sum) )

                    current_cardclass = cardclass
                    current_sum = amount

                else:
                    #same cardclass
                    current_sum += amount

            #now adding all
            for dump_idx in first_n_indices:

                mlist_idx: int = rclv.main_list_cards_dict[dump_idx][0]
                cardclass, amount = rclv.main_list_cards[mlist_idx]

                if current_cardclass is None:
                    current_cardclass = cardclass
                    current_sum = amount

                elif current_cardclass != cardclass:

                    new_cardorder.append( (current_cardclass, current_sum) )

                    current_cardclass = cardclass
                    current_sum = amount

                else:
                    #same cardclass
                    current_sum += amount

            #adding the true index
            true_idx += len(first_n_indices) + 1
            id_index += 1

        elif first_skip_idx < len(sorted_first_n_indices) and id_index == sorted_first_n_indices[first_skip_idx]:

            id_index += 1 #skip this index
            first_skip_idx += 1 #skipping 1
            #true index does not increase by 1, since this card should not exist

        else:

            mlist_idx: int = rclv.main_list_cards_dict[id_index][0]
            cardclass, amount = rclv.main_list_cards[mlist_idx]

            if current_cardclass is None:

                current_cardclass = cardclass
                current_sum = amount

            elif current_cardclass != cardclass:

                new_cardorder.append( (current_cardclass, current_sum) )

                current_cardclass = cardclass
                current_sum = amount

            else:
                #same cardclass
                current_sum += amount

            #checking if the id index corresponds to a moving card, if yes, map it
            if id_index in rclv.moving_indices and rclv.moving_indices[id_index]:
                remaining_indices_mapped[id_index] = true_idx

            true_idx += 1 #adding the true index
            id_index += 1

    #adding the last card
    if current_cardclass is not None and current_sum > 0:
        new_cardorder.append( (current_cardclass, current_sum) )

    #creating the new moving indices
    rclv.moving_indices = OrderedDict()
    for (idx, true_idx) in remaining_indices_mapped.items():
        rclv.moving_indices[true_idx] = True
    # creating new rendered movnig indices
    rclv.rendered_moving_indices = []
    for idx, moving in rclv.moving_indices.items():

        if (len(rclv.rendered_moving_indices) >= rclv.max_moving_cards_shown):
            break
        if moving:
            rclv.rendered_moving_indices.append(idx)

    #reloading the group
    #since we know the group is of the same size, we can just save the previous selected idx


    Cardgroup.cardorder(group=rclv.groups[rclv.shown_group], cardorder=new_cardorder)
    selected_index_save: int = rclv.selected_card_index
    #setting the sorting function to no order
    rclv.sorting_function = SortingFunctions.no_order

    rclv.reload_current_group(keep_current_state=False)

    rclv.selected_card_index = selected_index_save

    if len(rclv.moving_indices) == 0:
        rclv.finalize_moving_cards()

def finalize_moving_cards(rclv: RenderableCardListviewer) -> None:
    """
    Finalizes the moving state.
    """

    rclv.moving_indices = None
    rclv.rendered_moving_indices = None

    rclv.card_moving_active = False
