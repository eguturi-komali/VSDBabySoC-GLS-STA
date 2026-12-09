create_clock -name clk -period 14.00 [get_pins pll/CLK]
set_clock_uncertainty -setup 0.35 [get_clocks clk]
set_clock_uncertainty -hold 0.05 [get_clocks clk]
