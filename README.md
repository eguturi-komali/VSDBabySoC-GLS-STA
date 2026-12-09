VSDBABYSOC — GATE-LEVEL SIMULATION AND MULTI-CORNER STA

TASK DESCRIPTION

This project performs Gate-Level Simulation (GLS) using Yosys and Icarus Verilog, followed by multi-corner Static Timing Analysis (STA) using OpenSTA across 13 PVT corners for the VSDBabySoC design.

| Parameter | Assigned Value | Description |
| --- | --- | --- |
| Synthesis library corner | tt_025C_1v80 | Sky130 standard-cell library used for Yosys synthesis. |
| GLS checkpoint | 71.73 µs | Time at which RV_TO_DAC and OUT are compared in RTL and gate-level waveforms. |
| Reference clock period | 10.00 ns | Baseline clock period on pll/CLK for the reference STA run. |
| Custom clock period | 14.00 ns | Assigned clock period on pll/CLK for the custom STA run. |
| Setup uncertainty | 0.35 ns | Timing margin reducing the available time before the capture edge. |
| Hold uncertainty | 0.05 ns | Timing margin increasing how long data must remain stable for the hold check. |
| Focus corner | ss_n40C_1v40 | Slow-process corner at −40 °C and 1.40 V used for deep-dive path analysis. |

---

HAND-DRAWN GLS AND STA FLOW

![Hand-Drawn GLS and STA Flow](./images/flow_diagram.png)

- VSDBabySoC RTL & Simulation: Simulates the original RTL with the testbench to generate the pre-synthesis waveform.
- Yosys Synthesis: Maps the RTL to Sky130 standard cells (tt_025C_1v80) to produce the gate-level netlist.
- Gate-Level Simulation (GLS): Simulates the synthesized netlist and compares RV_TO_DAC[9:0] and OUT against RTL at 71.73 µs.
- Multi-Corner OpenSTA: Sweeps all 13 PVT corners for both the 10.00 ns reference constraints and 14.00 ns custom constraints, followed by a deep-dive path analysis at ss_n40C_1v40.

---

STEP 1 — PRE-SYNTHESIS & POST-SYNTHESIS GATE-LEVEL SIMULATION

Pre-Synthesis (RTL) vs. Post-Synthesis (GLS) at 71.73 µs

Pre-Synthesis Waveform (71.73 µs):
![Pre-Synth Waveform at 71.73 us](./GTKWave-pre_synth_71.7us.png)

Post-Synthesis Waveform (71.73 µs):
![Post-Synth Waveform at 71.73 us](./GTKWave-post_synth_71.7us.png)

| Signal at 71.73 µs | RTL (Pre-Synth) | Gate-Level (Post-Synth) | Result |
| --- | --- | --- | --- |
| RV_TO_DAC[9:0] | 0x0BE | 0x0BE | Match |
| OUT | Matching waveform | Matching waveform | Match |

Startup and Reset Comparison (0 ns to 3 µs)

RTL Startup:
![Pre-Synth Reset](./pre_synth_reset.png)

Gate-Level Startup:
![Post-Synth Reset](./post_synth_reset.png)

Observation: At the start of simulation (0 ns), RV_TO_DAC[9:0] is in an unknown (xxx) state while reset is active. Once reset settles, both pre-synthesis and post-synthesis waveforms transition identically through 011, 000, 001, 003, etc.

---

STEP 2 — REFERENCE STATIC TIMING ANALYSIS (10.00 ns)

The reference SDC (ref_sta.sdc) defines a 10.00 ns clock on pll/CLK with no clock uncertainty or I/O delays.

![Reference STA Output](./Reference_STA.png)

Focus Corner (ss_n40C_1v40) Reference Results:
- Worst Setup Slack: -23.0861 ns
- Worst Hold Slack: +1.1249 ns
- WNS: -23.0861 ns
- TNS: -18169.6692 ns

---

STEP 3 — HANDWRITTEN PREDICTION

Before running the 14.00 ns STA, setup and hold slacks for ss_n40C_1v40 were calculated by hand from the 10.00 ns reference results:

- Predicted Setup Slack: -23.0861 + 4.00 - 0.35 = -19.4361 ns
- Predicted Hold Slack: 1.1249 - 0.05 = +1.0749 ns

![Step 3 Handwritten Predictions](./images/step3_predictions.png)

---

STEP 4 — CUSTOM STA (14.00 ns) AND COMPARISON GRAPHS

The custom SDC (my_sta_14ns.sdc) updates the clock period to 14.00 ns with 0.35 ns setup uncertainty and 0.05 ns hold uncertainty.

| Check (ss_n40C_1v40) | 10 ns Reference | Handwritten Prediction | OpenSTA Result (14 ns) | Difference |
| --- | ---: | ---: | ---: | ---: |
| Worst Setup Slack (max) | -23.0861 ns | -19.4361 ns | -19.44 ns | ~0.00 ns |
| Worst Hold Slack (min) | +1.1249 ns | +1.0749 ns | +1.07 ns | ~0.00 ns |

Reference vs. Custom STA Across 13 PVT Corners

1. Worst Setup Slack
![Setup Slack Comparison](./graph1_setup_slack.png)

2. Worst Hold Slack
![Hold Slack Comparison](./graph2_hold_slack.png)

3. Worst Negative Slack (WNS)
![WNS Comparison](./graph3_wns.png)

4. Total Negative Slack (TNS)
![TNS Comparison](./graph4_tns.png)

---

STEP 5 — FOCUS CORNER DEEP DIVE (ss_n40C_1v40)

OpenSTA Path Reports

Worst Setup Path (-19.44 ns VIOLATED):
![Worst Setup Path](./worst_setup_path.png)

Worst Hold Path (+1.07 ns MET):
![Worst Hold Path](./worst_hold_path.png)

Hand-Drawn Timing Paths

![Step 5 Hand-Drawn Paths](./images/step5_paths.png)

- Worst Setup Path: Starts at core/_10238_ (dfxtp_1), passes through core/_04576_ (clkinv_1, 0.24 ns), core/_04578_ (nor2_1, 15.27 ns, fanout 132), core/_07128_ (nand3_1, 11.68 ns, fanout 59), core/_07129_ (nand2_1, 3.00 ns), and core/_07131_ (a21oi_1, 0.72 ns), ending at core/_09547_. Data arrival is 32.20 ns vs. required 12.77 ns.
- Worst Hold Path: Direct connection from core/_10359_/Q to core/_10126_/D (dfxtp_1), with data arrival at 0.91 ns vs. required -0.17 ns, meeting hold by +1.07 ns.

---

STEP 6 — THINK AND ANSWER (TNS VS. WNS)

![Step 6 Handwritten Answers](./images/step6_answers.png)

---

CODE AND SCRIPTS

| File | Description |
| --- | --- |
| yosys_fix.ys | Yosys synthesis script targeting tt_025C_1v80 with blackboxed analog macros. |
| ref_sta.sdc | Reference 10.00 ns clock constraint on pll/CLK. |
| my_sta_14ns.sdc | Custom 14.00 ns clock constraint with 0.35 ns setup and 0.05 ns hold uncertainty. |
| ref_sta.tcl | OpenSTA 13-corner sweep script for the 10.00 ns reference run. |
| my_sta_14ns.tcl | OpenSTA 13-corner sweep script for the 14.00 ns custom run. |
| step5_deep_dive.tcl | Generates detailed max and min path reports for ss_n40C_1v40. |
| plot_sta_graphs.py | Plots the 4 comparison graphs across all 13 PVT corners. |

---

CONCLUSION

My hand-calculated predictions for ss_n40C_1v40 (-19.4361 ns setup slack and +1.0749 ns hold slack) matched the actual OpenSTA 14 ns results (-19.44 ns setup and +1.07 ns hold) almost identically. There is no significant difference between prediction and result because the clock period increase (+4.00 ns) and uncertainties (-0.35 ns setup, -0.05 ns hold) apply linearly to the data required time without altering cell or interconnect delays. Across all 13 corners, ff and tt corners met timing at 14 ns, while all five ss corners still exhibited setup violations due to high fanout bottlenecks (such as core/_04578_ with fanout 132).
