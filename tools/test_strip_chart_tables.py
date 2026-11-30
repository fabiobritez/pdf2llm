#!/usr/bin/env python3
"""Tests for tools/strip_chart_tables.py."""

import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from strip_chart_tables import NOTE, strip_text


LINE_CHART = """\
![Line chart: Error percentage of reading versus temperature for 80 parts soldered down.](img/abc_img.jpg)

80 PARTS SOLDERED DOWN
V<sub>IN</sub> = 1.0V

The graph shows the error percentage of reading on the y-axis versus temperature.

| Temperature (°C) | Error (% of Reading) (Range) |
|------------------|------------------------------|
| -50              | -0.09 to -0.03               |
| 25               | -0.05 to 0.01                |
| 100              | -0.03 to 0.01                |

Line chart: Error percentage of reading versus temperature for 80 parts soldered down.

2972 TA01b

{1}------------------------------------------------

# TABLE OF CONTENTS

| | | | |
|---|---|---|---|
| **Features** ..... | 1 | **Applications** ..... | 1 |
"""

CIRCUIT_THEN_REAL_TABLE = """\
![Circuit: Circuit schematic of a THS4031 integrated circuit.](img/c_img.jpg)

The diagram shows a circuit schematic for the THS4031.

## Device Information<sup>(1)</sup>

| PART NUMBER | PACKAGE    | BODY SIZE (NOM)   |
|-------------|------------|-------------------|
| ADS79xx     | TSSOP (30) | 7.80 mm × 4.40 mm |

(1) For all available packages, see the orderable addendum at the end of the data sheet.
"""

DRAWING_DIMENSION_TABLE = """\
![Engineering drawing: 20-pin QFN outline.](img/pkg.jpg)

QFN-UT 20-pin outline drawing.

| Dimension | Min | Nom | Max |
|-----------|-----|-----|-----|
| A         | 0.50 | 0.55 | 0.60 |

Note 1: Dimensions are in millimeters.
"""

GRAPH_TITLED = """\
![Graph titled 'Fosc vs. VDDM'. Y-axis Fosc (MHz) from 1.3 to 2.5.](img/g.jpg)

One curve is almost flat just above 2.0.

| VDDM (V) | Fosc (MHz) |
|----------|------------|
| 1.3      | ~2.05      |
| 3.5      | ~2.10      |

**Figure 4. Fosc vs. VDDM**
"""

PROSE_ONLY_CHART = """\
![Supply current vs supply voltage](img/s.jpg)

The graph shows supply current rising almost linearly with voltage.

| Voltage (V) | Current (mA) |
|-------------|--------------|
| 2.7         | 1.2          |
| 5.5         | 3.4          |

**Figure 5. Supply Current vs Supply Voltage**
"""

TIMING_DIAGRAM = """\
![Timing diagram: I2C write frame format.](img/t.jpg)

SDA waveform on top, SCL below.

| Symbol | Parameter | Min | Max | Unit |
|--------|-----------|-----|-----|------|
| t_HD;STA | Hold time | 0.6 | — | µs |
"""

HISTOGRAM = """\
![Histogram: ADC code occurrences.](img/h.jpg)

| ADC CODE | NUMBER OF OCCURRENCES |
|----------|-----------------------|
| 2528     | ~1000                 |
| 2529     | ~29000                |
"""

ALREADY_STRIPPED = f"""\
![Line chart: Dropout voltage versus output current.](img/d.jpg)

**Dropout Voltage**

{NOTE}

1965 TA01b
"""

TWO_CHARTS = """\
![Line chart: Supply current vs voltage.](img/a.jpg)

The graph shows a rising line.

| V | I |
|---|---|
| 3 | 1 |

**Figure 1. Current**

![Bar chart: Efficiency at 1 MHz and 2 MHz.](img/b.jpg)

| Iout (A) | Eff 1 MHz | Eff 2 MHz |
|----------|-----------|-----------|
| 0.1      | 90        | 88        |

**Figure 2. Efficiency**
"""


class StripChartTablesTest(unittest.TestCase):
    def test_line_chart_table_removed_toc_kept(self):
        text, n = strip_text(LINE_CHART)
        self.assertEqual(n, 1)
        self.assertIn(NOTE, text)
        self.assertNotIn("| Temperature (°C)", text)
        self.assertIn("| **Features** .....", text)
        self.assertIn("80 PARTS SOLDERED DOWN", text)
        self.assertIn("The graph shows the error percentage", text)
        self.assertIn("2972 TA01b", text)
        self.assertTrue(text.endswith("\n"))

    def test_circuit_device_information_table_kept(self):
        text, n = strip_text(CIRCUIT_THEN_REAL_TABLE)
        self.assertEqual(n, 0)
        self.assertEqual(text, CIRCUIT_THEN_REAL_TABLE)
        self.assertIn("| PART NUMBER | PACKAGE", text)

    def test_mechanical_drawing_dimension_table_kept(self):
        text, n = strip_text(DRAWING_DIMENSION_TABLE)
        self.assertEqual(n, 0)
        self.assertEqual(text, DRAWING_DIMENSION_TABLE)

    def test_graph_titled_alt_stripped(self):
        text, n = strip_text(GRAPH_TITLED)
        self.assertEqual(n, 1)
        self.assertNotIn("| VDDM (V)", text)
        self.assertIn("**Figure 4. Fosc vs. VDDM**", text)
        self.assertIn("One curve is almost flat", text)

    def test_generic_alt_with_the_graph_shows_stripped(self):
        text, n = strip_text(PROSE_ONLY_CHART)
        self.assertEqual(n, 1)
        self.assertNotIn("| Voltage (V)", text)
        self.assertIn("**Figure 5. Supply Current vs Supply Voltage**", text)

    def test_timing_diagram_table_kept(self):
        text, n = strip_text(TIMING_DIAGRAM)
        self.assertEqual(n, 0)
        self.assertEqual(text, TIMING_DIAGRAM)

    def test_histogram_stripped(self):
        text, n = strip_text(HISTOGRAM)
        self.assertEqual(n, 1)
        self.assertNotIn("| ADC CODE", text)
        self.assertIn(NOTE, text)

    def test_idempotent_on_already_stripped(self):
        text, n = strip_text(ALREADY_STRIPPED)
        self.assertEqual(n, 0)
        self.assertEqual(text, ALREADY_STRIPPED)

    def test_two_charts_on_one_page(self):
        text, n = strip_text(TWO_CHARTS)
        self.assertEqual(n, 2)
        self.assertEqual(text.count(NOTE), 2)
        self.assertNotIn("| V | I |", text)
        self.assertNotIn("| Iout (A)", text)
        self.assertIn("**Figure 1. Current**", text)
        self.assertIn("**Figure 2. Efficiency**", text)

    def test_official_table_after_chart_caption_is_kept(self):
        src = """\
![Line chart: something versus temperature.](img/x.jpg)

The graph shows a curve.

**Table 3. Recommended Operating Conditions**

| Parameter | Min | Max |
|-----------|-----|-----|
| VDD       | 3.0 | 3.6 |
"""
        text, n = strip_text(src)
        self.assertEqual(n, 0)
        self.assertIn("| Parameter | Min | Max |", text)


    def test_image_glued_to_title_on_same_line(self):
        src = """\
**SHARE_CLK Output Frequency vs Temperature**![Line chart: Frequency versus temperature for three typical parts.](img/g10.jpg)

The graph shows three curves.

| Temperature (°C) | Frequency (kHz) |
|------------------|-----------------|
| -50              | 99.8            |
| 125              | 100.2           |

2972 G10
"""
        text, n = strip_text(src)
        self.assertEqual(n, 1)
        self.assertNotIn("| Temperature (°C)", text)
        self.assertIn("**SHARE_CLK Output Frequency vs Temperature**", text)
        self.assertIn("2972 G10", text)

    def test_no_tables_unchanged(self):
        src = "Just some text.\n\n![Circuit: a block.](img/z.jpg)\n\nA paragraph.\n"
        text, n = strip_text(src)
        self.assertEqual(n, 0)
        self.assertEqual(text, src)


if __name__ == "__main__":
    unittest.main()
