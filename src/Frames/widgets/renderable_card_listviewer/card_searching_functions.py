"""
This class handles
the searching functionality of
RenderableCardListviewer
"""

from __future__ import annotations
from typing import Any, Type, Callable, override, TYPE_CHECKING

import pygame
import re

from constants import (
                        point_t,
                        Colors,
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

    if not searchstring:
        return (Cardgroup.copy_cardlist(cardlist), Cardgroup.cardorder_from_cardlist(cardlist))

    #removing whitespaces
    searchstring = re.sub(REMOVE_WHITESPACE_PATTERN, "", searchstring)

    ignore_case: bool = False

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

    if not searchstring and (len(tag_patterns) > 0 or len(tag_attribute_patterns) > 0):
        #search by tags only
        for tag_pattern in tag_patterns:
            for (tag, ple_set) in rclv.tag_to_playset_entities.items():

                str_enum: str = Tag_Template.tag_to_enum[tag]

                try:
                    res: re.Pattern = re.search(tag_pattern, str_enum)

                    if res:
                        for ple in ple_set:
                            new_cardlist[ple] = cardlist[ple]
                except re.PatternError:
                    pass

        for tag_pattern in tag_attribute_patterns:
            tag_name, attribute_name, comparator, attribute_value = tag_pattern
            for (tag, ple_set) in rclv.tag_to_playset_entities.items():

                str_enum: str = Tag_Template.tag_to_enum[tag]

                try:
                    res: re.Pattern = re.search(tag_pattern, str_enum)

                    if res:
                        for ple in ple_set:

                            cinfo: Renderable_CardInfo = ple.info()

                            #checking the tags
                            tag_instances: list[Tag_Template] = [] #the instances of the tags matching the type
                            for tag_instance in cinfo.tags:

                                if type(tag_instance) == tag:
                                    tag_instances.append(tag_instance)

                            #now if any attribute matches, add the card
                            attr_matched: bool = False

                            for inst in tag_instances:

                                inst_vars = vars(inst)
                                if attribute_name not in inst_vars:
                                    continue

                                if comparator == "=":

                                    attr_val = str(inst_vars[attribute_name])
                                    


                            new_cardlist[ple] = cardlist[ple]
                except re.PatternError:
                    pass


    else:

        #searching by name
        for (ple, amount) in cardlist.items():

            cinfo: Renderable_CardInfo = ple.info()
            try:
                res: re.Match = re.search(searchstring, graphics.page_to_str(cinfo.name), search_flags)
                if res:
                    new_cardlist[ple] = amount
            except re.PatternError:
                pass

    return (new_cardlist, Cardgroup.cardorder_from_cardlist(new_cardlist))
