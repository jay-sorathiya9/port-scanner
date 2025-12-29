import nmap
import threading
import random
import time
from datetime import datetime
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Input, Button, Static, RadioSet, RadioButton, Log
from textual.containers import Horizontal, Vertical

class NmapTUI(App):
    CSS = """
    Screen {
        background: #0a0a0a;
    }
    #sidebar {
        width: 35%;
        border-right: tall #00ff00;
        padding: 1;
    }
    #main-view {
        width: 65%;
        padding: 1;
    }
    .label {
        color: #00ff00;
        text-style: bold;
        margin-bottom: 1;
    }
    Input {
        background: #1a1a1a;
        color: #00ff00;
        border: solid #00ff00;
    }
    Button {
        width: 100%;
        background: #004400;
        color: #00ff00;
        margin-top: 1;
    }
    Log {
        background: #050505;
        color: #0dff00;
        border: heavy #00ff00;
    }
    RadioButton {
        color: #00ff00;
    }
    """

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Horizontal():
            with Vertical(id="sidebar"):
                yield Static(" [ TARGET_CONFIG ]", classes="label")
                yield Input(placeholder="IP or Hostname...", id="target", value="127.0.0.1")
                
                yield Static("\n [ BREACH_LEVEL ]", classes="label")
                with RadioSet(id="level"):
                    # CHANGED 'selected' to 'value' for compatibility
                    yield RadioButton("Quick (-F)", value=True)
                    yield RadioButton("Service (-sV)")
                    yield RadioButton("Aggressive (-A)")
                
                yield Static("\n [ DATA_LOG ]", classes="label")
                yield Input(placeholder="Filename", value="scan_report", id="filename")
                
                yield Button("INITIATE_SCAN", id="scan_btn")
            
            with Vertical(id="main-view"):
                yield Static(" [ NEURAL_LINK_LOGS ]", classes="label")
                yield Log(id="scan_log", highlight=True)
        yield Footer()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "scan_btn":
            self.run_nmap_scan()

    def run_nmap_scan(self):
        target = self.query_one("#target", Input).value
        filename = self.query_one("#filename", Input).value
        log = self.query_one("#scan_log", Log)
        
        if not target:
            log.write_line("[!] ERROR: TARGET_UNDEFINED")
            return

        self.scanning = True
        self.query_one("#scan_btn").disabled = True
        log.clear()
        log.write_line(f"[{datetime.now().strftime('%H:%M:%S')}] INITIALIZING_BREACH_PROTOCOL...")
        
        # Launching processes
        threading.Thread(target=self.scan_worker, args=(target, filename), daemon=True).start()
        threading.Thread(target=self.matrix_animation, daemon=True).start()

    def matrix_animation(self):
        log = self.query_one("#scan_log", Log)
        while self.scanning:
            hex_data = "".join(random.choice("0123456789ABCDEF") for _ in range(12))
            log.write_line(f"[*] SNIFFING_PACKET_{hex_data}...")
            time.sleep(0.3)

    def scan_worker(self, target, filename):
        log = self.query_one("#scan_log", Log)
        try:
            nm = nmap.PortScanner()
            # Determine flags based on which radio button is active
            level_idx = self.query_one("#level", RadioSet).pressed_index
            flags = ["-F", "-sV", "-A"][level_idx]
            
            log.write_line(f"[*] UPLOADING_QUERY: nmap {flags} {target}")
            nm.scan(hosts=target, arguments=flags)
            
            self.scanning = False
            time.sleep(0.5) # Let animation finish
            
            results_out = ""
            for host in nm.all_hosts():
                res = f"\n[+] NODE_DETECTED: {host}\n"
                log.write_line(res)
                results_out += res
                for proto in nm[host].all_protocols():
                    ports = nm[host][proto].keys()
                    for port in ports:
                        state = nm[host][proto][port]['state']
                        service = nm[host][proto][port].get('name', 'unknown')
                        line = f"    |-- PORT {port}: {state} ({service})"
                        log.write_line(line)
                        results_out += line + "\n"

            with open(f"{filename}.txt", "w") as f:
                f.write(results_out)
            log.write_line(f"\n[+] EXFILTRATION_COMPLETE: {filename}.txt")

        except Exception as e:
            self.scanning = False
            log.write_line(f"[!] KERNEL_PANIC: {str(e)}")
        
        finally:
            self.query_one("#scan_btn").disabled = False

if __name__ == "__main__":
    app = NmapTUI()
    app.run()
