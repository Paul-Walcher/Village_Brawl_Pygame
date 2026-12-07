"""
This module contains the tag classes.
A tag categorizes a Playset Entity belonging
to the category of cards having the same tag.
"""
from __future__ import annotations
from typing import Type, Any, Callable, override, TYPE_CHECKING

from constants import Colors
from abc import abstractmethod, ABC
from templates.type_enums import TypeEnums
import inspect

if TYPE_CHECKING:
    from graphics import colored_text_t, page_t, colored_page_t, EMPTY_COLORED_PAGE


class Tag_Template(ABC):

    enum_to_tag: dict[str, Type[ Tag_Template ] ] = {}
    tag_to_enum: dict[ Type[ Tag_Template ], str ] = {}

    def __init__(
                self,
                type_enum: int,
                own_enum: str,
                description: colored_text_t = None,
                tag_color: tuple[int, int, int] = Colors.STANDARD_TEXT_COLOR
                ):

        self.type_enum: int = type_enum
        """
        Defines the type of card this tag belongs to.
        """
        self.own_enum: str = own_enum
        """
        Enum identifier for this specific tag class.
        """
        self.description: colored_text_t = description
        """
        The tag description.
        """
        self.tag_tab: str = f" "*10
        """
        Extra indentation for the tag description.
        """
        self.full_tag_tab: str = " " * len(f"{self.own_enum}:") + self.tag_tab
        """
        Full indentation for the description text.
        """
        self.tag_color = tag_color
        """
        Color the description will be printed in.
        """
        self.divider: str = "-" * int(len(self.own_enum) * 1.5)
        """
        Divider between name and data.
        """

        if self.description is None:
            self.description = [] #empty text

        #adding to Tag_Template to str_to_tag
        if self.own_enum not in Tag_Template.enum_to_tag:
            Tag_Template.enum_to_tag[self.own_enum] = type(self)
        if type(self) not in Tag_Template.tag_to_enum:
            Tag_Template.tag_to_enum[type(self)] = self.own_enum


    def __repr__(self):
        """
        Returns the Tag description.
        """
        dstring: str = f"{self.own_enum}: {self.tag_tab}\n{self.divider}\n\n"

        initvars: list[str] = [param.name for param in inspect.signature(type(self)).parameters.values()]

        for var in initvars:
            dstring += f"{var}: {getattr(self, var)}\n\n"

        return dstring

class General_Card_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.GENERAL_CARD, own_enum, description, tag_color)

class General_Supporter_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.GENERAL_SUPPORTER, own_enum, description, tag_color)

class Biome_Card_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.BIOME_CARD, own_enum, description, tag_color)

class Biome_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.BIOME, own_enum, description, tag_color)

class Blueprint_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.BLUEPRINT, own_enum, description, tag_color)

class Boss_Card_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.BOSS_CARD, own_enum, description, tag_color)

class Boss_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.BOSS, own_enum, description, tag_color)

class Building_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.BUILDING, own_enum, description, tag_color)

class Explorer_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.EXPLORER, own_enum, description, tag_color)

class Explorer_Card_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.EXPLORER_CARD, own_enum, description, tag_color)

class Item_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.ITEM, own_enum, description, tag_color)

class Miniboss_Card_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.MINIBOSS_CARD, own_enum, description, tag_color)

class Miniboss_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.MINIBOSS, own_enum, description, tag_color)

class Objective_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.OBJECTIVE, own_enum, description, tag_color)

class Pack_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.PACK, own_enum, description, tag_color)

class Scenario_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.SCENARIO, own_enum, description, tag_color)

class Explorer_Supporter_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.EXPLORER_SUPPORTER, own_enum, description, tag_color)

class Village_Supporter_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.VILLAGE_SUPPORTER, own_enum, description, tag_color)

class Village_Boss_Card_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.VILLAGE_BOSS_CARD, own_enum, description, tag_color)

class Village_Boss_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.VILLAGE_BOSS, own_enum, description, tag_color)

class Village_Card_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.VILLAGE_CARD, own_enum, description, tag_color)

class Village_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.VILLAGE, own_enum, description, tag_color)

class Villager_Tag_Template(Tag_Template):

    def __init__(self, own_enum, description, tag_color=Colors.STANDARD_TEXT_COLOR):
        super().__init__(TypeEnums.VILLAGER, own_enum, description, tag_color)
