## How it works

Prism generates a 640 x 480 VGA picture using horizontal and vertical pixel counters and a frame phase counter. The sum of the horizontal and vertical position, offset by the frame phase, creates diagonal color stripes. The phase increments or decrements once per frame depending on input 0. Input 1 selects one of two palettes. Input switches are synchronized to the pixel clock. RGB is zero during blanking, and the output follows the TinyVGA Pmod pin mapping. The design needs no framebuffer, multiplier or secondary clock.

## How to test

Connect a TinyVGA Pmod to the dedicated outputs and a compatible VGA monitor. Supply a 25.175 MHz pixel clock (25 MHz may also work with some displays), assert reset low for several clocks, then release it. Diagonal stripes should move across the display. Toggle input 0 to reverse movement and input 1 to change the palette. All other input pins are unused. In VGA Playground, import the GitHub project and use the first two input buttons. The cocotb test checks the first scanline, horizontal sync, blanking, palette switching and unused bidirectional outputs.

## External hardware

TinyVGA Pmod and VGA monitor for physical display testing.
