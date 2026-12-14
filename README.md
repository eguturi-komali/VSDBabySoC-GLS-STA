BabySoC GLS and Multi-Corner STA (OpenSTA)
============================================

Gate-level simulation (GLS) and 13-corner static timing analysis of VSDBabySoC using Yosys, Icarus Verilog, GTKWave, and OpenSTA.

My Unique Parameters
--------------------

| Parameter | Value |
| --- | --- |
| Clock period on pll/CLK | 14.00 ns |
| set_clock_uncertainty -setup | 0.35 ns |
| set_clock_uncertainty -hold | 0.05 ns |
| Focus corner | ss_n40C_1v40 |
| GLS checkpoint time | 71.73 us (71730 ns) |

Status
------

| Stage | State |
| --- | --- |
| Step 1: GLS (Yosys + iverilog) | DONE |
| Step 2: Reference STA (10 ns, no uncertainty, 13 corners) | DONE |
| Step 3: Hand predictions | DONE |
| Step 4: My STA + 4 graphs | DONE |
| Step 5: Deep dive at ss_n40C_1v40 | DONE |
| Step 6: Think and Answer | DONE |
| Conclusion | DONE |

Tools
-----

- Yosys (synthesis to Sky130 tt_025C_1v80)
- Icarus Verilog (iverilog / vvp)
- GTKWave
- OpenSTA
- Python 3 (matplotlib for plotting)

GLS and STA Flow Diagram
------------------------

<img width="1948" height="2868" alt="Block_diagram" src="https://github.com/user-attachments/assets/4110284d-a95a-4cf7-b67d-bc162797d89e" />


Step 1: Gate-Level Simulation (GLS)
-----------------------------------

Goal: Verify that the Yosys-synthesized gate-level netlist matches the RTL behavior at the 71.73 us checkpoint and inspect startup/reset behavior.

1.1 Pre-Synthesis (RTL) Simulation

cd ~/VSDBabySoC
sed -i 's/reg rc_out;/wire rc_out;/' src/module/testbench.v
iverilog -g2012 -o pre_synth.vvp -DPRE_SYNTH_SIM \
  -I src/include -I src/module -I output/compiled_tlv \
  src/module/testbench.v src/module/rc_filter.v
vvp pre_synth.vvp
gtkwave pre_synth_sim.vcd &

<img width="1920" height="923" alt="commands_presynthesis" src="https://github.com/user-attachments/assets/6284b3d2-1149-4a70-bd1b-d079f1de1be0" />

1.2 Synthesis and Post-Synthesis GLS

avsdpll and avsddac are analog macros and are blackboxed during synthesis. Yosys maps the digital logic (rvmyth and vsdbabysoc) to Sky130 standard cells (tt_025C_1v80) and writes the gate-level netlist. The netlist is then compiled with -DFUNCTIONAL -DPOST_SYNTH_SIM and simulated with vvp to generate post_synth_sim.vcd.

1.3 Result: RTL vs. Gate-Level at 71.73 us

| Signal | Pre-synth @ 71.73 us | Post-synth @ 71.73 us |
| --- | --- | --- |
| RV_TO_DAC[9:0] | 0x0BE | 0x0BE |
| OUT | Matching waveform | Matching waveform |

<img width="1920" height="923" alt="GTKWave-pre_synth_71 7us" src="https://github.com/user-attachments/assets/14be7616-a3c1-4a9a-8363-2a913249b14d" />
<img width="1920" height="923" alt="GTKWave-post_synth_71 7us" src="https://github.com/user-attachments/assets/3159a1fb-f4d6-4e8a-920b-d61ef43356d5" />


1.4 Complete Waveforms and Startup/Reset Comparison (0 ns to 3 us)

<img width="1920" height="923" alt="pre_synth_complete_waveform" src="https://github.com/user-attachments/assets/62d55246-f160-4538-88ed-10abe121843d" />

<img width="1920" height="923" alt="post_synth_complete_waveform" src="https://github.com/user-attachments/assets/f2a4e19a-aa2d-4c64-b781-862f6cc14080" />
<img width="1920" height="923" alt="pre_synth_reset" src="https://github.com/user-attachments/assets/61f82abb-5cf4-41e9-b7fb-bb0652c4505d" />

<img width="1920" height="923" alt="post_synth_reset" src="https://github.com/user-attachments/assets/03ae5629-2ead-43d4-aa65-7bbc0d40d1b1" />


- RV_TO_DAC[9:0] starts as unknown (xxx) while reset is active in both RTL and gate-level runs.
- Once reset settles, both waveforms transition identically through 011, 000, 001, 003, and onward.

Step 2: Reference STA (10.00 ns, No Uncertainty)
------------------------------------------------

cd ~/VSDBabySoC
sta -exit ref_sta.tcl | tee ref_sta_results.txt
cat ref_sta_results.txt

<img width="1920" height="923" alt="Reference_STA" src="https://github.com/user-attachments/assets/89b8bdc6-64b6-40eb-bcdf-4006217e0cec" />


Focus Corner (ss_n40C_1v40) Reference Results:
- Worst Setup Slack: -23.0861 ns
- Worst Hold Slack: +1.1249 ns
- WNS: -23.0861 ns
- TNS: -18169.6692 ns

Step 3: Hand Predictions (ss_n40C_1v40)
--------------------------------------

Using the 10.00 ns reference results and applying the 14.00 ns clock period (+4.00 ns) with 0.35 ns setup uncertainty and 0.05 ns hold uncertainty:

- Predicted Setup Slack: -23.0861 + 4.00 - 0.35 = -19.4361 ns (VIOLATED)
- Predicted Hold Slack: +1.1249 - 0.05 = +1.0749 ns (MET)
<img width="1083" height="1600" alt="Predictions" src="https://github.com/user-attachments/assets/11a37094-3268-4799-a004-5a7bad24ad69" />

<img width="1074" height="1600" alt="Predictions-2" src="https://github.com/user-attachments/assets/e22c15bc-82dc-4f76-a029-f22b6fcfe238" />


Step 4: My STA (14.00 ns) and 13-Corner Graphs
----------------------------------------------

cd ~/VSDBabySoC
sta -exit my_sta_14ns.tcl | tee my_sta_14ns_results.txt
python3 plot_sta_graphs.py

| Check (ss_n40C_1v40) | 10 ns Reference | Hand Prediction | OpenSTA (14 ns) |
| --- | --- | --- | --- |
| Worst Setup Slack (max) | -23.0861 ns | -19.4361 ns | -19.44 ns (VIOLATED) |
| Worst Hold Slack (min) | +1.1249 ns | +1.0749 ns | +1.07 ns (MET) |
### 13-Corner Multi-PVT Timing Comparison (10.00 ns Reference vs. 14.00 ns My STA)

| PVT Corner | Ref Setup (10 ns) | My Setup (14 ns) | Ref Hold (10 ns) | My Hold (14 ns) | Ref WNS (10 ns) | My WNS (14 ns) | Ref TNS (10 ns) | My TNS (14 ns) | Status (14 ns) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `ff_100C_1v65` | +3.8820 | +7.5320 | +0.2491 | +0.1991 | +3.8820 | +7.5320 | 0.0000 | 0.0000 | MET |
| `ff_100C_1v95` | +4.8040 | +8.4540 | +0.1960 | +0.1460 | +4.8040 | +8.4540 | 0.0000 | 0.0000 | MET |
| `ff_n40C_1v56` | +1.6943 | +5.3443 | +0.2915 | +0.2415 | +1.6943 | +5.3443 | 0.0000 | 0.0000 | MET |
| `ff_n40C_1v65` | +2.8740 | +6.5240 | +0.2551 | +0.2051 | +2.8740 | +6.5240 | 0.0000 | 0.0000 | MET |
| `ff_n40C_1v76` | +3.9343 | +7.5843 | +0.2243 | +0.1743 | +3.9343 | +7.5843 | 0.0000 | 0.0000 | MET |
| `ff_n40C_1v95` | +5.1212 | +8.7712 | +0.1875 | +0.1375 | +5.1212 | +8.7712 | 0.0000 | 0.0000 | MET |
| `ss_100C_1v40` | -11.9939 | -8.3439 | +0.9053 | +0.8553 | -11.9939 | -8.3439 | -8719.1677 | -5200.5686 | SETUP VIOLATED |
| `ss_100C_1v60` | -5.1054 | -1.4554 | +0.6420 | +0.5920 | -5.1054 | -1.4554 | -3030.9858 | -282.2334 | SETUP VIOLATED |
| `ss_n40C_1v28` | -47.5194 | -43.8694 | +1.8296 | +1.7796 | -47.5194 | -43.8694 | -39189.1128 | -35610.4184 | SETUP VIOLATED |
| `ss_n40C_1v35` | -29.9485 | -26.2985 | +1.3475 | +1.2975 | -29.9485 | -26.2985 | -24548.3104 | -20996.8609 | SETUP VIOLATED |
| **`ss_n40C_1v40`** | **-23.0861** | **-19.4361** | **+1.1249** | **+1.0749** | **-23.0861** | **-19.4361** | **-18169.6692** | **-14621.6975** | **SETUP VIOLATED** |
| `tt_025C_1v80` | +2.1330 | +5.7830 | +0.3096 | +0.2596 | +2.1330 | +5.7830 | 0.0000 | 0.0000 | MET |
| `tt_100C_1v80` | +2.4582 | +6.1082 | +0.3145 | +0.2645 | +2.4582 | +6.1082 | 0.0000 | 0.0000 | MET |

<img width="1920" height="923" alt="setup_slack" src="https://github.com/user-attachments/assets/2b7f8ad1-e94e-494b-8e68-c5b989d5d82d" />

<img width="1920" height="923" alt="Hold slack" src="https://github.com/user-attachments/assets/6526148c-e5de-493a-9e27-114820859496" />


<img width="1920" height="923" alt="WNS comparision" src="https://github.com/user-attachments/assets/8f03df62-1a36-4755-818a-61486bf6ff07" />


<img width="1920" height="923" alt="TNS comparision" src="https://github.com/user-attachments/assets/e367afd2-c41e-4015-96bd-80c5c99bed71" />

Step 5: Deep Dive at ss_n40C_1v40
---------------------------------

cd ~/VSDBabySoC
sta -exit step5_deep_dive.tcl | tee step5_ss_n40C_1v40_paths.txt


<img width="1920" height="923" alt="worst_setup_path" src="https://github.com/user-attachments/assets/38a0bfd4-0c41-424c-9e29-2a692c224a52" />
<img width="1920" height="923" alt="worst_hold_path" src="https://github.com/user-attachments/assets/f979ddef-952a-44f6-a06b-679ca9453ad6" />
<img width="842" height="1280" alt="Step5" src="https://github.com/user-attachments/assets/3b8cc988-1c95-4c62-a830-0f17d4a00afb" />
<img width="1280" height="715" alt="Step5_1" src="https://github.com/user-attachments/assets/5fe16e41-570c-43e0-b731-c368dd45b452" />

- Worst Setup Path (-19.44 ns): Launches from core/_10238_ (dfxtp_1), passes through core/_04576_ (clkinv_1, 0.24 ns), core/_04578_ (nor2_1, 15.27 ns, fanout 132), core/_07128_ (nand3_1, 11.68 ns, fanout 59), core/_07129_ (nand2_1, 3.00 ns), and core/_07131_ (a21oi_1, 0.72 ns), ending at core/_09547_. Arrival: 32.20 ns vs. Required: 12.77 ns.
- Worst Hold Path (+1.07 ns): Direct path from core/_10359_/Q to core/_10126_/D (dfxtp_1). Arrival: 0.91 ns vs. Required: -0.17 ns.

Step 6: Think and Answer
------------------------

1. Would synthesizing with ss_n40C_1v40 give a different netlist and slack?
- Yes. Synthesis (abc -liberty) picks cell sizes and structures logic based on the target .lib delays. Using the slower ss_n40C_1v40 library forces the tool to pick stronger drive-strength cells and buffer high-fanout nets (core/_04578_), producing a different netlist and better setup slack than -19.44 ns.

2. Why is the hint repo's per-corner setup slack almost always just above 0?
- Each corner in the hint repo is tested with its own tuned clock period (set just above that corner's critical path delay) instead of one fixed period (10 ns or 14 ns) for all 13 corners, which naturally keeps slack just above 0.00 ns.

<img width="1240" height="1280" alt="Step-6" src="https://github.com/user-attachments/assets/009bdcb6-1b2d-4c50-b334-a1b63b94940b" />
<img width="1280" height="863" alt="photo_6122837615938573551_y" src="https://github.com/user-attachments/assets/dc9110e4-ffd0-48a0-97c5-45579a9c5f4f" />
<img width="1280" height="1103" alt="photo_6122837615938573552_y" src="https://github.com/user-attachments/assets/79a7143c-f07d-4ae9-9e2b-fa2cce9ac76e" />



Conclusion
----------

Functional equivalence between RTL and the synthesized gate-level netlist was confirmed at 71.73 us (RV_TO_DAC = 0x0BE, OUT matched). For ss_n40C_1v40, the hand-calculated predictions (-19.4361 ns setup, +1.0749 ns hold) matched OpenSTA (-19.44 ns setup, +1.07 ns hold) because period and uncertainty changes shift the data required time linearly without altering cell delays. At 14.00 ns, all ff and tt corners met timing, while all ss corners remained setup-violated due to high-fanout bottlenecks like core/_04578_ (fanout 132).
