"""Reproduction script for Helix.transform() updating turn_height, handedness, and radius."""

from __future__ import annotations

import math
from pathlib import Path
import ezdxf
from ezdxf.explode import explode_block_reference


def describe(label: str, helix) -> None:
    pts = list(helix.construction_tool().flattening(0.01))
    axis = helix.dxf.axis_vector.normalize()
    base = helix.dxf.axis_base_point
    spline_height = (pts[-1] - pts[0]).dot(axis)
    spline_pitch = spline_height / helix.dxf.turns
    spline_radius = max(
        ((p - base) - axis * (p - base).dot(axis)).magnitude for p in pts
    )
    r0 = (pts[0] - base) - axis * (pts[0] - base).dot(axis)
    r1 = (pts[1] - base) - axis * (pts[1] - base).dot(axis)
    spline_handed = 1 if r0.cross(r1).dot(axis) > 0 else 0
    print(
        f"{label:14s} | dxf: radius={helix.dxf.radius:g} turns={helix.dxf.turns:g} "
        f"turn_height={helix.dxf.turn_height:g} handedness={helix.dxf.handedness} "
        f"| spline: radius={spline_radius:.2f} pitch={spline_pitch:.2f} "
        f"height={spline_height:.2f} handedness={spline_handed}"
    )


def main() -> None:
    doc = ezdxf.new("R2010")
    blk = doc.blocks.new("SPRING")
    blk.add_helix(radius=1.0, pitch=2.0, turns=3.0, ccw=True)
    msp = doc.modelspace()

    scaled_ref = msp.add_blockref(
        "SPRING", (0, 0, 0), dxfattribs={"xscale": 10, "yscale": 10, "zscale": 10}
    )
    scaled = explode_block_reference(scaled_ref, msp)[0]
    describe("scale 10", scaled)

    mirrored_ref = msp.add_blockref("SPRING", (25, 0, 0), dxfattribs={"xscale": -1})
    mirrored = explode_block_reference(mirrored_ref, msp)[0]
    describe("mirror x", mirrored)

    x_helix = msp.add_helix(radius=2.0, pitch=2.0, turns=3.0, ccw=True)
    x_helix.rotate_y(math.pi / 2)
    x_helix.scale(5.0, 1.0, 1.0)
    x_helix.translate(40, 0, 0)
    describe("x-axis scale", x_helix)

    out_path = Path(__file__).with_name("helix_transform.dxf")
    doc.saveas(out_path)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
