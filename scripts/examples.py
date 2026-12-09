"""Original circuit topologies and illustrative timing for the bundled figures."""

from circuit import Circuit
from digital_timing import BUS_STYLES, BusSegment, DigitalTiming
from timing import Segment as S, Timing, piecewise
from vector import (BLUE, INK, MUTED, ORANGE, PALE_BLUE, PALE_GRAY,
                    PALE_TEAL, PALE_VIOLET, TEAL, VIOLET, Figure, quantity as q)


def cell_array():
    fig = Figure(183, 69, "IGZO 2T0C cell and array",
                 "IGZO write and read transistors, intrinsic storage capacitance and a 2 by 2 array.", output_width_mm=244)
    c = Circuit(fig)
    with fig.panel(0, 9, 15, "IGZO 2T0C storage cell"):
        fig.rect(25, 21, 185, 131, fill=PALE_GRAY, radius=4)
        write = c.mos(71, 67, "igzo", rotation=90, color=BLUE)
        read = c.mos(159, 97, "igzo", color=ORANGE)
        c.wire((10, 67), write["s"], stroke=BLUE)
        c.wire((71, 43), write["g"], stroke=BLUE)
        c.wire(write["d"], (116, 67), (116, 97), read["g"])
        cap_top, cap_bottom = c.passive(116, 123, "capacitor", color=MUTED, dashed=True)
        c.wire((116, 97), cap_top)
        c.ground(*cap_bottom, color=MUTED)
        c.wire(read["d"], (159, 52), (221, 52), stroke=ORANGE)
        c.wire(read["s"], (159, 131), (221, 131), stroke=ORANGE)
        c.node((116, 67))
        c.node((116, 97))
        fig.text(10, 55, "WBL", fill=BLUE, weight="bold")
        fig.text(71, 39, "WWL", anchor="middle", fill=BLUE, weight="bold")
        fig.text(221, 44, "RBL", anchor="end", fill=ORANGE, weight="bold")
        fig.text(221, 123, "RWL", anchor="end", fill=ORANGE, weight="bold")
        fig.text(71, 80, q("M", "W"), anchor="middle")
        fig.text(171, 99, q("M", "R"))
        fig.text(121, 76, "SN", size=6, weight="bold")
        fig.text(105, 125, q("C", "SN"), anchor="end", fill=MUTED)
        fig.arrow((39, 89), (98, 89), stroke=BLUE, width=0.85, size=4.1)
        fig.text(68.5, 99, q("I", "write"), anchor="middle", fill=BLUE)
        fig.arrow((194, 66), (194, 112), stroke=ORANGE, width=0.85, size=4.1)
        fig.text(200, 89, q("I", "read"), fill=ORANGE)
        fig.text(25, 166, "Dashed plates show intrinsic storage capacitance.", size=6, fill=MUTED)

    with fig.panel(1, 258, 15, "2 × 2 array interconnect"):
        columns = [(66, 121), (162, 217)]
        rows = [(49, 0), (105, 1)]
        for col, (left, right) in enumerate(columns):
            for x, name, color in [(left - 8, "WBL", BLUE), (right + 8, "RBL", ORANGE)]:
                c.wire((x, 37), (x, 148), stroke=color, width=0.85)
                fig.text(x, 31, q("", str(col), prefix=name), anchor="middle", fill=color, size=6)
        for y, row in rows:
            rail_write, rail_read = y + 32, y + 42
            for yy, name, color in [(rail_write, "WWL", BLUE), (rail_read, "RWL", ORANGE)]:
                c.wire((32, yy), (235, yy), stroke=color, width=0.72)
                fig.text(26, yy + 1.9, q("", str(row), prefix=name), anchor="end", fill=color, size=6)
            for col, (left, right) in enumerate(columns):
                selected = row == col == 0
                fill = PALE_TEAL if selected else PALE_GRAY
                fig.rect(left, y, right - left, 20, fill=fill, radius=3,
                         stroke=TEAL if selected else "#C1CDD6", line=0.55)
                fig.text((left + right) / 2, y + 12, f"Cell {row},{col}", anchor="middle",
                         weight="bold" if selected else "normal", size=6.1)
                for x, xx, color in [(left - 8, left, BLUE), (right + 8, right, ORANGE)]:
                    c.wire((x, y + 10), (xx, y + 10), stroke=color)
                    c.node((x, y + 10), color=color)
                write_pin, read_pin = left + 15, right - 15
                c.wire((write_pin, y + 20), (write_pin, rail_write), stroke=BLUE)
                c.wire((read_pin, y + 20), (read_pin, rail_read), stroke=ORANGE)
                c.node((write_pin, rail_write), color=BLUE)
                c.node((read_pin, rail_read), color=ORANGE)
        fig.text(32, 166, "Dots mark electrical connections.", size=6, fill=MUTED)
    return fig


def state_key(fig, x, y):
    for offset, color, dash, label in [(0, BLUE, None, "Data 1"), (44, ORANGE, "3 2", "Data 0")]:
        fig.line((x + offset, y - 2), (x + offset + 12, y - 2), stroke=color, width=1.2, dash=dash)
        fig.text(x + offset + 16, y, label, size=6, fill=INK)


def rw_timing():
    fig = Figure(183, 96, "2T0C write and read sequence",
                 "Qualitative 2T0C waveforms for write, hold, bitline precharge and sensing. RWL is active low.", output_width_mm=244)
    fig.text(9, 14, "2T0C write and read sequence", size=8.1, weight="bold")
    state_key(fig, 415, 14)
    t = Timing(fig, 73, 500, 27, 239, 0, 16)
    for phase in [(0, 3.8, "Write", PALE_BLUE, BLUE),
                  (3.8, 7.2, "Hold", PALE_GRAY, MUTED),
                  (7.2, 10, "Precharge", PALE_TEAL, TEAL),
                  (10, 16, "Read", PALE_VIOLET, VIOLET)]:
        start, end, text, fill, color = phase
        t.phase(start, end, text, fill, color=color)

    def bitline(final):
        return piecewise(0, 0.22, S(7.5, 0.22, "hold"), S(9.5, 0.91, "exp", 0.44),
                         S(10.4, 0.91, "hold"), S(15.4, final, "exp", 2.4), S(16, final, "hold"))

    bitline_one, bitline_zero = bitline(0.21), bitline(0.84)
    t.window(10.4, 13.8, 45, 239, fill="#DCD4EB")
    delta_high, delta_low = t.difference_band(bitline_zero, bitline_one, 10.4, 13.8,
                                               205, 182, fill="#CDC0E0")
    for time in (0.8, 3, 7.5, 9.5, 10.4, 13.8):
        t.guide(time)
    t.interval(0.8, 3, 54, q("t", "W"), color=BLUE)
    t.interval(10.4, 13.8, 54, q("t", "sense"), color=VIOLET)
    for y in (78, 101, 124, 147, 178, 211):
        t.separator(y)
    t.digital("WWL", 72, 61, 0, [(0.8, 1), (3, 0)], color=BLUE)
    t.digital("RWL", 95, 84, 1, [(10.4, 0), (15.4, 1)], color=ORANGE)
    t.digital("PRE", 118, 107, 0, [(7.5, 1), (9.5, 0)], color=TEAL)
    t.digital("SAE", 141, 130, 0, [(13.8, 1), (15.4, 0)], color=VIOLET)

    storage = piecewise(0, 0.12, S(0.8, 0.12, "hold"), S(3, 0.87, "exp", 0.5),
                        S(10.4, 0.79, "exp", 9), S(10.65, 0.76, "exp", 0.07), S(16, 0.73))
    t.analog(storage, 173, 152, label=q("V", "SN"), color=BLUE)
    t.analog([(0, 0.12), (16, 0.09)], 173, 152, color=ORANGE, dash="3 2")
    t.analog(bitline_one, 205, 182, label=q("V", "RBL"), color=BLUE)
    t.analog(bitline_zero, 205, 182, color=ORANGE, dash="3 2")
    t.difference(13.8, delta_high, delta_low, q("V", "BL", prefix="Δ"), color=VIOLET)
    for peak, final, color, dash in [(0.91, 0.46, BLUE, None), (0.17, 0.1, ORANGE, "3 2")]:
        current = piecewise(0, 0, S(10.4, 0, "hold"), S(10.74, peak, "exp", 0.09),
                            S(15.4, final, "exp", 2.8), S(15.64, 0, "exp", 0.065), S(16, 0, "hold"))
        t.analog(current, 233, 216, label=q("I", "read") if dash is None else None, color=color, dash=dash)
    t.axis(247)
    fig.text(9, 257, "Illustrative waveforms · RWL active low", size=6, fill=MUTED)
    return fig


def csa_vsa():
    fig = Figure(183, 73, "Charge integration and voltage sensing",
                 "A charge-sensitive amplifier drives a voltage-sensitive stage. The traces illustrate two logic states.", output_width_mm=244)
    c = Circuit(fig)
    with fig.panel(0, 9, 15, "Charge integration and voltage sensing"):
        fig.rect(24, 31, 110, 134, fill=PALE_BLUE, radius=4)
        fig.rect(140, 31, 94, 134, fill=PALE_VIOLET, radius=4)
        fig.text(30, 43, "Integrate", fill=BLUE, weight="bold")
        fig.text(146, 43, "Resolve", fill=VIOLET, weight="bold")
        amp = c.block(61, 113, "CSA", width=46, height=44, color=BLUE)
        latch = c.block(156, 113, "VSA", width=46, height=44, color=VIOLET)
        top = 63
        left, right = c.passive(82, top, "capacitor", horizontal=True)
        c.wire(amp["minus"], (43, amp["minus"][1]), (43, top), left)
        c.wire(right, (118, top), (118, 113))
        start, end = c.passive(82, 82, "switch", horizontal=True, color=MUTED)
        c.wire((43, 82), start)
        c.wire(end, (118, 82))
        c.node((43, 82))
        c.node((118, 82))
        fig.text(82, 52, q("C", "f"), anchor="middle")
        fig.text(82, 93, "Reset", anchor="middle", size=6, fill=MUTED)
        c.wire((9, amp["minus"][1]), amp["minus"])
        c.node((43, amp["minus"][1]))
        fig.text(9, 98, q("I", "read"), fill=BLUE)
        fig.arrow((12, 113), (31, 113), stroke=BLUE, size=3)
        c.wire(amp["plus"], (49, amp["plus"][1]), (49, 145))
        fig.text(49, 156, q("V", "CM"), anchor="middle", fill=MUTED)
        c.wire(amp["out"], (147, 113), (147, latch["minus"][1]), latch["minus"])
        c.node((118, 113))
        fig.text(120, 127, q("V", "CSA"), fill=BLUE)
        c.wire(latch["plus"], (148, latch["plus"][1]), (148, 145))
        fig.text(148, 156, q("V", "ref"), anchor="middle", fill=MUTED)
        xx, yy = latch["enable"]
        c.wire(latch["enable"], (xx, 145), stroke=VIOLET)
        fig.text(xx, 156, "SAE", anchor="middle", fill=VIOLET, size=6.1)
        c.wire(latch["out"], (241, 113), stroke=INK)
        fig.text(241, 106, q("D", "out"), anchor="end")
        fig.text(24, 178, "Conceptual signal path", size=6, fill=MUTED)

    with fig.panel(1, 264, 15, "Readout transients"):
        state_key(fig, 154, 0)
        t = Timing(fig, 42, 241, 28, 156, 0, 10)
        for start, end, label, fill, color in [(0, 1.4, "Reset", PALE_GRAY, MUTED),
                                               (1.4, 6.1, "Integrate", PALE_BLUE, BLUE),
                                               (6.1, 10, "Resolve", PALE_VIOLET, VIOLET)]:
            t.phase(start, end, label, fill, color=color)
        for tm in (1.4, 6.1):
            t.guide(tm)
        t.interval(1.4, 6.1, 55, q("t", "sense"), color=VIOLET)
        t.separator(88)
        t.separator(124)
        first = piecewise(0, 0, S(1.4, 0, "hold"), S(1.82, 0.92, "exp", 0.12),
                          S(6.1, 0.75, "exp", 2.8), S(6.55, 0, "exp", 0.12), S(10, 0, "hold"))
        second = piecewise(0, 0, S(1.4, 0, "hold"), S(1.82, 0.27, "exp", 0.12),
                           S(6.1, 0.17, "exp", 2.8), S(6.55, 0, "exp", 0.12), S(10, 0, "hold"))
        t.analog(first, 83, 60, label=q("I", "read"), color=BLUE)
        t.analog(second, 83, 60, color=ORANGE, dash="3 2")
        ref = 117 - (117 - 93) * 0.51
        fig.line((t.x(1.4), ref), (t.x(9.35), ref), stroke=MUTED, width=0.62, dash="1.6 2.2")
        fig.text(t.x(9.85), ref + 1.5, q("V", "ref"), anchor="end", fill=MUTED, size=5.8)
        for value, color, dash in [(0.14, BLUE, None), (0.73, ORANGE, "3 2")]:
            trace = piecewise(0, 0.94, S(1.4, 0.94, "hold"), S(6.1, value, "exp", 13),
                              S(10, value, "hold"))
            t.analog(trace, 117, 93, label=q("V", "CSA") if dash is None else None, color=color, dash=dash)
        output = piecewise(0, 0.08, S(6.1, 0.08, "hold"), S(7.65, 0.92, "exp", 0.37),
                           S(10, 0.92, "hold"))
        t.analog(output, 151, 130, label=q("D", "out"), color=BLUE)
        t.analog([(0, 0.08), (10, 0.08)], 151, 130, color=ORANGE, dash="3 2")
        t.axis(168)
        fig.text(42, 178, "Illustrative waveforms", size=6, fill=MUTED)
    return fig


def digital_bus_timing():
    fig = Figure(183, 102, "2T0C memory interface burst timing",
                 "An illustrative four-beat write and read to the same active row, with cycle-aligned commands, "
                 "addresses and data. X marks an undefined value and Z marks a high-impedance bus.",
                 output_width_mm=244)
    fig.text(9, 15, "2T0C memory interface burst timing", size=8.1, weight="bold")
    end = 15.85
    t = DigitalTiming(fig, 73, 500, 28, 271, -0.35, end)
    write_fill, _ = BUS_STYLES["write"]
    for start, stop, label, fill, color in [
        (t.start, 2, "Activate", PALE_BLUE, BLUE),
        (2, 6, "Write burst", write_fill, ORANGE),
        (6, 9, "Write recovery", PALE_GRAY, MUTED),
        (9, 11, "Read latency", PALE_TEAL, TEAL),
        (11, 15, "Read burst", PALE_VIOLET, VIOLET),
        (15, end, "Idle", PALE_GRAY, MUTED),
    ]:
        t.band(start, stop, label, fill, color=color)

    t.interval(0, 2, 59, q("t", "RCD"), color=BLUE)
    t.interval(6, 9, 59, q("t", "WR"), color=ORANGE)
    t.interval(9, 11, 64, q("t", "RL"), color=VIOLET)
    for y in (103, 130, 159, 188, 217, 246):
        fig.line((t.left, y), (t.right, y), stroke="#E3E9EF", width=0.46)

    t.clock(0, 16, 95, 82, numbers_y=74)
    t.digital("CS_N", 122, 110, 1, [(0, 0), (15, 1)])
    t.bus("CMD[2:0]", 152, 137, [BusSegment(0, "", "X"), BusSegment(1, "ACT"),
                                BusSegment(2, "NOP"), BusSegment(3, "WR"), BusSegment(9, "NOP"),
                                BusSegment(10, "RD"), BusSegment(15, "NOP"), BusSegment(end, state="X")])
    t.bus("ADDR[7:0]", 181, 166, [BusSegment(0, "", "X"), BusSegment(2, "Row 0x1A"),
                                 BusSegment(4, "Col 0x04"), BusSegment(9, state="X"),
                                 BusSegment(11, "Col 0x04"), BusSegment(end, state="X")], role="address")
    t.bus("WDATA[31:0]", 210, 195, [BusSegment(2, state="Z"),
                                   *(BusSegment(3 + i, f"D{i}") for i in range(4)),
                                   BusSegment(end, state="Z")], role="write")
    t.digital("RD_VALID", 238, 226, 0, [(11, 1), (15, 0)],
              color=VIOLET, high_fill=PALE_VIOLET)
    t.bus("RDATA[31:0]", 267, 252, [BusSegment(11, state="Z"),
                                   *(BusSegment(12 + i, f"D{i}") for i in range(4)),
                                   BusSegment(end, state="Z")], role="read")
    fig.text(9, 281, "Illustrative interface · CS_N active low", size=5.9, fill=MUTED)
    fig.text(500, 281, "X  undefined     Z  high impedance", size=5.9, anchor="end", fill=MUTED)
    return fig


def cmos_mos_showcase():
    fig = Figure(118, 69, "CMOS MOSFET symbols",
                 "A CMOS inverter and a comparison of vertical, horizontal and mirrored MOSFET symbols.")
    c = Circuit(fig)
    width = 1.15
    with fig.panel(0, 13, 16, "CMOS inverter"):
        axis = 55
        p1_y, n1_y = 62, 126
        supply_y, ground_y = 34, 157
        p1 = c.mos(axis, p1_y, "pmos", rotation=180, mirror=True, width=width)
        n1 = c.mos(axis, n1_y, "nmos", width=width)
        wb = (axis, (p1_y + n1_y) / 2)
        c.wire((axis, supply_y), p1["s"], width=width)
        c.wire(p1["d"], n1["d"], width=width)
        c.wire(n1["s"], (axis, ground_y), width=width)
        c.wire((axis - 10.5, supply_y), (axis + 10.5, supply_y), width=width)
        for y, half in ((ground_y, 9), (ground_y + 3, 5.8), (ground_y + 6, 2.6)):
            c.wire((axis - half, y), (axis + half, y), width=width)
        fig.text(axis, supply_y - 6, q("V", "DD"), anchor="middle", size=7.2)
        fig.text(axis, ground_y + 15, "GND", anchor="middle", size=6.2)
        for y, pins, label in ((p1_y, p1, "P1"), (n1_y, n1, "N1")):
            c.wire((axis - 27, y), pins["g"], stroke=TEAL, width=width)
            fig.text(axis - 31, y + 2.4, "X", anchor="end", fill=TEAL, size=7.2, weight="bold")
            fig.text(axis + 10, y + 2.4, label, size=7.2, weight="bold")
        c.wire(wb, (axis + 24, wb[1]), stroke=TEAL, width=width)
        fig.dot(*wb, radius=1.9)
        fig.text(axis + 28, wb[1] + 2.4, "WB", fill=TEAL, size=7.2, weight="bold")

    with fig.panel(1, 135, 16, "MOSFET orientations"):
        for y, name in ((49, "Vertical"), (95, "Horizontal"), (140, "Mirrored")):
            fig.text(0, y + 2.2, name, fill=MUTED)
        for x, kind in ((72, "nmos"), (148, "pmos")):
            fig.text(x, 21, kind.upper(), anchor="middle", size=6.7, weight="bold")
            c.mos(x, 49, kind, width=width)
            c.mos(x, 95, kind, rotation=90, width=width)
            c.mos(x, 140, kind, mirror=True, width=width)
    return fig


EXAMPLES = {
    "fig1_igzo_2t0c_cell_array": cell_array,
    "fig2_2t0c_rw_timing": rw_timing,
    "fig3_nature_composite_csa_vsa": csa_vsa,
    "fig4_digital_bus_timing": digital_bus_timing,
    "fig5_cmos_mos_showcase": cmos_mos_showcase,
}

