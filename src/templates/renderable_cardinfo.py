from __future__ import annotations
from typing import Type, Any, Callable, override, TYPE_CHECKING

import pygame

from constants import Colors, Fonts, fequal, color_t, id_t
import graphics
from graphics import text_t, colored_text_t ,page_t, colored_page_t, surface_with_position_t, rendered_surface_position_tuples_t
from Frames.widgets.textbox import Textbox
from Frames.widgets.label import Label
from templates.type_enums import card_enum_t, type_enum_t, identifier_t

from bisect import bisect_left, bisect_right

if TYPE_CHECKING:
    from templates.playset_entity import PlaysetEntity

class Renderable_CardInfo:
    """
    This class defines how the info  text for a
    card is is rendered. The info text describes the cards
    functionality.

    This class works by first getting the page parts to render with positions
    as a container class using Renderable_CardInfo.get_info_page_parts,
    then some time later rendering the page parts to the given screen by passing
    the container class to Renderable_CardInfo.render_info_page_parts
    """

    tag_to_identifier: dict[ Type[Tag_Template], set[ identifier_t ] ] = {}
    """
    This maps the tag template class to a set of tuples like (type_enum, card_enum),
    representing the cards that have such a tag.
    """

    identifier_to_playset_entity: dict[ identifier_t, Type[PlaysetEntity] ] = {}
    """
    Mapping from an identifier to a playset entity.
    """



    class InfoPagePartContainer:
        """
        Container class for the various items constituating
        the info page.
        """

        def __init__(
                    self,
                    frame_dim: pygame.Rect,
                    headline: Label,
                    image_surface: pygame.Surface,
                    image_pos: tuple[int, int],
                    textbox: Textbox,
                    textbox_pos: tuple[int, int],
                    full_image_surface: pygame.Surface,
                    full_image_pos: tuple[int, int],
                    areas: list[pygame.Rect]
                    ):

            self.frame_dim = frame_dim
            """
            The rectangle defining the pages position, width and length.
            """
            self.headline: Label = headline
            """
            (surface, position) tuples for the headline
            """
            self.image_surface: pygame.Surface = image_surface
            """
            The image surface
            """
            self.image_pos: tuple[int, int] = image_pos
            """
            The image position.
            """
            self.textbox: Textbox = textbox
            """
            The textbox displaying the description text.
            """
            self.textbox_pos: tuple[int, int] = textbox_pos
            """
            (x, y) position of the textbox. This is not relative to
            the frame_dim origin (0, 0), but is (actual_position_inside_frame_dim + frame_dim_origin).
            This is not used for rendering, but can be retreived as info.
            """
            self.full_image_surface: pygame.Surface = full_image_surface
            """
            The full image that will be shown in fullscreen dimensions.
            """
            self.full_image_pos: tuple[int, int] = full_image_pos
            """
            (x, y) of the full image. This is centered inside the fullscreen rectangle.
            """
            self.areas: list[pygame.Rect] = areas
            """
            List of the areas the frame_dim is split up into from top to bottom.
            """

        def tick(self):
            """
            Tick function for updating widgets.
            """
            self.headline.tick()


    def __init__(self,

                card_enum: id_t = None, #reference to the card this cardinfo portrays
                type_enum: id_t = None,
                playset_entity_reference: Type[PlaysetEntity] = None,
                name: page_t = "",
                name_color: color_t = Colors.BLACK,
                description: str = "",
                colored_description: colored_text_t = None,
                card_image_path: str = "",
                standard_image_path: str = "",
                tags: list[Tag_Template] = None,
                description_line_length: int = 40,
                description_lines_per_page: int = 5
                ):

        #for setting card and type enums
        self._tags: list[Tag_Template] = [] #tags are sorted by own_enum
        self._card_enum: id_t = None
        self._type_enum: id_t = None
        self._playset_entity_reference: Type[PlaysetEntity] = None

        self.card_enum: id_t = card_enum
        """
        Reference to the card this cardinfo portrays.
        """
        self.type_enum: id_t = type_enum
        """
        Enum of the type of the card this info refers to.
        """
        self.playset_entity_reference: Type[PlaysetEntity] = playset_entity_reference
        """
        Reference to the Playset entity class this info is about.
        """
        self.name: page_t = name
        """
        Name of the card.
        """
        self.name_color: color_t = name_color
        """
        Color of the headline, which renders the name of this card.
        """
        self._description: str = description
        """
        The description for the card. This will be rendered if
        self._colored_description == None.
        If self._colored_description != None,
        self._colored_description will be rendered instead
        """
        self.card_image_path: str = card_image_path
        """
        Path to the card image.
        """
        self.standard_image_path: str = standard_image_path
        """
        Path to the standard image.
        """
        self._colored_description: colored_text_t = colored_description
        """
        Description of the card in colored form.
        This will always be rendered inside the info page textbox if available.
        """
        if self._colored_description is None or not self._colored_description:
            self._colored_description = [(self._description, Colors.STANDARD_TEXT_COLOR)]

        self._description_line_length: int = description_line_length
        """
        Amount of characters per line in the info page textbox.
        """
        self._description_lines_per_page: int = description_lines_per_page
        """
        Amount of lines per page in the info page text box.
        """
        self._description_pages: list[page_t] = graphics.page_by_chars(self._description, self._description_line_length, self._description_lines_per_page)
        """
        List of pages for the info page textbox.
        """
        self._colored_description_pages: list[colored_page_t] = graphics.page_by_chars_color(self._colored_description, self._description_line_length, self._description_lines_per_page)
        """
        List of colored pages for the info textbox
        """
        self._n_pages: int = len(self._description_pages)
        """
        Number of pages in the standard (not colored) description.
        """
        self._n_pages_color = (len(self._colored_description_pages) if self._colored_description_pages is not None else -1)
        """
        Number of pages in the colored description. Is -1 if self._colored_description_pages is None.
        """

    def identifier(self) -> identifier_t:
        """
        Returns the identifier.
        """
        return (self.card_enum, self.type_enum)

    def add_tag(self, tag: Tag_Template) -> None:
        """
        Adds the given tag to the existing tags.
        """
        if self._tags is None:
            self._tags = []

        insertion_point: int = bisect_left(self._tags, id(type(tag)), key=lambda innert_tag: id(type(innert_tag)))
        self._tags.insert(insertion_point, tag)

    def remove_tags(
                    self,
                    tag_t: Type[Tag_Template],
                    condition: Callable[[Tag_Template], bool] | None = None
                ) -> list[Tag_Template]:
        """
        Removes the tags of the given type that satisfy the condition.
        Returns the removed Tag Templates.
        """

        if self._tags is None:
            return []

        # Getting indices
        left_idx: int = bisect_left(
            self._tags,
            id(tag_t),
            key=lambda inner_tag: id(type(inner_tag))
        )

        right_idx: int = bisect_right(
            self._tags,
            id(tag_t),
            key=lambda inner_tag: id(type(inner_tag))
        )

        same_type_tags = self._tags[left_idx:right_idx]

        if condition is None:
            del self._tags[left_idx:right_idx]
            return same_type_tags

        removed_tags: list[Tag_Template] = []
        remaining_tags: list[Tag_Template] = []

        for tag in same_type_tags:
            if condition(tag):
                removed_tags.append(tag)
            else:
                remaining_tags.append(tag)

        self._tags[left_idx:right_idx] = remaining_tags

        return removed_tags

    def get_tags(
                    self,
                    tag_t: Type[Tag_Template],
                    condition: Callable[[Tag_Template], bool] | None = None
                ) -> list[Tag_Template]:
        """
        Removes the tags of the given type that satisfy the condition.
        Returns the removed Tag Templates.
        """

        if self._tags is None:
            return []

        # Getting indices
        left_idx: int = bisect_left(
            self._tags,
            id(tag_t),
            key=lambda inner_tag: id(type(inner_tag))
        )

        right_idx: int = bisect_right(
            self._tags,
            id(tag_t),
            key=lambda inner_tag: id(type(inner_tag))
        )

        same_type_tags = self._tags[left_idx:right_idx]

        if condition is not None:
            same_type_tags = [tag for tag in same_type_tags if condition(tag)]

        return same_type_tags

    def _remove_enums_from_mappings(self) -> None:
        """
        Removes all references of this cards enums
        for all of its tags in tag_to_identifier
        """

        if (self.card_enum is None or self.type_enum is None or self._tags is None):
            return

        enums: tuple[id_t, id_t] = (self.type_enum, self.card_enum)
        for tag in self._tags:
            Renderable_CardInfo.tag_to_identifier[ type(tag) ].discard(enums)

    def _add_enums_to_mappings(self) -> None:
        """
        Adds all references of this cards enums
        for all of its tags in tag_to_identifier
        """

        if (self.card_enum is None or self.type_enum is None or self._tags is None):
            return

        enums: tuple[id_t, id_t] = (self.type_enum, self.card_enum)
        for tag in self._tags:

            tagtype: Type[Tag_Template] = type(tag)

            if tagtype not in Renderable_CardInfo.tag_to_identifier:
                Renderable_CardInfo.tag_to_identifier[tagtype] = set()

            Renderable_CardInfo.tag_to_identifier[ tagtype ].add(enums)


    @property
    def card_enum(self) -> id_t:
        return self._card_enum

    @card_enum.setter
    def card_enum(self, new_enum: id_t) -> None:

        if self.card_enum == new_enum:
            return

        if self._card_enum is not None:
            self._remove_enums_from_mappings()
            if self._type_enum is not None and self._playset_entity_reference is not None:
                del Renderable_CardInfo.identifier_to_playset_entity[(self._type_enum, self._card_enum)]

        self._card_enum = new_enum
        if self._card_enum is not None:
            self._add_enums_to_mappings()

            if self._type_enum is not None and self._playset_entity_reference is not None:
                Renderable_CardInfo.identifier_to_playset_entity[(self._type_enum, self._card_enum)] = self._playset_entity_reference

    @property
    def type_enum(self) -> id_t:
        return self._type_enum

    @type_enum.setter
    def type_enum(self, new_tenum: id_t) -> None:

        if self._type_enum == new_tenum:
            return

        if self._type_enum is not None:
            self._remove_enums_from_mappings()
            if self._card_enum is not None and self._playset_entity_reference is not None:
                del Renderable_CardInfo.identifier_to_playset_entity[(self._type_enum, self._card_enum)]

        self._type_enum = new_tenum
        if self._type_enum is not None:
            self._add_enums_to_mappings()
            if self._card_enum is not None and self._playset_entity_reference is not None:
                Renderable_CardInfo.identifier_to_playset_entity[(self._type_enum, self._card_enum)] = self._playset_entity_reference

    @property
    def playset_entity_reference(self) -> Type[PlaysetEntity]:
        return self._playset_entity_reference

    @playset_entity_reference.setter
    def playset_entity_reference(self, new_ref: Type[PlaysetEntity]) -> None:

        if self._playset_entity_reference == new_ref:
            return

        if self._playset_entity_reference is not None:
            if self._card_enum is not None and self._type_enum is not None:
                del Renderable_CardInfo.identifier_to_playset_entity[(self._type_enum, self._card_enum)]

        self._playset_entity_reference = new_ref

        if self._playset_entity_reference is not None:
            if self._card_enum is not None and self._type_enum is not None:
                Renderable_CardInfo.identifier_to_playset_entity[(self._type_enum, self._card_enum)] = self._playset_entity_reference


    @property
    def tags(self) -> list[Tag_Template]:
        return self._tags

    @tags.setter
    def tags(self, new_tags: list[Tag_Template]) -> None:

        if self._tags is not None:
            self._remove_enums_from_mappings()

        self._tags = new_tags

        if self._tags is not None:
            self._add_enums_to_mappings()
            self._tags.sort(key=lambda tag: id(type(tag)))

    @property
    def description(self):
        return self._description

    @description.setter
    def description(self, desc):
        """
        Updates all internal variables after changing the description.
        """

        old_desc = self._description
        self._description = desc

        if not self._colored_description or self._colored_description is None or (len(self._colored_description) == 1 \
            and self._colored_description[0][0] == old_desc and self._colored_description[0][1] == Colors.STANDARD_TEXT_COLOR):

            self._colored_description = [(self._description, Colors.STANDARD_TEXT_COLOR)]

        self._description_pages = graphics.page_by_chars(self._description, self._description_line_length, self._description_lines_per_page)
        self._colored_description_pages = graphics.page_by_chars_color(self._colored_description, self._description_line_length, self._description_lines_per_page)

        self._n_pages = len(self._description_pages)
        self._n_pages_color = (len(self._colored_description_pages) if self._colored_description_pages is not None else -1)

    @property
    def colored_description(self):
        return self._colored_description

    @colored_description.setter
    def colored_description(self, desc):

        """
        Updates all internal variables after changing the colored description.
        """

        self._colored_description = desc
        self._colored_description_pages = graphics.page_by_chars_color(self._colored_description, self._description_line_length, self._description_lines_per_page)

        self._n_pages = len(self._description_pages)
        self._n_pages_color = (len(self._colored_description_pages) if self._colored_description_pages is not None else -1)

    @property
    def description_line_length(self):
        return self._description_line_length

    @description_line_length.setter
    def description_line_length(self, ll):
        """
        Updates the pages after changing the description line length.
        """

        self._description_line_length = ll

        self._description_pages = graphics.page_by_chars(self._description, self._description_line_length, self._description_lines_per_page)
        if self._colored_description_pages is not None:
            self._colored_description_pages = graphics.page_by_chars_color(self._colored_description, self._description_line_length, self._description_lines_per_page)

        self._n_pages = len(self._description_pages)
        self._n_pages_color = (len(self._colored_description_pages) if self._colored_description_pages is not None else -1)

    @property
    def description_lines_per_page(self):
        return self._description_lines_per_page

    @description_lines_per_page.setter
    def description_lines_per_page(self, ps):

        """
        Updates the pages after changing the description page size.
        """

        self._description_lines_per_page = ps

        self._description_pages = graphics.page_by_chars(self._description, self._description_line_length, self._description_lines_per_page)
        if self._colored_description_pages is not None:
            self._colored_description_pages = graphics.page_by_chars_color(self._colored_description, self._description_line_length, self._description_lines_per_page)

        self._n_pages = len(self._description_pages)
        self._n_pages_color = (len(self._colored_description_pages) if self._colored_description_pages is not None else -1)

    def get_name_rendered(self, target_frame_dim: pygame.Rect, font: pygame.font.Font = Fonts.MINECRAFT, line_margin_percentage: int = 0.02) -> Label:
        """
        Returns a rendered page.
        """
        return Label(
                        frame_dim=target_frame_dim,
                        font=font,
                        label_page=graphics.page_to_colored_page(self.name, self.name_color),
                        background_color=Colors.TRANSPARENT,
                        line_margin_percentage=line_margin_percentage
                        )

    def get_card_image_rendered(self, frame_dim: pygame.Rect) -> surface_with_position_t:
        """
        Returns the card image rendered into frame_dim.
        """
        return graphics.img_load_and_position(self.card_image_path, frame_dim)

    def get_standard_image_rendered(self, frame_dim: pygame.Rect) -> surface_with_position_t:
        """
        Returns the standard image rendered into frame_dim.
        """
        return graphics.img_load_and_position(self.standard_image_path, frame_dim)

    def get_description_textbox(self,
                                frame_dim: pygame.Rect,
                                colored: bool = True,
                                font: pygame.font.Font = Fonts.MINECRAFT,
                                text_color: color_t = Colors.STANDARD_TEXT_COLOR,
                                line_margin: int = 0.02,
                                wmargin: int = 0.2, hmargin: int = 0.1
                                ) -> Textbox:
        """
        Creates the textbox for the info frame.
        If colored == True, self.colored_description will be used as the text for the textbox.
        Otherwise self.description will be used.
        wmargin, hmargin specify the margins inside the textbox, between frame and text.
        """

        return Textbox(
                        frame_dim=frame_dim,
                        font=font,
                        text=self._colored_description,
                        chars_per_line=self._description_line_length,
                        lines_per_page=self._description_lines_per_page,
                        hmargin=wmargin,
                        vmargin=hmargin,
                        line_margin_p=line_margin
                        )

    def get_areas(      self,
                        frame_dim: pygame.Rect,
                        height_distributions: list[float],
                        hmargin: float = 0.2,
                        vmargin: float = 0.2
                        ) -> list[pygame.Rect]:
        """
        Calculates the different areas for the info page.

        Traditionally this does:

        areas = get_areas()

        areas[0] | The area into which the headline will be rendered.
        areas[1] | The first divider area (empty).
        areas[2] | The image area.
        areas[3] | The second divider area.
        areas[4] | The textbox area
        areas[5] | The final divider area
        """


        frame_dim = graphics.apply_margins(frame_dim, hmargin, vmargin)
        x, y, w, h = frame_dim.x, frame_dim.y, frame_dim.width, frame_dim.height
        heights = [int(hp *  h) for hp in height_distributions]

        back = []
        cy = frame_dim.y

        for height in heights:

            back.append(pygame.Rect(x, cy, w, height))

            cy += height

        return back


    def get_info_page_parts(    self,
                                frame_dim: pygame.Rect,
                                font: pygame.font.Font = Fonts.MINECRAFT,
                                hmargin: float = 0.1, vmargin: float = 0.1,
                                chars_per_line: int = 50, lines_per_page: int = 5,
                                height_distributions: list[float] = [0.1, 0.05, 0.45, 0.1, 0.25, 0.05],#equals: headline area, distance, card image area, distance, textbox area, distance
                                rendered_image_path: str = None

                                ) -> InfoPagePartContainer:

        """
        Renders all significant parts for the info page, then returns
        a InfoPagePartContainer object.

        hmargin and vmargin specify the margins applied to frame_dim before rendering.
        """

        if not fequal(1.0, sum(height_distributions)):
            raise RuntimeError("Height Distributions must add up to 1")

        if rendered_image_path is None:
            rendered_image_path = self.card_image_path
        #returns a part list, should be used by the render_info_page_parts method
        x, y, w, h = frame_dim.x, frame_dim.y, frame_dim.width, frame_dim.height

        render_frame = graphics.apply_margins(pygame.Rect(x, y, w, h), hmargin, vmargin)

        headline_area, headline_image_dist_r, image_area,\
        image_description_dist_r, description_area, description_bottom_dist_r = self.get_areas(frame_dim, height_distributions, hmargin=hmargin, vmargin=vmargin)

        headline_image_dist, image_description_dist, description_bottom_dist = headline_image_dist_r.h ,image_description_dist_r.h, description_bottom_dist_r.h

        rwidth = render_frame.width
        rheight = render_frame.height

        headline, headline_pos = None, None
        image, image_pos = None, None
        description_textbox = None

        fullcard_surf, fullcard_surf_pos = None, None
        fullcard, fullcard_pos = None, None

        headline = self.get_name_rendered(headline_area, font=font)

        if rendered_image_path == self.card_image_path:
            image, image_pos = self.get_card_image_rendered(image_area)
        elif rendered_image_path == self.standard_image_path:
            image, image_pos = self.get_standard_image_rendered(image_area)

        full_image, full_image_pos = self.get_card_image_rendered(render_frame)

        true_description_area = graphics.apply_margins(description_area, 0.2, 0.2)
        line_rect = true_description_area.copy()
        line_rect.height //= lines_per_page

        description_textbox = self.get_description_textbox(
                                                            frame_dim=description_area,
                                                            font=font
                                                            )

        description_textbox.show_pagenumber()

        return Renderable_CardInfo.InfoPagePartContainer(
                                                        frame_dim=frame_dim.copy(),
                                                        headline=headline,
                                                        image_surface=image,
                                                        image_pos=image_pos,
                                                        textbox=description_textbox,
                                                        textbox_pos=(line_rect.x, line_rect.y),
                                                        full_image_surface=full_image,
                                                        full_image_pos=full_image_pos,
                                                        areas=self.get_areas(frame_dim, height_distributions, hmargin, vmargin)
                                                    )

    def render_info_page_parts( self,
                                screen: pygame.Surface,
                                info_page_part_container: InfoPagePartContainer,
                                page_index: int = -1,
                                textbox_outline_size: int = None,
                                textbox_outline_color: int = None,
                                full_image_shown: bool = False
                                ) -> None:

        """
        Given the surface to render onto and the info_page_part_container, this function
        renders the info page onto screen.
        page_index specifies the page shown inside the textbox, background_color
        the background color of the info frame.
        If full_image_shown == True, the full image will be shown on top of the info page.
        """

        tbox = info_page_part_container.textbox
        full_image, full_image_pos = info_page_part_container.full_image_surface, info_page_part_container.full_image_pos

        if page_index != -1:
            tbox.skip_to_page(page_index)

        if textbox_outline_size is not None:
            tbox.set_outline_size(textbox_outline_size)
        if textbox_outline_color is not None:
            tbox.set_outline_color(textbox_outline_color)

        info_page_part_container.headline.render(screen)
        tbox.render(screen)

        screen.blit(info_page_part_container.image_surface, info_page_part_container.image_pos)

        if full_image_shown:

            tsurf = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            tsurf.fill((*Colors.BLACK, 180))

            tsurf.blit(full_image, (full_image_pos[0], full_image_pos[1]))

            screen.blit(tsurf, (0, 0))
