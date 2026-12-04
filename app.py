"""Material 3 Expressive QR Code Studio built with Flet and python-qrcode."""

from __future__ import annotations

import io
from dataclasses import dataclass
from typing import Callable

import flet as ft
import qrcode
from PIL import ImageColor
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.colormasks import (
    RadialGradiantColorMask,
    SolidFillColorMask,
)
from qrcode.image.styles.moduledrawers import (
    CircleModuleDrawer,
    GappedSquareModuleDrawer,
    RoundedModuleDrawer,
    SquareModuleDrawer,
)


@dataclass(frozen=True)
class ThemePreset:
    name: str
    seed: str
    swatch: str


@dataclass(frozen=True)
class QrColorPreset:
    name: str
    fg: str
    bg: str
    gradient_edge: str | None = None


THEME_PRESETS = [
    ThemePreset("Indigo", ft.Colors.INDIGO, "#4F46E5"),
    ThemePreset("Coral", ft.Colors.DEEP_ORANGE, "#FF5722"),
    ThemePreset("Mint", ft.Colors.TEAL, "#0D9488"),
    ThemePreset("Berry", ft.Colors.PINK, "#DB2777"),
]

QR_COLOR_PRESETS = [
    QrColorPreset("Classic", "#111827", "#FFFFFF"),
    QrColorPreset("Indigo", "#312E81", "#EEF2FF", "#6366F1"),
    QrColorPreset("Teal", "#134E4A", "#F0FDFA", "#14B8A6"),
    QrColorPreset("Berry", "#831843", "#FDF2F8", "#EC4899"),
]

MODULE_DRAWERS: dict[str, Callable[[], object]] = {
    "rounded": RoundedModuleDrawer,
    "dots": CircleModuleDrawer,
    "gapped": GappedSquareModuleDrawer,
    "square": SquareModuleDrawer,
}

ERROR_LEVELS = {
    "M": qrcode.constants.ERROR_CORRECT_M,
    "Q": qrcode.constants.ERROR_CORRECT_Q,
    "H": qrcode.constants.ERROR_CORRECT_H,
}


def generate_qr_png(
    url: str,
    module_style: str = "rounded",
    color_preset: QrColorPreset = QR_COLOR_PRESETS[0],
    error_level: str = "H",
) -> bytes:
    """Generate a styled PNG QR code and return its raw bytes."""
    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_LEVELS.get(error_level, qrcode.constants.ERROR_CORRECT_H),
        box_size=12,
        border=3,
    )
    qr.add_data(url)
    qr.make(fit=True)

    fg_rgb = ImageColor.getrgb(color_preset.fg)
    bg_rgb = ImageColor.getrgb(color_preset.bg)
    if color_preset.gradient_edge:
        edge_rgb = ImageColor.getrgb(color_preset.gradient_edge)
        color_mask = RadialGradiantColorMask(
            back_color=bg_rgb,
            center_color=fg_rgb,
            edge_color=edge_rgb,
        )
    else:
        color_mask = SolidFillColorMask(back_color=bg_rgb, front_color=fg_rgb)

    drawer_cls = MODULE_DRAWERS.get(module_style, RoundedModuleDrawer)
    img = qr.make_image(
        image_factory=StyledPilImage,
        module_drawer=drawer_cls(),
        color_mask=color_mask,
    )

    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def main(page: ft.Page) -> None:
    page.title = "QR Expressive Studio"
    page.window.width = 920
    page.window.height = 680
    page.window.min_width = 760
    page.window.min_height = 580
    page.padding = 24
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(
        color_scheme_seed=THEME_PRESETS[0].seed,
        use_material3=True,
    )
    page.dark_theme = ft.Theme(
        color_scheme_seed=THEME_PRESETS[0].seed,
        use_material3=True,
    )
    page.bgcolor = ft.Colors.SURFACE

    state = {
        "url": "https://flet.dev",
        "module_style": "rounded",
        "color_preset": QR_COLOR_PRESETS[1],
        "error_level": "H",
        "png_bytes": b"",
    }

    file_picker = ft.FilePicker()

    def show_toast(message: str) -> None:
        page.show_dialog(
            ft.SnackBar(
                content=ft.Text(message, weight=ft.FontWeight.W_600),
                behavior=ft.SnackBarBehavior.FLOATING,
                shape=ft.RoundedRectangleBorder(radius=16),
                duration=2200,
            )
        )

    qr_image = ft.Image(
        src=generate_qr_png(
            state["url"],
            state["module_style"],
            state["color_preset"],
            state["error_level"],
        ),
        width=260,
        height=260,
        fit=ft.BoxFit.CONTAIN,
        border_radius=20,
    )
    state["png_bytes"] = qr_image.src

    preview_caption = ft.Text(
        state["url"],
        size=12,
        max_lines=1,
        overflow=ft.TextOverflow.ELLIPSIS,
        color=ft.Colors.ON_SURFACE_VARIANT,
        text_align=ft.TextAlign.CENTER,
    )

    def refresh_qr(*_: object) -> None:
        raw = (url_input.value or "").strip()
        if not raw:
            url_input.error_text = "Enter a link or text to encode"
            page.update()
            return

        url_input.error_text = None
        state["url"] = raw
        png = generate_qr_png(
            url=state["url"],
            module_style=state["module_style"],
            color_preset=state["color_preset"],
            error_level=state["error_level"],
        )
        state["png_bytes"] = png
        qr_image.src = png
        preview_caption.value = state["url"]
        page.update()

    def on_clear_click(_: ft.ControlEvent) -> None:
        url_input.value = ""
        url_input.error_text = None
        url_input.focus()
        page.update()

    url_input = ft.TextField(
        label="Link or URL",
        hint_text="https://example.com",
        value=state["url"],
        prefix_icon=ft.Icons.LINK_ROUNDED,
        suffix=ft.IconButton(
            icon=ft.Icons.CLOSE_ROUNDED,
            tooltip="Clear",
            on_click=on_clear_click,
        ),
        border_radius=20,
        filled=True,
        text_size=15,
        on_submit=refresh_qr,
    )

    def on_style_change(e: ft.ControlEvent) -> None:
        if e.control.selected:
            state["module_style"] = next(iter(e.control.selected))
            refresh_qr()

    style_selector = ft.SegmentedButton(
        selected={state["module_style"]},
        allow_empty_selection=False,
        allow_multiple_selection=False,
        on_change=on_style_change,
        segments=[
            ft.Segment(
                value="rounded",
                label=ft.Text("Rounded"),
                icon=ft.Icon(ft.Icons.ROUNDED_CORNER),
            ),
            ft.Segment(
                value="dots",
                label=ft.Text("Dots"),
                icon=ft.Icon(ft.Icons.GRAIN),
            ),
            ft.Segment(
                value="gapped",
                label=ft.Text("Gapped"),
                icon=ft.Icon(ft.Icons.GRID_VIEW_ROUNDED),
            ),
            ft.Segment(
                value="square",
                label=ft.Text("Classic"),
                icon=ft.Icon(ft.Icons.SQUARE_OUTLINED),
            ),
        ],
    )

    def on_error_change(e: ft.ControlEvent) -> None:
        if e.control.selected:
            state["error_level"] = next(iter(e.control.selected))
            refresh_qr()

    error_selector = ft.SegmentedButton(
        selected={state["error_level"]},
        allow_empty_selection=False,
        allow_multiple_selection=False,
        on_change=on_error_change,
        segments=[
            ft.Segment(value="M", label=ft.Text("M · 15%")),
            ft.Segment(value="Q", label=ft.Text("Q · 25%")),
            ft.Segment(value="H", label=ft.Text("H · 30%")),
        ],
    )

    qr_color_buttons: list[ft.Control] = []

    def select_qr_color(preset: QrColorPreset) -> Callable[[ft.ControlEvent], None]:
        def handler(_: ft.ControlEvent) -> None:
            state["color_preset"] = preset
            for btn, p in zip(qr_color_buttons, QR_COLOR_PRESETS):
                btn.border = (
                    ft.Border.all(3, ft.Colors.PRIMARY)
                    if p == preset
                    else ft.Border.all(1, ft.Colors.OUTLINE_VARIANT)
                )
            refresh_qr()

        return handler

    for preset in QR_COLOR_PRESETS:
        is_active = preset == state["color_preset"]
        qr_color_buttons.append(
            ft.Container(
                width=40,
                height=40,
                border_radius=20,
                bgcolor=preset.fg,
                border=(
                    ft.Border.all(3, ft.Colors.PRIMARY)
                    if is_active
                    else ft.Border.all(1, ft.Colors.OUTLINE_VARIANT)
                ),
                tooltip=preset.name,
                ink=True,
                on_click=select_qr_color(preset),
            )
        )

    def select_theme_seed(preset: ThemePreset) -> Callable[[ft.ControlEvent], None]:
        def handler(_: ft.ControlEvent) -> None:
            page.theme = ft.Theme(color_scheme_seed=preset.seed, use_material3=True)
            page.dark_theme = ft.Theme(color_scheme_seed=preset.seed, use_material3=True)
            page.update()
            show_toast(f"Theme: {preset.name}")

        return handler

    theme_chips = [
        ft.Container(
            width=26,
            height=26,
            border_radius=13,
            bgcolor=preset.swatch,
            tooltip=f"{preset.name} theme",
            ink=True,
            on_click=select_theme_seed(preset),
        )
        for preset in THEME_PRESETS
    ]

    def toggle_dark_mode(e: ft.ControlEvent) -> None:
        is_dark = page.theme_mode == ft.ThemeMode.DARK
        page.theme_mode = ft.ThemeMode.LIGHT if is_dark else ft.ThemeMode.DARK
        e.control.icon = (
            ft.Icons.DARK_MODE_ROUNDED if is_dark else ft.Icons.LIGHT_MODE_ROUNDED
        )
        page.update()

    async def save_png(_: ft.ControlEvent) -> None:
        if not state["png_bytes"]:
            return
        saved_path = await file_picker.save_file(
            dialog_title="Save QR Code PNG",
            file_name="qr-code.png",
            allowed_extensions=["png"],
            src_bytes=state["png_bytes"],
        )
        if saved_path:
            show_toast(f"Saved to {saved_path}")

    header = ft.Row(
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Row(
                spacing=14,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Container(
                        width=48,
                        height=48,
                        border_radius=18,
                        bgcolor=ft.Colors.PRIMARY_CONTAINER,
                        alignment=ft.Alignment.CENTER,
                        content=ft.Icon(
                            ft.Icons.QR_CODE_2_ROUNDED,
                            color=ft.Colors.ON_PRIMARY_CONTAINER,
                            size=26,
                        ),
                    ),
                    ft.Column(
                        spacing=2,
                        controls=[
                            ft.Text(
                                "QR Studio",
                                size=28,
                                weight=ft.FontWeight.W_800,
                                color=ft.Colors.ON_SURFACE,
                            ),
                            ft.Text(
                                "Material 3 Expressive link-to-QR generator",
                                size=13,
                                color=ft.Colors.ON_SURFACE_VARIANT,
                            ),
                        ],
                    ),
                ],
            ),
            ft.Container(
                padding=ft.Padding.symmetric(horizontal=12, vertical=6),
                border_radius=999,
                bgcolor=ft.Colors.SURFACE_CONTAINER_HIGH,
                content=ft.Row(
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        *theme_chips,
                        ft.VerticalDivider(width=8),
                        ft.IconButton(
                            icon=ft.Icons.DARK_MODE_ROUNDED,
                            tooltip="Toggle Light / Dark",
                            on_click=toggle_dark_mode,
                        ),
                    ],
                ),
            ),
        ],
    )

    controls_card = ft.Container(
        expand=3,
        padding=24,
        border_radius=32,
        bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
        content=ft.Column(
            spacing=18,
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Column(
                    spacing=16,
                    controls=[
                        ft.Text(
                            "Destination Link",
                            size=16,
                            weight=ft.FontWeight.W_700,
                            color=ft.Colors.ON_SURFACE,
                        ),
                        url_input,
                        ft.Text(
                            "Module Shape",
                            size=14,
                            weight=ft.FontWeight.W_600,
                            color=ft.Colors.ON_SURFACE_VARIANT,
                        ),
                        style_selector,
                        ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[
                                ft.Column(
                                    spacing=8,
                                    controls=[
                                        ft.Text(
                                            "Palette",
                                            size=14,
                                            weight=ft.FontWeight.W_600,
                                            color=ft.Colors.ON_SURFACE_VARIANT,
                                        ),
                                        ft.Row(spacing=10, controls=qr_color_buttons),
                                    ],
                                ),
                                ft.Column(
                                    spacing=8,
                                    controls=[
                                        ft.Text(
                                            "Error Correction",
                                            size=14,
                                            weight=ft.FontWeight.W_600,
                                            color=ft.Colors.ON_SURFACE_VARIANT,
                                        ),
                                        error_selector,
                                    ],
                                ),
                            ],
                        ),
                    ],
                ),
                ft.Row(
                    spacing=12,
                    controls=[
                        ft.FilledButton(
                            content="Generate QR",
                            icon=ft.Icons.AUTO_AWESOME_ROUNDED,
                            height=52,
                            expand=True,
                            style=ft.ButtonStyle(
                                shape=ft.RoundedRectangleBorder(radius=999),
                            ),
                            on_click=refresh_qr,
                        ),
                        ft.FilledTonalButton(
                            content="Save PNG",
                            icon=ft.Icons.DOWNLOAD_ROUNDED,
                            height=52,
                            style=ft.ButtonStyle(
                                shape=ft.RoundedRectangleBorder(radius=999),
                            ),
                            on_click=save_png,
                        ),
                    ],
                ),
            ],
        ),
    )

    preview_card = ft.Container(
        expand=2,
        padding=24,
        border_radius=32,
        bgcolor=ft.Colors.SECONDARY_CONTAINER,
        alignment=ft.Alignment.CENTER,
        content=ft.Column(
            spacing=16,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
            controls=[
                ft.Container(
                    padding=18,
                    border_radius=28,
                    bgcolor=ft.Colors.WHITE,
                    shadow=ft.BoxShadow(
                        blur_radius=24,
                        spread_radius=0,
                        color=ft.Colors.with_opacity(0.12, ft.Colors.BLACK),
                        offset=ft.Offset(0, 8),
                    ),
                    content=qr_image,
                ),
                ft.Container(
                    padding=ft.Padding.symmetric(horizontal=14, vertical=8),
                    border_radius=999,
                    bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                    content=preview_caption,
                ),
            ],
        ),
    )

    page.add(
        ft.Column(
            expand=True,
            spacing=20,
            controls=[
                header,
                ft.Row(
                    expand=True,
                    spacing=20,
                    vertical_alignment=ft.CrossAxisAlignment.STRETCH,
                    controls=[controls_card, preview_card],
                ),
            ],
        )
    )


if __name__ == "__main__":
    ft.run(main)
