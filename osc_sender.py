import os
import sys
import customtkinter as ctk
from pythonosc import udp_client

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

# --- Theme ---
BG = "#0a0a0a"
CARD = "#141414"
CARD_BORDER = "#222222"
ENTRY_BG = "#1c1c1c"
ENTRY_BORDER = "#2a2a2a"
TEXT = "#ffffff"
TEXT_DIM = "#777777"
ACCENT = "#ffffff"
SUCCESS = "#4ade80"
ERROR = "#f87171"

LOG_MAX = 200

FONT = "Segoe UI"


class OSCSender(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("OSC Simulator")
        self.configure(fg_color=BG)
        self.resizable(False, False)
        self.geometry("480x620")

        # Set window icon
        icon_path = os.path.join(
            getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__))),
            "osc_icon.ico"
        )
        if os.path.exists(icon_path):
            self.iconbitmap(icon_path)
            self.after(200, lambda: self.iconbitmap(icon_path))

        # ---- Header ----
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(24, 0))

        ctk.CTkLabel(header, text="OSC Simulator", font=(FONT, 22, "bold"),
                     text_color=TEXT).pack(anchor="w")
        ctk.CTkLabel(header, text="Send Open Sound Control messages",
                     font=(FONT, 12), text_color=TEXT_DIM).pack(anchor="w", pady=(2, 0))

        # ---- Connection card ----
        conn_card = ctk.CTkFrame(self, fg_color=CARD, corner_radius=12,
                                 border_width=1, border_color=CARD_BORDER)
        conn_card.pack(fill="x", padx=24, pady=(16, 0))

        ctk.CTkLabel(conn_card, text="CONNECTION", font=(FONT, 10, "bold"),
                     text_color=TEXT_DIM).grid(row=0, column=0, columnspan=4,
                                               sticky="w", padx=16, pady=(12, 8))

        ctk.CTkLabel(conn_card, text="Target IP", font=(FONT, 12),
                     text_color=TEXT).grid(row=1, column=0, sticky="w", padx=(16, 8), pady=(0, 12))
        self.ip_entry = ctk.CTkEntry(conn_card, width=200, height=36, font=(FONT, 12),
                                     fg_color=ENTRY_BG, border_color=ENTRY_BORDER,
                                     text_color=TEXT, corner_radius=8)
        self.ip_entry.insert(0, "127.0.0.1")
        self.ip_entry.grid(row=1, column=1, sticky="ew", padx=(0, 16), pady=(0, 12))

        ctk.CTkLabel(conn_card, text="Port", font=(FONT, 12),
                     text_color=TEXT).grid(row=1, column=2, sticky="w", padx=(0, 8), pady=(0, 12))
        self.port_entry = ctk.CTkEntry(conn_card, width=80, height=36, font=(FONT, 12),
                                       fg_color=ENTRY_BG, border_color=ENTRY_BORDER,
                                       text_color=TEXT, corner_radius=8)
        self.port_entry.insert(0, "8000")
        self.port_entry.grid(row=1, column=3, sticky="ew", padx=(0, 16), pady=(0, 12))

        conn_card.columnconfigure(1, weight=1)

        # ---- Message card ----
        msg_card = ctk.CTkFrame(self, fg_color=CARD, corner_radius=12,
                                border_width=1, border_color=CARD_BORDER)
        msg_card.pack(fill="x", padx=24, pady=(12, 0))

        ctk.CTkLabel(msg_card, text="MESSAGE", font=(FONT, 10, "bold"),
                     text_color=TEXT_DIM).grid(row=0, column=0, columnspan=2,
                                               sticky="w", padx=16, pady=(12, 8))

        ctk.CTkLabel(msg_card, text="OSC Address", font=(FONT, 12),
                     text_color=TEXT).grid(row=1, column=0, sticky="w", padx=(16, 8), pady=(0, 8))
        self.address_entry = ctk.CTkEntry(msg_card, height=36, font=(FONT, 12),
                                          fg_color=ENTRY_BG, border_color=ENTRY_BORDER,
                                          text_color=TEXT, corner_radius=8)
        self.address_entry.insert(0, "/example")
        self.address_entry.grid(row=1, column=1, sticky="ew", padx=(0, 16), pady=(0, 8))

        ctk.CTkLabel(msg_card, text="Type", font=(FONT, 12),
                     text_color=TEXT).grid(row=2, column=0, sticky="w", padx=(16, 8), pady=(0, 8))
        self.type_var = ctk.StringVar(value="String")
        self.type_menu = ctk.CTkOptionMenu(
            msg_card, variable=self.type_var,
            values=["String", "Integer", "Float", "Boolean (True)", "Boolean (False)", "Bang (no value)"],
            height=36, font=(FONT, 12), dropdown_font=(FONT, 12),
            fg_color=ENTRY_BG, button_color=ENTRY_BORDER, button_hover_color="#333333",
            dropdown_fg_color=CARD, dropdown_hover_color="#222222",
            text_color=TEXT, dropdown_text_color=TEXT, corner_radius=8,
            command=self._on_type_change)
        self.type_menu.grid(row=2, column=1, sticky="ew", padx=(0, 16), pady=(0, 8))

        ctk.CTkLabel(msg_card, text="Value", font=(FONT, 12),
                     text_color=TEXT).grid(row=3, column=0, sticky="w", padx=(16, 8), pady=(0, 12))
        self.value_entry = ctk.CTkEntry(msg_card, height=36, font=(FONT, 12),
                                        fg_color=ENTRY_BG, border_color=ENTRY_BORDER,
                                        text_color=TEXT, corner_radius=8)
        self.value_entry.grid(row=3, column=1, sticky="ew", padx=(0, 16), pady=(0, 12))

        msg_card.columnconfigure(1, weight=1)

        # ---- Send button ----
        self.send_btn = ctk.CTkButton(
            self, text="Send Message", height=44, font=(FONT, 14, "bold"),
            fg_color=ACCENT, hover_color="#cccccc", text_color="#000000",
            corner_radius=10, command=self.send_message)
        self.send_btn.pack(fill="x", padx=24, pady=(16, 0))

        # ---- Log area ----
        log_card = ctk.CTkFrame(self, fg_color=CARD, corner_radius=12,
                                border_width=1, border_color=CARD_BORDER)
        log_card.pack(fill="both", expand=True, padx=24, pady=(12, 0))

        log_header = ctk.CTkFrame(log_card, fg_color="transparent")
        log_header.pack(fill="x", padx=16, pady=(12, 4))
        ctk.CTkLabel(log_header, text="LOG", font=(FONT, 10, "bold"),
                     text_color=TEXT_DIM).pack(side="left")
        ctk.CTkButton(log_header, text="Clear", width=60, height=26,
                      font=(FONT, 11), fg_color="transparent", hover_color="#222222",
                      text_color=TEXT_DIM, border_width=1, border_color=ENTRY_BORDER,
                      corner_radius=6, command=self.clear_log).pack(side="right")

        self.log_text = ctk.CTkTextbox(
            log_card, height=120, font=("Consolas", 11),
            fg_color=ENTRY_BG, text_color=TEXT_DIM, corner_radius=8,
            border_width=0, wrap="word", state="disabled")
        self.log_text.pack(fill="both", expand=True, padx=12, pady=(4, 12))
        self.log_text.tag_config("success", foreground=SUCCESS)
        self.log_text.tag_config("error", foreground=ERROR)
        self.log_text.tag_config("info", foreground=TEXT_DIM)

        # ---- Status bar ----
        self.status_var = ctk.StringVar(value="Ready")
        status_bar = ctk.CTkLabel(self, textvariable=self.status_var, font=(FONT, 10),
                                  text_color=TEXT_DIM, fg_color="#0f0f0f", height=28,
                                  anchor="w", padx=24)
        status_bar.pack(fill="x", side="bottom")

        # Keyboard shortcut
        self.bind("<Return>", lambda e: self.send_message())

        self._log("OSC Simulator started. Ready to send messages.", "info")

    def _on_type_change(self, selected):
        if selected in ("Boolean (True)", "Boolean (False)", "Bang (no value)"):
            self.value_entry.delete(0, "end")
            self.value_entry.configure(state="disabled")
        else:
            self.value_entry.configure(state="normal")

    def _log(self, message, tag="info"):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", message + "\n", tag)
        lines = int(self.log_text.index("end-1c").split(".")[0])
        if lines > LOG_MAX:
            self.log_text.delete("1.0", f"{lines - LOG_MAX}.0")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def clear_log(self):
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")

    def send_message(self):
        ip = self.ip_entry.get().strip()
        port_str = self.port_entry.get().strip()
        address = self.address_entry.get().strip()
        msg_type = self.type_var.get()
        value = self.value_entry.get().strip()

        if not ip or not port_str or not address:
            self._log("ERROR: IP, Port, and OSC Address are required.", "error")
            return

        if not address.startswith("/"):
            self._log("ERROR: OSC Address must start with '/'.", "error")
            return

        try:
            port = int(port_str)
        except ValueError:
            self._log("ERROR: Port must be a number.", "error")
            return

        try:
            client = udp_client.SimpleUDPClient(ip, port)
        except Exception as e:
            self._log(f"ERROR: Failed to create client - {e}", "error")
            return

        try:
            if msg_type == "Integer":
                client.send_message(address, int(value))
                display_val = value
            elif msg_type == "Float":
                client.send_message(address, float(value))
                display_val = value
            elif msg_type == "String":
                client.send_message(address, value)
                display_val = f'"{value}"'
            elif msg_type == "Boolean (True)":
                client.send_message(address, True)
                display_val = "True"
            elif msg_type == "Boolean (False)":
                client.send_message(address, False)
                display_val = "False"
            elif msg_type == "Bang (no value)":
                client.send_message(address, [])
                display_val = "(bang)"

            self._log(f"SENT  {address}  {display_val}  ->  {ip}:{port}", "success")
            self.status_var.set(f"Sent {msg_type} to {address}")
        except ValueError:
            self._log(f"ERROR: Cannot convert '{value}' to {msg_type}.", "error")
        except Exception as e:
            self._log(f"ERROR: Send failed - {e}", "error")


if __name__ == "__main__":
    app = OSCSender()
    app.mainloop()
