"""Material 3 Expressive (Android 16/17 style) Link-to-QR app."""

from __future__ import annotations

import asyncio
import io
from dataclasses import dataclass

import flet as ft
import qrcode


@dataclass(frozen=True)
class ThemeSeed:
    name: str
    seed: str
    swatch: str


THEME_SEEDS = [
    ThemeSeed("Iris", ft.Colors.INDIGO, "#5B5CE6"),
    ThemeSeed("Coral", ft.Colors.DEEP_ORANGE, "#FF5722"),
    ThemeSeed("Sage", ft.Colors.TEAL, "#0D9488"),
    ThemeSeed("Plum", ft.Colors.PURPLE, "#9333EA"),
]


def make_simple_qr_png(link: str) -> bytes:
    """Generate a clean, classic black-on-white QR code PNG."""
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=12,
        border=2,
    )
    qr.add_data(link)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def main(page: ft.Page) -> None:
    page.title = "QR Link"
    page.window.width = 440
    page.window.height = 800
    page.window.min_width = 380
    page.window.min_height = 680
    page.padding = 20
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=THEME_SEEDS[0].seed, use_material3=True)
    page.dark_theme = ft.Theme(color_scheme_seed=THEME_SEEDS[0].seed, use_material3=True)
    page.bgcolor = ft.Colors.SURFACE

    state = {
        "link": "https://android.com",
        "png_bytes": make_simple_qr_png("https://android.com"),
    }

    file_picker = ft.FilePicker()

    def show_toast(msg: str) -> None:
        page.show_dialog(
            ft.SnackBar(
                content=ft.Text(msg, weight=ft.FontWeight.W_600),
                behavior=ft.SnackBarBehavior.FLOATING,
                shape=ft.RoundedRectangleBorder(radius=999),
                duration=2000,
            )
        )

    qr_image = ft.Image(
        src=state["png_bytes"],
        width=220,
        height=220,
        fit=ft.BoxFit.CONTAIN,
        border_radius=20,
    )

    qr_frame = ft.Container(
        padding=18,
        border_radius=30,
        bgcolor=ft.Colors.WHITE,
        scale=1.0,
        animate_scale=ft.Animation(320, ft.AnimationCurve.EASE_OUT_BACK),
        shadow=ft.BoxShadow(
            blur_radius=28,
            spread_radius=0,
            color=ft.Colors.with_opacity(0.10, ft.Colors.BLACK),
            offset=ft.Offset(0, 10),
        ),
        content=qr_image,
    )

    link_pill_text = ft.Text(
        state["link"],
        size=12,
        weight=ft.FontWeight.W_600,
        max_lines=1,
        overflow=ft.TextOverflow.ELLIPSIS,
        color=ft.Colors.ON_PRIMARY_CONTAINER,
    )

    async def bounce_qr() -> None:
        qr_frame.scale = 0.94
        page.update()
        await asyncio.sleep(0.08)
        qr_frame.scale = 1.0
        page.update()

    def generate_qr(_: object = None) -> None:
        raw = (link_input.value or "").strip()
        if not raw:
            link_input.error_text = "Paste or type a link first"
            page.update()
            return

        link_input.error_text = None
        state["link"] = raw
        state["png_bytes"] = make_simple_qr_png(raw)
        qr_image.src = state["png_bytes"]
        link_pill_text.value = raw
        page.run_task(bounce_qr)

    def clear_link(_: ft.ControlEvent) -> None:
        link_input.value = ""
        link_input.error_text = None
        link_input.focus()
        page.update()

    async def save_qr(_: ft.ControlEvent) -> None:
        if not state["png_bytes"]:
            return
        path = await file_picker.save_file(
            dialog_title="Save QR Code",
            file_name="qr-link.png",
            allowed_extensions=["png"],
            src_bytes=state["png_bytes"],
        )
        if path:
            show_toast("Saved QR PNG")

    def toggle_theme_mode(e: ft.ControlEvent) -> None:
        is_dark = page.theme_mode == ft.ThemeMode.DARK
        page.theme_mode = ft.ThemeMode.LIGHT if is_dark else ft.ThemeMode.DARK
        e.control.icon = (
            ft.Icons.DARK_MODE_ROUNDED if is_dark else ft.Icons.LIGHT_MODE_ROUNDED
        )
        page.update()

    def apply_seed(seed: ThemeSeed):
        def handler(_: ft.ControlEvent) -> None:
            page.theme = ft.Theme(color_scheme_seed=seed.seed, use_material3=True)
            page.dark_theme = ft.Theme(color_scheme_seed=seed.seed, use_material3=True)
            page.update()
            show_toast(f"{seed.name} theme")

        return handler

    seed_dots = [
        ft.Container(
            width=22,
            height=22,
            border_radius=11,
            bgcolor=s.swatch,
            tooltip=s.name,
            ink=True,
            on_click=apply_seed(s),
        )
        for s in THEME_SEEDS
    ]

    top_bar = ft.Row(
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Container(
                padding=ft.Padding.symmetric(horizontal=12, vertical=6),
                border_radius=999,
                bgcolor=ft.Colors.TERTIARY_CONTAINER,
                content=ft.Row(
                    spacing=6,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Icon(
                            ft.Icons.QR_CODE_2_ROUNDED,
                            size=16,
                            color=ft.Colors.ON_TERTIARY_CONTAINER,
                        ),
                        ft.Text(
                            "LINK → QR",
                            size=11,
                            weight=ft.FontWeight.W_800,
                            color=ft.Colors.ON_TERTIARY_CONTAINER,
                        ),
                    ],
                ),
            ),
            ft.Container(
                padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                border_radius=999,
                bgcolor=ft.Colors.SURFACE_CONTAINER_HIGH,
                content=ft.Row(
                    spacing=6,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        *seed_dots,
                        ft.IconButton(
                            icon=ft.Icons.DARK_MODE_ROUNDED,
                            icon_size=18,
                            tooltip="Light / Dark",
                            on_click=toggle_theme_mode,
                        ),
                    ],
                ),
            ),
        ],
    )

    hero_title = ft.Column(
        spacing=2,
        controls=[
            ft.Text(
                "Create",
                size=34,
                weight=ft.FontWeight.W_900,
                height=1.05,
                color=ft.Colors.ON_SURFACE,
            ),
            ft.Text(
                "QR Code",
                size=34,
                weight=ft.FontWeight.W_900,
                height=1.05,
                color=ft.Colors.PRIMARY,
            ),
        ],
    )

    qr_stage = ft.Container(
        expand=True,
        padding=22,
        border_radius=36,
        bgcolor=ft.Colors.PRIMARY_CONTAINER,
        alignment=ft.Alignment.CENTER,
        content=ft.Column(
            spacing=16,
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                qr_frame,
                ft.Container(
                    padding=ft.Padding.symmetric(horizontal=14, vertical=8),
                    border_radius=999,
                    bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.ON_PRIMARY_CONTAINER),
                    content=link_pill_text,
                ),
            ],
        ),
    )

    link_input = ft.TextField(
        hint_text="Paste your link here...",
        value=state["link"],
        prefix_icon=ft.Icons.LINK_ROUNDED,
        border_radius=24,
        filled=True,
        border=ft.NoInputBorder(),
        text_size=15,
        content_padding=ft.Padding.symmetric(horizontal=16, vertical=16),
        on_submit=generate_qr,
    )

    input_sheet = ft.Container(
        padding=10,
        border_radius=30,
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGH,
        content=link_input,
    )

    floating_dock = ft.Container(
        padding=8,
        border_radius=999,
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
        shadow=ft.BoxShadow(
            blur_radius=20,
            spread_radius=0,
            color=ft.Colors.with_opacity(0.08, ft.Colors.BLACK),
            offset=ft.Offset(0, 6),
        ),
        content=ft.Row(
            spacing=8,
            controls=[
                ft.FilledButton(
                    content="Generate",
                    icon=ft.Icons.AUTO_AWESOME_ROUNDED,
                    height=54,
                    expand=True,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=999),
                    ),
                    on_click=generate_qr,
                ),
                ft.FilledTonalIconButton(
                    icon=ft.Icons.DOWNLOAD_ROUNDED,
                    tooltip="Save PNG",
                    width=54,
                    height=54,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=20),
                    ),
                    on_click=save_qr,
                ),
                ft.IconButton(
                    icon=ft.Icons.CLOSE_ROUNDED,
                    tooltip="Clear link",
                    width=54,
                    height=54,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=20),
                    ),
                    on_click=clear_link,
                ),
            ],
        ),
    )

    page.add(
        ft.Column(
            expand=True,
            spacing=16,
            controls=[
                top_bar,
                hero_title,
                qr_stage,
                input_sheet,
                floating_dock,
            ],
        )
    )


if __name__ == "__main__":
    ft.run(main)
