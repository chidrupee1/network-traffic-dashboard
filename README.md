Network Traffic Visualization Dashboard (PCAP → CSV → Streamlit)

->>Overview
This project converts raw network packet captures (PCAP) into an interactive visualization dashboard.  
It helps summarize and explore real network traffic using filters (protocol, time window, IP/ports) and charts.

The goal is to mimic how analysts quickly understand traffic behavior without manually inspecting thousands of packets.

->>Tech Stack
- Wireshark (PCAP capture)
- tshark (extract packet fields into CSV)
- Python
  - pandas (cleaning + feature engineering)
  - plotly (interactive charts)
- Streamlit (dashboard UI)

->>Dataset / Input
Captured 60 seconds of Wi-Fi traffic using Wireshark.

->>Fields extracted using tshark:
- timestamp (epoch)
- source IP, destination IP
- protocol
- TCP/UDP source & destination ports
- frame length

---

->>How to Run

1) Install dependencies
```bash
pip install streamlit pandas plotly
