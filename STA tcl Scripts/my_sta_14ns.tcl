set lib_files [lsort [glob src/lib/sky130_fd_sc_hd__*.lib]]

puts "Corner             | Worst_Setup_Slack | Worst_Hold_Slack |      WNS |      TNS"
puts "--------------------------------------------------------------------------------"

foreach lib $lib_files {
    set corner [file rootname [file tail $lib]]
    regsub "sky130_fd_sc_hd__" $corner "" corner

    read_liberty $lib
    read_liberty src/lib/avsdpll.lib
    read_liberty src/lib/avsddac.lib
    read_verilog output/post_synth_sim/vsdbabysoc.synth.v
    link_design vsdbabysoc
    read_sdc my_sta_14ns.sdc

    set setup_slack [sta::worst_slack -max]
    set hold_slack  [sta::worst_slack -min]
    set wns         [sta::worst_slack -max]
    set tns         [sta::total_negative_slack -max]

    puts [format "%-18s | %17.4f | %16.4f | %8.4f | %8.4f" $corner $setup_slack $hold_slack $wns $tns]
}
