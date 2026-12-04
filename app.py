"""QR Code Studio built with Streamlit and python-qrcode."""

from __future__ import annotations

import io
from dataclasses import dataclass
from typing import Callable

import qrcode
import streamlit as st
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
class QrColorPreset:
    name: str
    fg: str
    bg: str
    gradient_edge: str | None = None


QR_COLOR_PRESETS = [
    QrColorPreset("Classic", "#111827", "#FFFFFF"),
    QrColorPreset("Indigo", "#312E81", "#EEF2FF", "#6366F1"),
    QrColorPreset("Teal", "#134E4A", "#F0FDFA", "#14B8A6"),
    QrColorPreset("Berry", "#831843", "#FDF2F8", "#EC4899"),
]

MODULE_DRAWERS: dict[str, Callable[[], object]] = {
    "Rounded": RoundedModuleDrawer,
    "Dots": CircleModuleDrawer,
    "Gapped": GappedSquareModuleDrawer,
    "Classic": SquareModuleDrawer,
}

ERROR_LEVELS = {
    "M · 15%": qrcode.constants.ERROR_CORRECT_M,
    "Q · 25%": qrcode.constants.ERROR_CORRECT_Q,
    "H · 30%": qrcode.constants.ERROR_CORRECT_H,
}


def generate_qr_png(
    url: str,
    module_style: str = "Rounded",
    color_preset: QrColorPreset = QR_COLOR_PRESETS[0],
    error_level: str = "H · 30%",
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


def main() -> None:
    st.set_page_config(page_title="QR Studio", page_icon="📱", layout="centered")

    st.title("QR Studio")
    st.caption("Link-to-QR Code generator with custom module shapes, palettes, and PNG export.")

    left_col, right_col = st.columns([3, 2], gap="large")

    with left_col:
        url = st.text_input(
            "Destination Link or Text",
            value="https://streamlit.io",
            placeholder="https://example.com",
        )
        module_style = st.radio(
            "Module Shape",
            options=list(MODULE_DRAWERS.keys()),
            horizontal=True,
        )
        preset_names = [preset.name for preset in QR_COLOR_PRESETS]
        selected_palette = st.radio(
            "Palette",
            options=preset_names,
            index=1,
            horizontal=True,
        )
        error_level = st.radio(
            "Error Correction",
            options=list(ERROR_LEVELS.keys()),
            index=2,
            horizontal=True,
        )

    color_preset = next(p for p in QR_COLOR_PRESETS if p.name == selected_palette)

    with right_col:
        cleaned_url = url.strip()
        if not cleaned_url:
            st.warning("Enter a link or text to encode.")
            return

        png_bytes = generate_qr_png(
            url=cleaned_url,
            module_style=module_style,
            color_preset=color_preset,
            error_level=error_level,
        )
        st.image(png_bytes, caption=cleaned_url, use_container_width=True)
        st.download_button(
            label="Download PNG",
            data=png_bytes,
            file_name="qr-code.png",
            mime="image/png",
            type="primary",
            use_container_width=True,
        )


if __name__ == "__main__":
    main()
