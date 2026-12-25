"""
This class handles
the searching functionality of
RenderableCardListviewer
"""

from __future__ import annotations
from typing import Any, Type, Callable, override, TYPE_CHECKING

import pygame
import re
from pprint import pprint

from constants import (
                        point_t,
                        Colors,
                        TYPE_COMPARE_FSTRINGS,
                        REGISTER_COMPARE_FSTRING,
                        COMPARE_AS_TYPE
                        )
import graphics
from cardgroup import Cardgroup

from templates.renderable_cardinfo import Renderable_CardInfo
from templates.playset_entity import PlaysetEntity
from templates.tag_template import Tag_Template

from Frames.widgets.text_input import TextInput

from Frames.widgets.renderable_card_listviewer.constants import *
from Frames.widgets.renderable_card_listviewer.states import *

if TYPE_CHECKING:
    from Frames.widgets.renderable_card_listviewer.renderable_card_listviewer import RenderableCardListviewer
    from cardgroup import (
                            cardlist_t,
                            cardorder_t,
                            group_t
                            )
    from graphics import (
                            page_t,
                            colored_page_t,
                            surface_with_position_t,
                            rendered_surface_position_tuples_t
                            )


def _construct_card_selection_during_searching(rclv: RenderableCardListviewer) -> None:
    """
    Construct the data structure used for keeping the card selection consistent.

    Assumes the main_list_cards of the searched group are still loaded.
    """

    if (rclv.searched_group not in rclv.selection_state_selected_indices):
        rclv.card_selection_during_searching = {}
    else:

        rclv.card_selection_during_searching = {}

        for (idx, selected) in rclv.selection_state_selected_indices[rclv.searched_group].items():

            if not selected or idx == SELECTED_CARDS_AMOUNT_KEY:
                continue

            ret = rclv.get_card_with_amount(idx)

            if ret is None:
                continue

            ctype, amount = ret

            if (ctype not in rclv.card_selection_during_searching):
                rclv.card_selection_during_searching[ctype] = 0

            rclv.card_selection_during_searching[ctype] += amount

def _deconstruct_card_selection_during_searching(rclv: RenderableCardListviewer) -> None:
    """
    Deconstructs the card selection, and transfers the selected cards
    to the searched group.
    """

    cardorder: cardorder_t = Cardgroup.cardorder(rclv.groups[rclv.shown_group])

    rclv.selection_state_selected_indices[rclv.shown_group]= {}
    selected_index_dict: dict[Any, Any] = rclv.selection_state_selected_indices[rclv.shown_group]

    available_selections: dict[Type[PlaysetEntity, int]] = rclv.card_selection_during_searching

    max_selected_cards: int = sum(available_selections.values())

    idx: int = 0
    selected_cards_amount: int = 0
    for (ctype, amount) in cardorder:

        if ctype in available_selections and available_selections[ctype] > 0:

            new_selected_cards: int = min(amount, available_selections[ctype])
            selected_index_dict.update({idx + i: True for i in range(new_selected_cards)})
            available_selections[ctype] -= new_selected_cards

            selected_cards_amount += new_selected_cards

            if (selected_cards_amount >= max_selected_cards):
                break


        idx += amount

    selected_index_dict[SELECTED_CARDS_AMOUNT_KEY] = selected_cards_amount

    rclv.card_selection_during_searching = None


def _create_selection_group_for_searchgroup(rclv: RenderableCardListviewer) -> None:
    """
    Creates a selection group for the searchgroup based on the group
    being searched.

    Needs the search group to already be created.
    """

    cardorder: cardorder_t = Cardgroup.cardorder(rclv.groups[SEARCH_GROUP_KEY])

    rclv.selection_state_selected_indices[SEARCH_GROUP_KEY]= {}
    selected_index_dict: dict[Any, Any] = rclv.selection_state_selected_indices[SEARCH_GROUP_KEY]

    available_selections: dict[Type[PlaysetEntity, int]] = rclv.card_selection_during_searching.copy()

    max_selected_cards: int = sum(available_selections.values())

    idx: int = 0
    selected_cards_amount: int = 0
    for (ctype, amount) in cardorder:

        if ctype in available_selections and available_selections[ctype] > 0:

            new_selected_cards: int = min(amount, available_selections[ctype])
            selected_index_dict.update({idx + i: True for i in range(new_selected_cards)})
            available_selections[ctype] -= new_selected_cards

            selected_cards_amount += new_selected_cards

            if (selected_cards_amount >= max_selected_cards):
                break


        idx += amount

    selected_index_dict[SELECTED_CARDS_AMOUNT_KEY] = selected_cards_amount


def initialize_searching(rclv: RenderableCardListviewer) -> None:
    """
    Initializes

    the searching functionality.
    """

    rclv.searching_active = True
    rclv.state = SEARCHING_TEXTINPUT_FOCUSED
    rclv.main_list_view_state = SHOW_SEARCH

    rclv.searched_group = rclv.shown_group
    rclv.missing_cards_from_full_cardlist_indices = set()

    _construct_card_selection_during_searching(rclv)

    rclv.create_searching_widgets()

    rclv.create_searchgroup(searchstring="")
    rclv.shown_group = SEARCH_GROUP_KEY
    rclv.reload_current_group(keep_current_state=False)

    rclv.clear_pygame_events()
    rclv.searching_text_input.focus()

def create_searchgroup(
                        rclv: RenderableCardListviewer,
                        searchstring: str = ""
                        ) -> None:
    """
    Creates the searchgroup based on the searchstring and the full cardlist included.

    If full_cardlist_included == True, full cardlist cards will be added to the group.
    """

    full_cardlist_included = False

    #full cardlist search
    for flag in SEARCH_WITH_FULL_CARDLIST_FLAGS:

        res: re.Match = re.search(flag, searchstring)
        if res:
            searchstring = re.sub(flag, "", searchstring, count=1)
            full_cardlist_included = True

    scardlist: cardlist_t = Cardgroup.cardlist(rclv.groups[rclv.searched_group])
    scardorder: cardorder_t = Cardgroup.cardorder(rclv.groups[rclv.searched_group])

    if full_cardlist_included:

        fcardlist: cardlist_t = Cardgroup.cardlist(rclv.groups[FULL_CARDLIST_NAME])
        fcardorder: cardorder_t = Cardgroup.cardorder(rclv.groups[FULL_CARDLIST_NAME])

        scardlist, scardorder = Cardgroup.merge_cardlists(
                                                            scardlist, scardorder,
                                                            fcardlist, fcardorder
                                                            )

    #now we narrow it down using searching, only if the searchstring exists
    if searchstring:
        scardlist, scardorder = rclv.search_cards(
                                                    cardlist=scardlist,
                                                    searchstring=searchstring
                                                    )

    sgroup: group_t = Cardgroup.create_group(
                                                cardlist=scardlist,
                                                cardorder=scardorder,
                                                is_copylist=False,
                                                is_mutable=False,
                                                is_renamable=False,
                                                is_deleteable=True
                                                )

    rclv.groups[SEARCH_GROUP_KEY] = sgroup
    _create_selection_group_for_searchgroup(rclv)

def search_cards(
                    rclv: RenderableCardListviewer,
                    cardlist: cardlist_t,
                    searchstring: str = ""
                    ) -> tuple[cardlist_t, cardorder_t]:
    """
    This function searches in the given cardlist,
    then returns the cardlist and cardorder.
    """

    new_cardlist: cardlist_t = {}

    tag_patterns: list[str] = [] #includes the group found in SEARCH_TAG_PATTERN
    tag_attribute_patterns: list[tuple[str, str, str, str]] = [] #(tag_name, attribute_name, comparator, attribute_value)

    #removing whitespaces
    searchstring = re.sub(REMOVE_WHITESPACE_PATTERN, "", searchstring)

    ignore_case: bool = False
    searchstring_was_empty: bool = False

    for flag in SEARCH_IGNORE_CASE_FLAGS:
        try:
            res: re.Match = re.search(flag, searchstring)
            if res:
                searchstring = re.sub(flag, "", searchstring, count=1)
                ignore_case = True
        except re.PatternError:
            pass

    #adding tag searches
    tag_pattern_found = True
    while tag_pattern_found:

        try:
            res: re.Match = re.search(SEARCH_TAG_PATTERN, searchstring)
            att_res: re.Match = re.search(SEARCH_TAG_ATTRIBUTE_PATTERN, searchstring)

            if att_res:
                tag_attribute_patterns.append( (att_res.group(1), att_res.group(2), att_res.group(3), att_res.group(4)) )
                searchstring = re.sub(SEARCH_TAG_ATTRIBUTE_PATTERN, "", searchstring)
            elif res:
                tag_patterns.append(res.group(1))
                searchstring = re.sub(SEARCH_TAG_PATTERN, "", searchstring)
            else:
                tag_pattern_found = False
        except re.PatternError:
            tag_pattern_found = False

    #again
    try:

        searchstring = re.sub(REMOVE_WHITESPACE_PATTERN, "", searchstring)

    except re.PatternError:
        pass


    search_flags: int = 0

    if ignore_case:
        search_flags = search_flags | re.I


    search_with_description: bool = False
    try:

        for flag in SEARCH_WITH_DESCRIPTION_FLAGS:

            res: re.Pattern = re.search(flag, searchstring, search_flags)

            if res:
                search_with_description = True
                searchstring = re.sub(flag, "", searchstring)

    except re.PatternError:
        pass


    if not searchstring:

        new_cardlist = Cardgroup.copy_cardlist(cardlist)
        searchstring_was_empty = True

    else:

        for (ple, amount) in cardlist.items():

            cinfo: Renderable_CardInfo = ple.info()
            try:
                res: re.Match = re.search(searchstring, graphics.page_to_str(cinfo.name), search_flags)
                dres: re.Match = None

                if search_with_description:
                    dres = re.search(searchstring, graphics.colored_text_to_str(cinfo.colored_description), search_flags)

                if res or dres:
                    new_cardlist[ple] = amount

            except re.PatternError:
                pass

    tag_templates_from_patterns: list[Type[Tag_Template]] = []
    #finding the tags
    for (tenum, ttype) in rclv.tag_enum_to_tag.items():
        for tag_pattern in tag_patterns:

            res = re.search(tag_pattern, tenum, search_flags)

            if res:
                tag_templates_from_patterns.append(rclv.tag_enum_to_tag[tenum])
                break

    pattern_not_matching_ples: set[PlaysetEntity] = set()

    for (ple, amount) in new_cardlist.items():
        for ttype in tag_templates_from_patterns:

            if ple not in rclv.tag_to_playset_entities[ttype]:
                pattern_not_matching_ples.add(ple)
                break

    for ple in pattern_not_matching_ples:
        del new_cardlist[ple]

    tag_templates_from_attribute_patterns: list[tuple[ Type[Tag_Template], str, str, str ]] = []


    for (tenum, ttype) in rclv.tag_enum_to_tag.items():
        for (tag_pattern, attribute_name, comp_symbol, value) in tag_attribute_patterns:

            res = re.search(rf"{tag_pattern}$", tenum, search_flags)

            if res:
                tag_templates_from_attribute_patterns.append((rclv.tag_enum_to_tag[tenum], attribute_name, comp_symbol, value))
                break


    pattern_not_matching_ples = set()

    for (ple, amount) in new_cardlist.items():

        for (ttype, attribute_name, compare_symbol, value) in tag_templates_from_attribute_patterns:

            if ple not in rclv.tag_to_playset_entities[ttype]:
                pattern_not_matching_ples.add(ple)
                break

            if compare_symbol == "=":
                compare_symbol = "=="

            cinfo: Renderable_CardInfo = ple.info()

            tag_instances: Tag_Template = [tag for tag in cinfo.tags if type(tag) == ttype]

            no_match: bool = True
            #finding the attribute
            for tag in tag_instances:

                tag_vars: dict = vars(tag)
                tag_value: Any = None

                for (attr_name, val) in tag_vars.items():

                    res: re.Pattern = re.search(attribute_name, attr_name)

                    if res:
                        tag_value = val
                        break

                #for the individual tag instances or is used
                is_match: bool = COMPARE_AS_TYPE(
                                            type(tag_value),
                                            tag_value,
                                            value,
                                            compare_symbol
                                            )


                if is_match:
                    no_match = False
                    break


            if no_match:
                pattern_not_matching_ples.add(ple)
                break

    for ple in pattern_not_matching_ples:
        del new_cardlist[ple]



    return (new_cardlist, Cardgroup.cardorder_from_cardlist(new_cardlist))

def try_add_card_from_full_cardlist_in_search(rclv: RenderableCardListviewer) -> None:
    """
    Tries to add the currently selected card to the search group,
    if it is a card from the full cardlist not currently in the
    group searched.
    """

    if not rclv.group_feature_state.group_editing_enabled:
        return

    if rclv.selected_card_index in rclv.missing_cards_from_full_cardlist_indices:
        #the card is in the full cardlist, but not in the current searchgroup
        ple_type: Type[PlaysetEntity] = rclv.get_selected_card_with_amount()[0]
        #now removing one from the full cardlist, then adding it to the search group.
        sg_clist: cardlist_t = Cardgroup.cardlist(rclv.groups[rclv.searched_group])

        if ple_type not in sg_clist:
            sg_clist[ple_type] = 0

        sg_clist[ple_type] += 1

        Cardgroup.cardlist(group=rclv.groups[rclv.searched_group], cardlist=sg_clist)
        Cardgroup.cardorder(group=rclv.groups[rclv.searched_group], cardorder=Cardgroup.cardorder_from_cardlist(sg_clist))
        #removing the card from the missing cards
        rclv.missing_cards_from_full_cardlist_indices.discard(rclv.selected_card_index)


def finalize_card_searching(rclv: RenderableCardListviewer) -> None:
    """
    Finalizes the card searching process.
    """
    rclv.searching_active = True
    rclv.state = NOTHING_FOCUSED
    rclv.main_list_view_state = SHOW_EACH_CARD

    rclv.shown_group = rclv.searched_group
    rclv.searched_group = None
    rclv.missing_cards_from_full_cardlist_indices = None

    rclv.focus()

    rclv.searching_description_text = None
    rclv.searching_text_input = None

    del rclv.groups[SEARCH_GROUP_KEY]

    rclv.searching_active = False
    rclv.reload_current_group(keep_current_state=False)

    #deconstructing the card selection
    _deconstruct_card_selection_during_searching(rclv)

    rclv.clear_pygame_events()
