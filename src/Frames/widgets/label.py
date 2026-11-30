from __future__ import annotations
from typing import Any, Callable, override

import pygame

from Frames.frame import Frame
from Frames.frame_enums import FrameEnums

import graphics
from graphics import text_t, colored_text_t, page_t, colored_page_t, surface_with_position_t, rendered_surface_position_tuples_t

from constants import fequal, color_rgb_t, color_rgba_t, color_t, R_ID, Fonts, Colors, id_t
from event_queue_manager import Event
from clock import Clock

class Label(Frame):
    """
    Button Widget.

    Used doing button pressed and calling functions.
    """

    #states
    NOT_SELECTED: id_t = R_ID()
    SELECTED: id_t = R_ID()

    def __init__(
                self,
                frame_dim: pygame.Rect, #the frame dimension

                text_hmargin: float = 0.2, #the horizontal margin for the text inside the button
                text_vmargin: float = 0.1, #the vertical margin for the text inside the button.
                text_selected_hmargin: float = 0.1, #margin for when the text is selected
                text_selected_vmargin: float = 0.05, #margin for when the text is selected.

                font: pygame.font.Font = Fonts.STANDARD_FONT, #used for the text

                label_page: colored_page_t = None, #the text renderd onto self.frame_dim, as colored text
                selected_label_page: colored_page_t = None, #the text for the page when it is selected

                text_centered: bool = True, #if the text is centered.
                text_vertical_centered: bool = True, #if the text is vertically entered

                background_image_path: str = None, #the image used as a background.
                selected_background_image_path: str = None, #the image used as background in the selected state

                background_color: color_rgba_t = Colors.TRANSPARENT, #the background color, visible if no image was given.
                selected_background_color: color_rgba_t = Colors.TRANSPARENT, #the background color for when the button is selected

                outline_size_p: float = 0.0,
                selected_outline_size_p: float = 0.0,
                outline_color: color_rgba_t = Colors.rgba(Colors.BLACK, 255),
                selected_outline_color: color_rgba_t = Colors.rgba(Colors.BLACK, 255),

                image_scaling_function: Callable[[pygame.Surface, tuple[int, int]], pygame.Surface] \
                                        = pygame.transform.smoothscale, #the function for scaling the image
                line_margin_percentage: float = 0.02 #the line margin percentage
                ):

        Frame.__init__(
                        self,
                        frame_enum=FrameEnums.LABEL_WIDGET,
                        data=None,
                        frame_dim=frame_dim,
                        focus_group=None
                        )

        self.text_hmargin: float = text_hmargin
        """
        The horizontal margin for placing text inside self.inner_frame_dim.
        """
        self.text_vmargin: float = text_vmargin
        """
        The vertical margin for placing text inside self.inner_frame_dim.
        """
        self.text_selected_hmargin: float = text_selected_hmargin
        """
        The horizontal margin for placing text inside self.inner_frame_dim when self.state == Label.SELECTED or Label.PRESSED_ANIMATION_PLAYING.
        """
        self.text_selected_vmargin: float = text_selected_vmargin
        """
        The vertical margin for placing text inside self.inner_frame_dim when self.state == Label.SELECTED or Label.PRESSED_ANIMATION_PLAYING.
        """
        self.inner_frame_dim: pygame.Rect = None
        """
        The frame dimension after applying the outline.
        """
        self.selected_inner_frame_dim: pygame.Rect = None
        """
        Selected frame dimension after applying the outline.
        """
        self.inner_text_frame_dim: pygame.Rect = None
        """
        The inner rect after applying self.text_hmargin and self.text_vmargin to self.inner_frame_dim.
        """
        self.relative_inner_text_frame_dim: pygame.Rect = None
        """
        The inner text frame dim relative to self.inner_frame_dim.
        """
        self.inner_selected_text_frame_dim: pygame.Rect = None
        """
        The inner rect after applying self.text_hmargin and self.text_vmargin to self.inner_frame_dim when selected.
        """
        self.relative_inner_selected_text_frame_dim: pygame.Rect = None
        """
        The inner text frame dim relative to self.inner_frame_dim when selected.
        """
        self.font = font
        """
        The font used for the text.
        """
        self.text_centered: bool = text_centered
        """
        If the text inside the label is centered or not.
        """
        self.text_vertical_centered: bool = text_vertical_centered
        """
        If the text inside the label is vertically centered or not.
        """
        self.label_page: colored_page_t = label_page
        """
        The text as calculated pages
        """
        self.label_page_rendered: rendered_surface_position_tuples_t = None
        """
        The label page rendered.
        """
        self.selected_label_page: colored_page_t = selected_label_page
        """
        The colored text for when the label is selected.
        """
        self.selected_label_page_rendered: rendered_surface_position_tuples_t = None
        """
        The rendered text for when the label is selected.
        """
        self.background_image_path: str = background_image_path
        """
        path to the background image, shown when the label is in not selected state
        """
        self.background_image_rendered: pygame.Surface = None
        """
        The rendered background image. Is stretched to self.frame_dim witn image_scaling_function.
        """
        self.selected_background_image_path: str = selected_background_image_path
        """
        The path to the background for the selected background image.
        """
        self.selected_background_image_rendered: pygame.Surface = None
        """
        The rendered background image for when the label is selected.
        """
        self.background_color: color_rgba_t = background_color
        """
        The background color for when no image is shown and the label is not selected.
        """
        self.selected_background_color: color_rgba_t = (selected_background_color if selected_background_color is not None else background_color)
        """
        background color for when the label is selected.
        """
        self.outline_size_p: float = outline_size_p
        """
        Unselected outline size percentage, relative to min(self.width, self.height).
        """
        self.outline_size: int = None
        """
        The actual outline size.
        """
        self.selected_outline_size_p: float = selected_outline_size_p
        """
        Selected outline size percentage, relative to min(self.width, self.height).
        """
        self.selected_outline_size: int = None
        """
        The actual selected outline size.
        """
        self.outline_color: color_rgba_t = outline_color
        """
        The outline color.
        """
        self.selected_outline_color: color_rgba_t = selected_outline_color
        """
        The selected outline color.
        """
        self.image_scaling_function: Callable[[pygame.Surface, tuple[int, int]], pygame.Surface]\
                                     = image_scaling_function
        """
        The function used for scaling the background image.
        """
        self.label_not_selected_surface: pygame.Surface = None
        """
        Surface for when the label is not selected.
        """
        self.label_selected_surface: pygame.Surface = None
        """
        The surface for when the label is selected
        """
        self.state: id_t = Label.NOT_SELECTED
        """
        The state of the label.
        """
        self.line_margin_percentage: float = line_margin_percentage
        """
        The line margin percentage.
        """

        self.rerender()

    @override
    def rerender(self) -> None:
        """
        Rerendering.
        """

        #outline
        if self.outline_size_p > 0.0:
            self.outline_size = int(min(self.width, self.height) * self.outline_size_p)
        else:
            self.outline_size = 0

        if self.selected_outline_size_p > 0.0:
            self.selected_outline_size = int(min(self.width, self.height) * self.selected_outline_size_p)
        else:
            self.selected_outline_size = 0

        #dimension calculations
        self.inner_frame_dim = pygame.Rect(
                                                    self.x + self.outline_size,
                                                    self.y + self.outline_size,
                                                    self.width - 2 * self.outline_size,
                                                    self.height - 2 * self.outline_size
                                                    )
        self.selected_inner_frame_dim = pygame.Rect(
                                                        self.x + self.selected_outline_size,
                                                        self.y + self.selected_outline_size,
                                                        self.width - 2 * self.selected_outline_size,
                                                        self.height - 2 * self.selected_outline_size
                                                    )

        self.inner_text_frame_dim = graphics.apply_margins(self.inner_frame_dim, self.text_hmargin, self.text_vmargin)
        self.inner_selected_text_frame_dim = graphics.apply_margins(self.selected_inner_frame_dim, self.text_selected_hmargin, self.text_selected_vmargin)

        #relative text frame dim to the inner frame
        self.relative_inner_text_frame_dim = self.inner_text_frame_dim.copy()
        self.relative_inner_text_frame_dim.x -= self.inner_frame_dim.x
        self.relative_inner_text_frame_dim.y -= self.inner_frame_dim.y

        self.relative_inner_selected_text_frame_dim = self.inner_selected_text_frame_dim.copy()
        self.relative_inner_selected_text_frame_dim.x -= self.inner_frame_dim.x
        self.relative_inner_selected_text_frame_dim.y -= self.inner_frame_dim.y

        #creating the surfaces
        self.label_not_selected_surface = pygame.Surface(
                                                            (self.frame_dim.width, self.frame_dim.height),
                                                            pygame.SRCALPHA
                                                            )

        self.label_selected_surface = pygame.Surface(
                                                        (self.frame_dim.width, self.frame_dim.height),
                                                        pygame.SRCALPHA
                                                        )

        #creating the image surfaces
        if self.background_image_path is not None:
            self.background_image_rendered = graphics.render_image(
                                                                    img_path=self.background_image_path,
                                                                    dimensions=(self.inner_frame_dim.width, self.inner_frame_dim.height),
                                                                    scaling_function=self.image_scaling_function
                                                                    )
            #copying for selected background
            self.selected_background_image_rendered = self.background_image_rendered.copy()

        if self.selected_background_image_path is not None:
            self.selected_background_image_rendered = graphics.render_image(
                                                                    img_path=self.selected_background_image_path,
                                                                    dimensions=(self.inner_frame_dim.width, self.inner_frame_dim.height),
                                                                    scaling_function=self.image_scaling_function
                                                                    )

        #rendering the text
        if self.label_page is not None:
            self.label_page_rendered = graphics.render_page_from_chars_color(   font=self.font,
                                                                                page=self.label_page,
                                                                                frame=self.relative_inner_text_frame_dim,
                                                                                text_color=Colors.STANDARD_TEXT_COLOR,
                                                                                centered=self.text_centered,
                                                                                vertical_centered=self.text_vertical_centered,
                                                                                line_margin_as_percentage=self.line_margin_percentage
                                                                                )

            self.selected_label_page_rendered = graphics.copy_rendered_surface_position_tuples(self.label_page_rendered)

        if self.selected_label_page is not None:
            self.selected_label_page_rendered = graphics.render_page_from_chars_color( font=self.font,
                                                                                        page=self.selected_label_page,
                                                                                        frame=self.relative_inner_selected_text_frame_dim,
                                                                                        text_color=Colors.STANDARD_TEXT_COLOR,
                                                                                        centered=self.text_centered,
                                                                                        vertical_centered=self.text_vertical_centered,
                                                                                        line_margin_as_percentage=self.line_margin_percentage
                                                                                        )

        #prerendering
        self.prerender()

    def blit_on_surface(self):
        """
        Blits the correct surface at the correct position.
        """
        if self.selected():
            self.surface.blit(self.label_selected_surface, (0, 0))
        else:
            self.surface.blit(self.label_not_selected_surface, (0, 0))

    @override
    def prerender(self) -> None:
        """
        Rendering without recalculating every position.
        """
        fill_color: color_t = (self.selected_background_color if self.selected() else self.background_color)

        self.label_not_selected_surface.fill(fill_color)
        self.label_selected_surface.fill(fill_color)

        #outlines
        if self.outline_size > 0:
            pygame.draw.rect(self.label_not_selected_surface, self.outline_color, self.frame_dim, width=self.outline_size)
        if self.selected_outline_size > 0:
            pygame.draw.rect(self.label_selected_surface, self.outline_color, self.frame_dim, width=self.selected_outline_size)

        if self.background_image_rendered is not None:
            self.label_not_selected_surface.blit(self.background_image_rendered, (self.outline_size, self.outline_size))
        if self.label_page_rendered is not None:
            for surface, position in self.label_page_rendered:
                self.label_not_selected_surface.blit(surface, position)

        if self.selected_background_image_rendered is not None:
            self.label_selected_surface.blit(self.selected_background_image_rendered, (self.selected_outline_size, self.selected_outline_size))
        if self.selected_label_page_rendered is not None:
            for surface, position in self.selected_label_page_rendered:
                self.label_selected_surface.blit(surface, position)

        self.surface.fill(Colors.TRANSPARENT)
        self.blit_on_surface()

    def select(self) -> None:
        """
        Makes this labels state selected if it was not before.
        """
        if self.state == Label.NOT_SELECTED:
            self.state = Label.SELECTED
            self.raise_prerender_flag()

    def unselect(self) -> None:
        """
        Makes this lebels state unselected if is currently unselected.
        if the press animation is playing this does nothing.
        """
        if self.state == Label.SELECTED:
            self.state = Label.NOT_SELECTED
            self.raise_prerender_flag()

    def selected(self) -> bool:
        """
        Returns whether the label is selected.
        """
        return (self.state == Label.SELECTED)


    def tick(self) -> Frame:
        """
        Does nothing.
        """

        if self.prerender_flag_raised():
            self.prerender()
            self.reset_prerender_flag()

        return self
