read_liberty src/lib/sky130_fd_sc_hd__ss_n40C_1v40.lib
read_liberty src/lib/avsdpll.lib
read_liberty src/lib/avsddac.lib
read_verilog output/post_synth_sim/vsdbabysoc.synth.v
link_design vsdbabysoc
read_sdc my_sta_14ns.sdc

puts "=========================================="
puts "WORST SETUP PATH (-path_delay max)"
puts "=========================================="
report_checks -path_delay max -fields {slew cap input_pins fanout}

puts "\n=========================================="
puts "WORST HOLD PATH (-path_delay min)"
puts "=========================================="
report_checks -path_delay min -fields {slew cap input_pins fanout}
