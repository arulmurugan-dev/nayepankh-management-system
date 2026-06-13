"""
main.py - NayePankh Foundation Management System
A Python desktop application to manage volunteers, beneficiaries, and donations.

Run: python main.py
Requirements: Python 3.x (uses only standard library)
"""

import tkinter as tk
from tkinter import ttk, messagebox
import csv
import time
from datetime import datetime

from database import (
    initialize_db, get_stats,
    add_volunteer, get_volunteers, delete_volunteer,
    add_beneficiary, get_beneficiaries, delete_beneficiary,
    add_donation, get_donations, get_total_donations, delete_donation,
)

# ─── Colour palette ─────────────────────────────────────────────────────────
NAVY    = "#1a237e"
BLUE    = "#1565c0"
PURPLE  = "#6a1b9a"
ORANGE  = "#e65100"
GREEN   = "#2e7d32"
RED     = "#c62828"
BG      = "#f0f4f8"
CARD_BG = "#e8eaf6"

PROGRAMS = [
    "Education Support",
    "Skill Development",
    "Health & Nutrition",
    "Women Empowerment",
    "Other",
]


# ─── Helper widgets ──────────────────────────────────────────────────────────

def styled_button(parent, text, command, color, **kwargs):
    props = dict(bg=color, fg="white", relief="flat",
                 font=("Arial", 9, "bold"), cursor="hand2",
                 padx=10, pady=4)
    props.update(kwargs)          # kwargs can override defaults safely
    return tk.Button(parent, text=text, command=command, **props)


def section_label(parent, text, color=NAVY):
    return tk.Label(parent, text=text, font=("Arial", 10, "bold"),
                    bg=BG, fg=color)


# ─── Main Application ────────────────────────────────────────────────────────

class NayePankhApp:

    def __init__(self, root):
        self.root = root
        self.root.title("NayePankh Foundation — Management System")
        self.root.geometry("1050x680")
        self.root.configure(bg=BG)
        self.root.resizable(True, True)

        initialize_db()
        self._build_header()
        self._build_notebook()

    # ── Header ────────────────────────────────────────────────────────────────

    def _build_header(self):
        hdr = tk.Frame(self.root, bg=NAVY, height=65)
        hdr.pack(fill=tk.X)
        hdr.pack_propagate(False)

        tk.Label(hdr, text="🕊  NayePankh Foundation",
                 font=("Arial", 20, "bold"), fg="white", bg=NAVY
                 ).pack(side=tk.LEFT, padx=20, pady=12)

        tk.Label(hdr, text="Empowering Youth · Building Futures",
                 font=("Arial", 10, "italic"), fg="#bbdefb", bg=NAVY
                 ).pack(side=tk.LEFT, pady=12)

        tk.Label(hdr, text=f"📅  {datetime.now().strftime('%d %b %Y')}",
                 font=("Arial", 10), fg="#bbdefb", bg=NAVY
                 ).pack(side=tk.RIGHT, padx=20)

    # ── Notebook tabs ─────────────────────────────────────────────────────────

    def _build_notebook(self):
        style = ttk.Style()
        style.theme_use("default")
        style.configure("TNotebook",        background=BG, borderwidth=0)
        style.configure("TNotebook.Tab",    padding=[14, 7], font=("Arial", 10, "bold"))
        style.map("TNotebook.Tab",
                  background=[("selected", NAVY), ("!selected", "#d1d9f0")],
                  foreground=[("selected", "white"),  ("!selected", NAVY)])

        nb = ttk.Notebook(self.root)
        nb.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)
        self.notebook = nb

        tabs = {
            "dash": ("📊  Dashboard",    BG),
            "vol":  ("👥  Volunteers",   BG),
            "ben":  ("🎯  Beneficiaries", BG),
            "don":  ("💰  Donations",    BG),
            "rep":  ("📄  Reports",      BG),
        }
        self.frames = {}
        for key, (title, bg) in tabs.items():
            f = tk.Frame(nb, bg=bg)
            nb.add(f, text=title)
            self.frames[key] = f

        self._build_dashboard()
        self._build_volunteer_tab()
        self._build_beneficiary_tab()
        self._build_donation_tab()
        self._build_report_tab()

        nb.bind("<<NotebookTabChanged>>", self._on_tab_change)

    def _on_tab_change(self, _event):
        if self.notebook.index(self.notebook.select()) == 0:
            self._refresh_dashboard()

    # ── Dashboard ─────────────────────────────────────────────────────────────

    def _build_dashboard(self):
        frame = self.frames["dash"]

        tk.Label(frame, text="Dashboard Overview", bg=BG,
                 font=("Arial", 16, "bold"), fg=NAVY).pack(pady=(14, 6))

        # Stat cards
        cards_row = tk.Frame(frame, bg=BG)
        cards_row.pack(fill=tk.X, padx=20, pady=6)

        card_defs = [
            ("total_volunteers",    "👥  Total Volunteers",  BLUE),
            ("active_volunteers",   "✅  Active Volunteers", GREEN),
            ("total_beneficiaries", "🎯  Beneficiaries",     PURPLE),
            ("total_donations",     "💰  Total Donations",   ORANGE),
        ]
        self._stat_labels = {}

        for i, (key, label, color) in enumerate(card_defs):
            card = tk.Frame(cards_row, bg=color, relief="raised", bd=1)
            card.grid(row=0, column=i, padx=8, pady=4, sticky="ew")
            cards_row.columnconfigure(i, weight=1)
            tk.Label(card, text=label, font=("Arial", 9, "bold"),
                     fg="white", bg=color).pack(pady=(10, 2), padx=10)
            val = tk.Label(card, text="—", font=("Arial", 22, "bold"),
                           fg="white", bg=color)
            val.pack(pady=(0, 10))
            self._stat_labels[key] = val

        # Recent activity
        act = tk.Frame(frame, bg=BG)
        act.pack(fill=tk.BOTH, expand=True, padx=20, pady=8)
        act.columnconfigure(0, weight=1)
        act.columnconfigure(1, weight=1)

        for col, title, attr in [
            (0, "🕐  Recent Volunteers", "_dash_vol_text"),
            (1, "🕐  Recent Donations",  "_dash_don_text"),
        ]:
            lf = tk.LabelFrame(act, text=title, font=("Arial", 9, "bold"),
                               bg=BG, fg=NAVY, bd=1)
            lf.grid(row=0, column=col, padx=8, sticky="nsew")
            txt = tk.Text(lf, height=9, state="disabled",
                          font=("Courier", 10), bg=CARD_BG, bd=0)
            txt.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)
            setattr(self, attr, txt)

        self._refresh_dashboard()

    def _refresh_dashboard(self):
        s = get_stats()
        self._stat_labels["total_volunteers"].config(text=str(s["total_volunteers"]))
        self._stat_labels["active_volunteers"].config(text=str(s["active_volunteers"]))
        self._stat_labels["total_beneficiaries"].config(text=str(s["total_beneficiaries"]))
        self._stat_labels["total_donations"].config(text=f"₹{s['total_donations']:,.0f}")

        def _fill(widget, lines):
            widget.config(state="normal")
            widget.delete("1.0", tk.END)
            widget.insert(tk.END, lines if lines else "No records yet.")
            widget.config(state="disabled")

        vol_lines = "\n".join(
            f"• {r['name']}  ({r['join_date']})" for r in s["recent_volunteers"]
        )
        don_lines = "\n".join(
            f"• {r['donor_name']}  ₹{r['amount']:,.0f}  ({r['date']})"
            for r in s["recent_donations"]
        )
        _fill(self._dash_vol_text, vol_lines)
        _fill(self._dash_don_text, don_lines)

    # ── Volunteers ────────────────────────────────────────────────────────────

    def _build_volunteer_tab(self):
        frame = self.frames["vol"]

        # ── Add form
        lf = tk.LabelFrame(frame, text="  ➕  Add New Volunteer",
                           font=("Arial", 9, "bold"), bg=BG, fg=BLUE, bd=1)
        lf.pack(fill=tk.X, padx=15, pady=(12, 6))

        field_defs = [
            ("Name *",  "v_name"),
            ("Email",   "v_email"),
            ("Phone",   "v_phone"),
            ("Skills",  "v_skills"),
        ]
        self._vol_entries = {}

        for i, (lbl, key) in enumerate(field_defs):
            tk.Label(lf, text=lbl, font=("Arial", 9), bg=BG
                     ).grid(row=0, column=i * 2, padx=(10, 2), pady=10, sticky="e")
            e = ttk.Entry(lf, width=17)
            e.grid(row=0, column=i * 2 + 1, padx=(0, 6), pady=10)
            self._vol_entries[key] = e

        styled_button(lf, "Add Volunteer", self._add_volunteer, BLUE
                      ).grid(row=0, column=8, padx=10)

        # ── Search / filter bar
        bar = tk.Frame(frame, bg=BG)
        bar.pack(fill=tk.X, padx=15, pady=4)

        tk.Label(bar, text="🔍", bg=BG).pack(side=tk.LEFT)
        self._vol_search = ttk.Entry(bar, width=26)
        self._vol_search.pack(side=tk.LEFT, padx=4)
        self._vol_search.bind("<KeyRelease>", lambda _: self._load_volunteers())

        tk.Label(bar, text="Status:", bg=BG, font=("Arial", 9)).pack(side=tk.LEFT, padx=(14, 2))
        self._vol_status = ttk.Combobox(bar, values=["All", "Active", "Inactive"],
                                        width=10, state="readonly")
        self._vol_status.set("All")
        self._vol_status.bind("<<ComboboxSelected>>", lambda _: self._load_volunteers())
        self._vol_status.pack(side=tk.LEFT)

        styled_button(bar, "🗑  Delete Selected", self._delete_volunteer, RED
                      ).pack(side=tk.RIGHT, padx=4)

        # ── Treeview
        self._vol_tree = self._make_tree(
            frame,
            ("ID", "Name", "Email", "Phone", "Skills", "Join Date", "Status"),
            (40, 130, 155, 100, 145, 95, 80),
        )
        self._load_volunteers()

    def _add_volunteer(self):
        name = self._vol_entries["v_name"].get().strip()
        if not name:
            messagebox.showwarning("Required", "Name is required.", parent=self.root)
            return
        ok, msg = add_volunteer(
            name,
            self._vol_entries["v_email"].get().strip(),
            self._vol_entries["v_phone"].get().strip(),
            self._vol_entries["v_skills"].get().strip(),
        )
        if ok:
            messagebox.showinfo("Added", msg, parent=self.root)
            for e in self._vol_entries.values():
                e.delete(0, tk.END)
            self._load_volunteers()
        else:
            messagebox.showerror("Error", msg, parent=self.root)

    def _load_volunteers(self):
        search = self._vol_search.get()
        status = self._vol_status.get()
        self._clear_tree(self._vol_tree)
        for r in get_volunteers(search, status):
            tag = "active" if r["status"] == "Active" else "inactive"
            self._vol_tree.insert("", tk.END, tags=(tag,), values=(
                r["id"], r["name"], r["email"], r["phone"],
                r["skills"], r["join_date"], r["status"],
            ))
        self._vol_tree.tag_configure("active",   background="#e8f5e9")
        self._vol_tree.tag_configure("inactive", background="#ffebee")

    def _delete_volunteer(self):
        self._delete_selected(self._vol_tree, delete_volunteer, self._load_volunteers)

    # ── Beneficiaries ─────────────────────────────────────────────────────────

    def _build_beneficiary_tab(self):
        frame = self.frames["ben"]

        lf = tk.LabelFrame(frame, text="  ➕  Add Beneficiary",
                           font=("Arial", 9, "bold"), bg=BG, fg=PURPLE, bd=1)
        lf.pack(fill=tk.X, padx=15, pady=(12, 6))

        field_defs = [("Name *", "b_name"), ("Age", "b_age"), ("Location", "b_loc")]
        self._ben_entries = {}

        for i, (lbl, key) in enumerate(field_defs):
            tk.Label(lf, text=lbl, font=("Arial", 9), bg=BG
                     ).grid(row=0, column=i * 2, padx=(10, 2), pady=10, sticky="e")
            e = ttk.Entry(lf, width=17)
            e.grid(row=0, column=i * 2 + 1, padx=(0, 6), pady=10)
            self._ben_entries[key] = e

        tk.Label(lf, text="Program", font=("Arial", 9), bg=BG
                 ).grid(row=0, column=6, padx=(10, 2), sticky="e")
        self._ben_prog = ttk.Combobox(lf, values=PROGRAMS, width=18, state="readonly")
        self._ben_prog.set(PROGRAMS[0])
        self._ben_prog.grid(row=0, column=7, padx=(0, 6))

        styled_button(lf, "Add Beneficiary", self._add_beneficiary, PURPLE
                      ).grid(row=0, column=8, padx=10)

        bar = tk.Frame(frame, bg=BG)
        bar.pack(fill=tk.X, padx=15, pady=4)

        tk.Label(bar, text="🔍", bg=BG).pack(side=tk.LEFT)
        self._ben_search = ttk.Entry(bar, width=26)
        self._ben_search.pack(side=tk.LEFT, padx=4)
        self._ben_search.bind("<KeyRelease>", lambda _: self._load_beneficiaries())

        tk.Label(bar, text="Program:", bg=BG, font=("Arial", 9)).pack(side=tk.LEFT, padx=(14, 2))
        self._ben_prog_filter = ttk.Combobox(bar, values=["All"] + PROGRAMS,
                                              width=18, state="readonly")
        self._ben_prog_filter.set("All")
        self._ben_prog_filter.bind("<<ComboboxSelected>>", lambda _: self._load_beneficiaries())
        self._ben_prog_filter.pack(side=tk.LEFT)

        styled_button(bar, "🗑  Delete Selected", self._delete_beneficiary, RED
                      ).pack(side=tk.RIGHT, padx=4)

        self._ben_tree = self._make_tree(
            frame,
            ("ID", "Name", "Age", "Location", "Program", "Join Date"),
            (40, 150, 55, 145, 180, 95),
        )
        self._load_beneficiaries()

    def _add_beneficiary(self):
        name = self._ben_entries["b_name"].get().strip()
        if not name:
            messagebox.showwarning("Required", "Name is required.", parent=self.root)
            return
        age_str = self._ben_entries["b_age"].get().strip()
        try:
            age = int(age_str) if age_str else None
        except ValueError:
            messagebox.showwarning("Input Error", "Age must be a whole number.", parent=self.root)
            return
        ok, msg = add_beneficiary(
            name, age,
            self._ben_entries["b_loc"].get().strip(),
            self._ben_prog.get(),
        )
        messagebox.showinfo("Added", msg, parent=self.root)
        for e in self._ben_entries.values():
            e.delete(0, tk.END)
        self._load_beneficiaries()

    def _load_beneficiaries(self):
        search = self._ben_search.get()
        prog   = self._ben_prog_filter.get()
        self._clear_tree(self._ben_tree)
        for r in get_beneficiaries(search, prog):
            self._ben_tree.insert("", tk.END, values=(
                r["id"], r["name"], r["age"],
                r["location"], r["program"], r["join_date"],
            ))

    def _delete_beneficiary(self):
        self._delete_selected(self._ben_tree, delete_beneficiary, self._load_beneficiaries)

    # ── Donations ─────────────────────────────────────────────────────────────

    def _build_donation_tab(self):
        frame = self.frames["don"]

        lf = tk.LabelFrame(frame, text="  💾  Record Donation",
                           font=("Arial", 9, "bold"), bg=BG, fg=ORANGE, bd=1)
        lf.pack(fill=tk.X, padx=15, pady=(12, 6))

        field_defs = [
            ("Donor Name *", "d_name"),
            ("Amount ₹ *",   "d_amount"),
            ("Purpose",      "d_purpose"),
            ("Receipt No.",  "d_receipt"),
        ]
        self._don_entries = {}

        for i, (lbl, key) in enumerate(field_defs):
            tk.Label(lf, text=lbl, font=("Arial", 9), bg=BG
                     ).grid(row=0, column=i * 2, padx=(10, 2), pady=10, sticky="e")
            e = ttk.Entry(lf, width=17)
            e.grid(row=0, column=i * 2 + 1, padx=(0, 6), pady=10)
            self._don_entries[key] = e

        styled_button(lf, "Record Donation", self._add_donation, ORANGE
                      ).grid(row=0, column=8, padx=10)

        bar = tk.Frame(frame, bg=BG)
        bar.pack(fill=tk.X, padx=15, pady=4)

        tk.Label(bar, text="🔍", bg=BG).pack(side=tk.LEFT)
        self._don_search = ttk.Entry(bar, width=26)
        self._don_search.pack(side=tk.LEFT, padx=4)
        self._don_search.bind("<KeyRelease>", lambda _: self._load_donations())

        styled_button(bar, "🗑  Delete Selected", self._delete_donation, RED
                      ).pack(side=tk.RIGHT, padx=4)

        self._total_lbl = tk.Label(bar, text="Total: ₹0", bg=BG,
                                   font=("Arial", 11, "bold"), fg=ORANGE)
        self._total_lbl.pack(side=tk.RIGHT, padx=14)

        self._don_tree = self._make_tree(
            frame,
            ("ID", "Donor Name", "Amount (₹)", "Date", "Purpose", "Receipt No."),
            (40, 155, 100, 95, 200, 130),
        )
        self._load_donations()

    def _add_donation(self):
        name   = self._don_entries["d_name"].get().strip()
        amount = self._don_entries["d_amount"].get().strip()
        if not name or not amount:
            messagebox.showwarning("Required", "Donor name and amount are required.", parent=self.root)
            return
        try:
            amount = float(amount)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Input Error", "Amount must be a positive number.", parent=self.root)
            return

        receipt = self._don_entries["d_receipt"].get().strip()
        if not receipt:
            receipt = f"NP-{int(time.time())}"   # auto-generate

        ok, msg = add_donation(
            name, amount,
            self._don_entries["d_purpose"].get().strip(),
            receipt,
        )
        if ok:
            messagebox.showinfo("Recorded", msg, parent=self.root)
            for e in self._don_entries.values():
                e.delete(0, tk.END)
            self._load_donations()
        else:
            messagebox.showerror("Error", msg, parent=self.root)

    def _load_donations(self):
        search = self._don_search.get()
        self._clear_tree(self._don_tree)
        for r in get_donations(search):
            self._don_tree.insert("", tk.END, values=(
                r["id"], r["donor_name"], f"{r['amount']:,.2f}",
                r["date"], r["purpose"], r["receipt_no"],
            ))
        self._total_lbl.config(text=f"Total: ₹{get_total_donations():,.2f}")

    def _delete_donation(self):
        self._delete_selected(self._don_tree, delete_donation, self._load_donations)

    # ── Reports ───────────────────────────────────────────────────────────────

    def _build_report_tab(self):
        frame = self.frames["rep"]

        tk.Label(frame, text="Export Reports to CSV",
                 font=("Arial", 15, "bold"), bg=BG, fg=NAVY).pack(pady=(20, 6))
        tk.Label(frame,
                 text="Reports are saved in the same folder as main.py",
                 font=("Arial", 9, "italic"), bg=BG, fg="#555").pack(pady=(0, 12))

        btn_frame = tk.Frame(frame, bg=BG)
        btn_frame.pack(pady=6)

        exports = [
            ("📋  Export Volunteers",    self._export_volunteers,    BLUE),
            ("🎯  Export Beneficiaries", self._export_beneficiaries, PURPLE),
            ("💰  Export Donations",     self._export_donations,     ORANGE),
            ("📊  Export Full Summary",  self._export_summary,       GREEN),
        ]
        for i, (lbl, cmd, color) in enumerate(exports):
            styled_button(btn_frame, lbl, cmd, color, width=24, padx=0, pady=10
                          ).grid(row=i // 2, column=i % 2, padx=18, pady=10)

        lf = tk.LabelFrame(frame, text="  Export Log", font=("Arial", 9, "bold"),
                           bg=BG, fg=NAVY, bd=1)
        lf.pack(fill=tk.BOTH, expand=True, padx=20, pady=12)

        self._log = tk.Text(lf, height=8, state="disabled",
                            font=("Courier", 10), bg=CARD_BG, bd=0)
        self._log.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

    def _log_msg(self, msg):
        self._log.config(state="normal")
        ts = datetime.now().strftime("%H:%M:%S")
        self._log.insert(tk.END, f"[{ts}] ✅ {msg}\n")
        self._log.config(state="disabled")
        self._log.see(tk.END)

    def _export_volunteers(self):
        rows = get_volunteers()
        path = "volunteers_report.csv"
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["ID", "Name", "Email", "Phone", "Skills", "Join Date", "Status"])
            for r in rows:
                w.writerow([r["id"], r["name"], r["email"], r["phone"],
                            r["skills"], r["join_date"], r["status"]])
        self._log_msg(f"Volunteers → {path}  ({len(rows)} records)")
        messagebox.showinfo("Exported", f"Saved as '{path}'", parent=self.root)

    def _export_beneficiaries(self):
        rows = get_beneficiaries()
        path = "beneficiaries_report.csv"
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["ID", "Name", "Age", "Location", "Program", "Join Date"])
            for r in rows:
                w.writerow([r["id"], r["name"], r["age"],
                            r["location"], r["program"], r["join_date"]])
        self._log_msg(f"Beneficiaries → {path}  ({len(rows)} records)")
        messagebox.showinfo("Exported", f"Saved as '{path}'", parent=self.root)

    def _export_donations(self):
        rows = get_donations()
        path = "donations_report.csv"
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["ID", "Donor Name", "Amount (₹)", "Date", "Purpose", "Receipt No."])
            for r in rows:
                w.writerow([r["id"], r["donor_name"], r["amount"],
                            r["date"], r["purpose"], r["receipt_no"]])
        self._log_msg(f"Donations → {path}  ({len(rows)} records)")
        messagebox.showinfo("Exported", f"Saved as '{path}'", parent=self.root)

    def _export_summary(self):
        s    = get_stats()
        path = "summary_report.csv"
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["NayePankh Foundation — Summary Report"])
            w.writerow(["Generated on", datetime.now().strftime("%d %b %Y  %H:%M")])
            w.writerow([])
            w.writerow(["Metric", "Value"])
            w.writerow(["Total Volunteers",    s["total_volunteers"]])
            w.writerow(["Active Volunteers",   s["active_volunteers"]])
            w.writerow(["Total Beneficiaries", s["total_beneficiaries"]])
            w.writerow(["Total Donations (₹)", f"{s['total_donations']:,.2f}"])
        self._log_msg(f"Summary → {path}")
        messagebox.showinfo("Exported", f"Summary saved as '{path}'", parent=self.root)

    # ── Shared helpers ────────────────────────────────────────────────────────

    def _make_tree(self, parent, columns, widths):
        """Create a Treeview with a vertical scrollbar and return it."""
        container = tk.Frame(parent)
        container.pack(fill=tk.BOTH, expand=True, padx=15, pady=6)

        tree = ttk.Treeview(container, columns=columns, show="headings")
        for col, w in zip(columns, widths):
            tree.heading(col, text=col)
            tree.column(col, width=w, anchor="center", minwidth=30)

        sb = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        return tree

    @staticmethod
    def _clear_tree(tree):
        for child in tree.get_children():
            tree.delete(child)

    def _delete_selected(self, tree, db_fn, reload_fn):
        """Generic delete: prompt, call db_fn(id), reload."""
        sel = tree.selection()
        if not sel:
            messagebox.showwarning("Nothing selected",
                                   "Please select a row first.", parent=self.root)
            return
        if messagebox.askyesno("Confirm Delete",
                               "Are you sure you want to delete the selected record?",
                               parent=self.root):
            row_id = tree.item(sel[0])["values"][0]
            db_fn(row_id)
            reload_fn()


# ─── Entry point ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    root = tk.Tk()
    app  = NayePankhApp(root)
    root.mainloop()
