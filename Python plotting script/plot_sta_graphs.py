import re
import matplotlib.pyplot as plt

def parse_results(filename):
    corners, setup, hold, wns, tns = [], [], [], [], []
    with open(filename) as f:
        for line in f:
            m = re.match(r'^(\S+)\s*\|\s*([-\d.]+)\s*\|\s*([-\d.]+)\s*\|\s*([-\d.]+)\s*\|\s*([-\d.]+)', line)
            if m:
                corners.append(m.group(1))
                setup.append(float(m.group(2)))
                hold.append(float(m.group(3)))
                wns.append(float(m.group(4)))
                tns.append(float(m.group(5)))
    return corners, setup, hold, wns, tns

c1, s1, h1, w1, t1 = parse_results("ref_sta_results.txt")
c2, s2, h2, w2, t2 = parse_results("my_sta_14ns_results.txt")

metrics = [
    ("graph1_setup_slack.png", "Setup Slack Comparison (13 Corners)", "Worst Setup Slack (ns)", s1, s2),
    ("graph2_hold_slack.png", "Hold Slack Comparison (13 Corners)", "Worst Hold Slack (ns)", h1, h2),
    ("graph3_wns.png", "WNS Comparison (13 Corners)", "WNS (ns)", w1, w2),
    ("graph4_tns.png", "TNS Comparison (13 Corners)", "TNS (ns)", t1, t2),
]

for fname, title, ylabel, y1, y2 in metrics:
    plt.figure(figsize=(10, 5))
    plt.plot(c1, y1, marker='o', label='Ref (10 ns)')
    plt.plot(c2, y2, marker='s', label='My STA (14 ns)')
    plt.axhline(0, color='gray', linestyle='--', linewidth=0.8)
    plt.title(title)
    plt.xlabel("PVT Corner")
    plt.ylabel(ylabel)
    plt.xticks(rotation=45, ha='right')
    plt.grid(True, linestyle=':', alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.savefig(fname, dpi=150)
    plt.close()
