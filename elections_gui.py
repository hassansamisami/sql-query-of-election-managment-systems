import pyodbc
import tkinter as tk
from tkinter import ttk, messagebox


class ModernElectionApp:
    """Modern Desktop GUI for the National & Provincial Elections Management System (17 Entities)."""

    BG_MAIN = "#f3f5f8"
    BG_CARD = "#ffffff"
    BG_HEADER = "#172531"
    BG_PILL_BAR = "#e9edf2"
    BG_TAB_ACTIVE = "#1b2836"
    BG_TAB_INACTIVE = "#e9edf2"
    BG_ROW_ALT = "#f9fafb"
    BG_ROW_SELECT = "#e0f2fe"

    BTN_GREEN = "#2bb673"
    BTN_GREEN_HOVER = "#239d62"
    BTN_BLUE = "#2563eb"
    BTN_BLUE_HOVER = "#1d4ed8"
    BTN_TEAL = "#21839c"
    BTN_TEAL_HOVER = "#19697e"

    TEXT_DARK = "#1e293b"
    TEXT_MUTED = "#64748b"
    BORDER_LIGHT = "#dce3ec"
    ACCENT_GOLD = "#d4af37"

    ENTITIES = [
        ("1. Province", "province", "province_id"),
        ("2. District", "district", "district_id"),
        ("3. Election", "election", "election_id"),
        ("4. Assembly", "assembly", "assembly_id"),
        ("5. Constituency", "constituency", "constituency_id"),
        ("6. Polling Station", "polling_station", "station_id"),
        ("7. Person (Superclass)", "person", "person_id"),
        ("8. Voter", "voter", "person_id"),
        ("9. Candidate", "candidate", "person_id"),
        ("10. Polling Staff", "polling_staff", "person_id"),
        ("11. Party", "party", "party_id"),
        ("12. Nomination", "nomination", "nomination_id"),
        ("13. Staff Assignment", "staff_assignment", "assignment_id"),
        ("14. Vote Record", "vote_record", "election_id, voter_id"),
        ("15. Polling Result", "polling_result", "result_id"),
        ("16. Constituency Result", "constituency_result", "nomination_id"),
        ("17. Audit Log", "audit_log", "log_id DESC"),
    ]

    def __init__(self, root):
        self.root = root
        self.root.title("National & Provincial Elections Management System")
        self.root.geometry("1360x860")
        self.root.minsize(1140, 740)
        self.root.configure(bg=self.BG_MAIN)

        self.conn = None
        self.active_tab_key = "entities"
        self.tab_buttons = {}
        self.tab_frames = {}
        self.entity_buttons = {}
        self.selected_entity = self.ENTITIES[0]

        self._configure_ttk_styles()
        self._build_top_header()
        self._build_connection_bar()
        self._build_navigation_pills()
        self._build_content_area()

    def _configure_ttk_styles(self):
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        style.configure(
            "Modern.Treeview",
            background=self.BG_CARD,
            foreground=self.TEXT_DARK,
            fieldbackground=self.BG_CARD,
            rowheight=34,
            font=("Segoe UI", 10),
            borderwidth=0,
            relief="flat",
        )
        style.configure(
            "Modern.Treeview.Heading",
            background="#f8fafc",
            foreground="#334155",
            font=("Segoe UI", 10, "bold"),
            padding=(12, 9),
            borderwidth=0,
            relief="flat",
        )
        style.map(
            "Modern.Treeview",
            background=[("selected", self.BG_ROW_SELECT)],
            foreground=[("selected", "#0f172a")],
        )
        style.map(
            "Modern.Treeview.Heading",
            background=[("active", "#eef2f6")],
        )
        style.configure(
            "Modern.TCombobox",
            padding=6,
            font=("Segoe UI", 10),
            fieldbackground="#ffffff",
            background="#ffffff",
        )

    def _build_top_header(self):
        header = tk.Frame(self.root, bg=self.BG_HEADER, height=66, padx=24)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        emblem = tk.Canvas(header, width=38, height=38, bg=self.BG_HEADER, highlightthickness=0)
        emblem.pack(side=tk.LEFT, pady=14)
        emblem.create_oval(2, 2, 36, 36, fill="#243849", outline=self.ACCENT_GOLD, width=2)
        emblem.create_text(19, 19, text="★", fill=self.ACCENT_GOLD, font=("Segoe UI", 14, "bold"))

        tk.Label(
            header,
            text="NATIONAL & PROVINCIAL ELECTIONS MANAGEMENT SYSTEM",
            bg=self.BG_HEADER,
            fg="#ffffff",
            font=("Segoe UI", 14, "bold"),
        ).pack(side=tk.LEFT, padx=(12, 0))

        self.status_badge = tk.Label(
            header,
            text="●  Disconnected",
            bg="#dc2626",
            fg="#ffffff",
            font=("Segoe UI", 9, "bold"),
            padx=14,
            pady=5,
        )
        self.status_badge.pack(side=tk.RIGHT, pady=18)

    def _build_connection_bar(self):
        bar_wrapper = tk.Frame(self.root, bg="#ffffff", highlightbackground=self.BORDER_LIGHT, highlightthickness=1)
        bar_wrapper.pack(fill=tk.X)

        bar = tk.Frame(bar_wrapper, bg="#ffffff", padx=24, pady=12)
        bar.pack(fill=tk.X)

        self._make_label(bar, "SQL Server:").pack(side=tk.LEFT, padx=(0, 6))
        self.server_var = tk.StringVar(value="localhost\\SQLEXPRESS")
        self._make_entry(bar, self.server_var, width=22).pack(side=tk.LEFT, padx=(0, 14))

        self._make_label(bar, "Database:").pack(side=tk.LEFT, padx=(0, 6))
        self.db_var = tk.StringVar(value="elections_management")
        self._make_entry(bar, self.db_var, width=21).pack(side=tk.LEFT, padx=(0, 14))

        self.use_sql_auth_var = tk.BooleanVar(value=False)
        tk.Checkbutton(
            bar,
            text="SQL Auth",
            variable=self.use_sql_auth_var,
            command=self._toggle_auth_fields,
            bg="#ffffff",
            fg=self.TEXT_DARK,
            activebackground="#ffffff",
            font=("Segoe UI", 10),
            selectcolor="#ffffff",
        ).pack(side=tk.LEFT, padx=(0, 10))

        self._make_label(bar, "User:").pack(side=tk.LEFT, padx=(0, 4))
        self.user_var = tk.StringVar(value="sa")
        self.user_entry = self._make_entry(bar, self.user_var, width=10, state="disabled")
        self.user_entry.pack(side=tk.LEFT, padx=(0, 12))

        self._make_label(bar, "Password:").pack(side=tk.LEFT, padx=(0, 4))
        self.pwd_var = tk.StringVar(value="")
        self.pwd_entry = self._make_entry(bar, self.pwd_var, width=13, show="•", state="disabled")
        self.pwd_entry.pack(side=tk.LEFT, padx=(0, 16))

        self._make_button(bar, "Connect", self.connect_db, bg=self.BTN_GREEN, hover=self.BTN_GREEN_HOVER).pack(
            side=tk.LEFT, padx=(0, 8)
        )
        self._make_button(bar, "⟳  Refresh All", self.refresh_all_tabs, bg=self.BTN_BLUE, hover=self.BTN_BLUE_HOVER).pack(
            side=tk.LEFT
        )

    def _toggle_auth_fields(self):
        state = "normal" if self.use_sql_auth_var.get() else "disabled"
        bg = "#ffffff" if state == "normal" else "#f1f5f9"
        self.user_entry.configure(state=state, bg=bg)
        self.pwd_entry.configure(state=state, bg=bg)

    def connect_db(self):
        server = self.server_var.get().strip()
        database = self.db_var.get().strip()
        if not server or not database:
            messagebox.showwarning("Missing Details", "Please enter both SQL Server name and database name.")
            return

        try:
            if self.conn is not None:
                self.conn.close()

            if self.use_sql_auth_var.get():
                conn_str = (
                    f"DRIVER={{ODBC Driver 17 for SQL Server}};"
                    f"SERVER={server};DATABASE={database};"
                    f"UID={self.user_var.get().strip()};PWD={self.pwd_var.get()};"
                    f"TrustServerCertificate=yes;"
                )
            else:
                conn_str = (
                    f"DRIVER={{ODBC Driver 17 for SQL Server}};"
                    f"SERVER={server};DATABASE={database};"
                    f"Trusted_Connection=yes;TrustServerCertificate=yes;"
                )

            self.conn = pyodbc.connect(conn_str, timeout=5)
            self.status_badge.configure(text="●  Connected", bg=self.BTN_GREEN)
            self.refresh_all_tabs()
        except pyodbc.Error as exc:
            self.conn = None
            self.status_badge.configure(text="●  Connection Failed", bg="#dc2626")
            messagebox.showerror("Connection Error", f"Could not connect to SQL Server:\n{exc}")

    def _build_navigation_pills(self):
        outer = tk.Frame(self.root, bg=self.BG_MAIN, padx=24, pady=14)
        outer.pack(fill=tk.X)

        pill_container = tk.Frame(outer, bg=self.BG_PILL_BAR, padx=5, pady=5)
        pill_container.pack(side=tk.LEFT)

        tabs = [
            ("entities", "All 17 Entities"),
            ("results", "Results & Party Standings"),
            ("voting", "Cast Ballot & Voters"),
            ("nominations", "Nominations & Scrutiny"),
            ("staff", "Staff Assignments"),
            ("audit", "Audit Log"),
        ]

        for key, label in tabs:
            btn = tk.Button(
                pill_container,
                text=label,
                font=("Segoe UI", 10, "bold"),
                bd=0,
                relief="flat",
                padx=16,
                pady=7,
                cursor="hand2",
                command=lambda k=key: self.switch_tab(k),
            )
            btn.pack(side=tk.LEFT, padx=2)
            self.tab_buttons[key] = btn

    def switch_tab(self, key):
        self.active_tab_key = key
        for k, btn in self.tab_buttons.items():
            if k == key:
                btn.configure(bg=self.BG_TAB_ACTIVE, fg="#ffffff")
            else:
                btn.configure(bg=self.BG_TAB_INACTIVE, fg=self.TEXT_DARK)

        for k, frame in self.tab_frames.items():
            if k == key:
                frame.pack(fill=tk.BOTH, expand=True)
            else:
                frame.pack_forget()

    def _build_content_area(self):
        self.content_host = tk.Frame(self.root, bg=self.BG_MAIN, padx=24, pady=0)
        self.content_host.pack(fill=tk.BOTH, expand=True, pady=(0, 20))

        for key in ["entities", "results", "voting", "nominations", "staff", "audit"]:
            self.tab_frames[key] = tk.Frame(self.content_host, bg=self.BG_MAIN)

        self._setup_entities_tab()
        self._setup_results_tab()
        self._setup_voting_tab()
        self._setup_nominations_tab()
        self._setup_staff_tab()
        self._setup_audit_tab()

        self.switch_tab("entities")

    def _create_card(self, parent, pady=(0, 16)):
        card = tk.Frame(
            parent,
            bg=self.BG_CARD,
            highlightbackground=self.BORDER_LIGHT,
            highlightthickness=1,
            padx=20,
            pady=16,
        )
        card.pack(fill=tk.BOTH, expand=True, pady=pady)
        return card

    def _create_action_banner(self, parent):
        card = tk.Frame(
            parent,
            bg=self.BG_CARD,
            highlightbackground=self.BORDER_LIGHT,
            highlightthickness=1,
            padx=16,
            pady=12,
        )
        card.pack(fill=tk.X, pady=(0, 16))

        accent = tk.Frame(card, bg=self.ACCENT_GOLD, width=4)
        accent.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 14))
        return card

    def _create_modern_tree(self, parent, columns, widths, alignments=None, height=6, horizontal_scroll=False):
        wrap = tk.Frame(parent, bg=self.BG_CARD)
        wrap.pack(fill=tk.BOTH, expand=True)

        tree = ttk.Treeview(
            wrap,
            columns=columns,
            show="headings",
            style="Modern.Treeview",
            height=height,
        )
        vsb = ttk.Scrollbar(wrap, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)

        for idx, col in enumerate(columns):
            align = alignments[idx] if alignments and idx < len(alignments) else tk.W
            tree.heading(col, text=col, anchor=align)
            tree.column(col, width=widths[idx], anchor=align, stretch=not horizontal_scroll)

        tree.tag_configure("even", background="#ffffff")
        tree.tag_configure("odd", background=self.BG_ROW_ALT)
        tree.tag_configure("winner", background="#ecfdf5", foreground="#065f46")
        tree.tag_configure("runnerup", background="#fffbeb", foreground="#92400e")
        tree.tag_configure("rejected", background="#fef2f2", foreground="#991b1b")

        tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        if horizontal_scroll:
            hsb = ttk.Scrollbar(wrap, orient=tk.HORIZONTAL, command=tree.xview)
            tree.configure(xscrollcommand=hsb.set)
            hsb.grid(row=1, column=0, sticky="ew")

        wrap.rowconfigure(0, weight=1)
        wrap.columnconfigure(0, weight=1)
        return tree

    def _populate_tree(self, tree, rows, status_col_idx=None):
        tree.delete(*tree.get_children())
        for idx, row in enumerate(rows):
            clean = ["" if v is None else str(v) for v in row]
            tag = "even" if idx % 2 == 0 else "odd"
            if status_col_idx is not None and status_col_idx < len(clean):
                st = clean[status_col_idx].lower()
                if "winner" in st or "accepted" in st or "active" in st or "polling" in st:
                    tag = "winner"
                elif "runner" in st or "pending" in st or "scheduled" in st:
                    tag = "runnerup"
                elif "reject" in st or "withdrawn" in st or "inactive" in st or "cancelled" in st:
                    tag = "rejected"
            tree.insert("", tk.END, values=clean, tags=(tag,))

    def _run_query(self, sql, params=(), fetch=True):
        if self.conn is None:
            messagebox.showwarning("Not Connected", "Please connect to SQL Server first.")
            return []
        try:
            cur = self.conn.cursor()
            cur.execute(sql, params)
            rows = cur.fetchall() if fetch else []
            self.conn.commit()
            cur.close()
            return rows
        except pyodbc.Error as exc:
            if self.conn:
                self.conn.rollback()
            messagebox.showerror("Database Error", str(exc))
            return []

    def _setup_entities_tab(self):
        parent = self.tab_frames["entities"]

        banner = self._create_action_banner(parent)
        self.entity_title_lbl = tk.Label(
            banner,
            text=f"Entity: {self.selected_entity[0]}   (Table: {self.selected_entity[1]})",
            bg=self.BG_CARD,
            fg=self.TEXT_DARK,
            font=("Segoe UI", 11, "bold"),
        )
        self.entity_title_lbl.pack(side=tk.LEFT)

        self.entity_count_lbl = tk.Label(
            banner,
            text="0 rows",
            bg="#e0f2fe",
            fg="#0369a1",
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=3,
        )
        self.entity_count_lbl.pack(side=tk.LEFT, padx=(12, 0))

        self._make_button(
            banner,
            "⟳  Reload Table",
            self.load_selected_entity,
            bg=self.BTN_TEAL,
            hover=self.BTN_TEAL_HOVER,
        ).pack(side=tk.RIGHT)

        split = tk.Frame(parent, bg=self.BG_MAIN)
        split.pack(fill=tk.BOTH, expand=True)

        left_card = tk.Frame(
            split,
            bg=self.BG_CARD,
            highlightbackground=self.BORDER_LIGHT,
            highlightthickness=1,
            width=265,
            padx=10,
            pady=12,
        )
        left_card.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 16))
        left_card.pack_propagate(False)

        tk.Label(
            left_card,
            text="ALL 17 SQL ENTITIES",
            bg=self.BG_CARD,
            fg=self.TEXT_MUTED,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor=tk.W, padx=6, pady=(0, 8))

        side_canvas = tk.Canvas(left_card, bg=self.BG_CARD, highlightthickness=0)
        side_scroll = ttk.Scrollbar(left_card, orient=tk.VERTICAL, command=side_canvas.yview)
        side_inner = tk.Frame(side_canvas, bg=self.BG_CARD)

        side_inner.bind(
            "<Configure>",
            lambda _e: side_canvas.configure(scrollregion=side_canvas.bbox("all")),
        )
        side_canvas.create_window((0, 0), window=side_inner, anchor="nw", width=225)
        side_canvas.configure(yscrollcommand=side_scroll.set)

        side_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        side_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        for label, tbl_name, order_by in self.ENTITIES:
            btn = tk.Button(
                side_inner,
                text=label,
                font=("Segoe UI", 9, "bold"),
                bd=0,
                relief="flat",
                anchor="w",
                padx=12,
                pady=7,
                cursor="hand2",
                command=lambda item=(label, tbl_name, order_by): self.select_entity(item),
            )
            btn.pack(fill=tk.X, pady=1)
            self.entity_buttons[tbl_name] = btn

        right_card = self._create_card(split, pady=(0, 0))
        self.entity_grid_holder = right_card
        self.entity_tree = None
        self._rebuild_entity_grid(["Column 1", "Column 2"], [150, 250])
        self._highlight_entity_button(self.selected_entity[1])

    def _rebuild_entity_grid(self, col_names, custom_widths=None):
        for child in self.entity_grid_holder.winfo_children():
            child.destroy()

        cols = col_names if col_names else ["No Data"]
        widths = custom_widths if custom_widths else [max(120, min(230, len(c) * 14 + 45)) for c in cols]
        self.entity_tree = self._create_modern_tree(
            self.entity_grid_holder,
            cols,
            widths,
            height=16,
            horizontal_scroll=True,
        )

    def _highlight_entity_button(self, tbl_name):
        for k, btn in self.entity_buttons.items():
            if k == tbl_name:
                btn.configure(bg=self.BG_TAB_ACTIVE, fg="#ffffff")
            else:
                btn.configure(bg="#f8fafc", fg=self.TEXT_DARK)

    def select_entity(self, item):
        self.selected_entity = item
        self._highlight_entity_button(item[1])
        self.entity_title_lbl.configure(text=f"Entity: {item[0]}   (Table: {item[1]})")
        self.load_selected_entity()

    def load_selected_entity(self):
        if self.conn is None:
            return
        _label, tbl_name, order_by = self.selected_entity
        try:
            cur = self.conn.cursor()
            cur.execute(f"SELECT * FROM [{tbl_name}] ORDER BY {order_by}")
            col_names = [desc[0] for desc in cur.description] if cur.description else ["Result"]
            rows = cur.fetchall()
            cur.close()
        except pyodbc.Error as exc:
            messagebox.showerror("Database Error", str(exc))
            return

        self._rebuild_entity_grid(col_names)
        self._populate_tree(self.entity_tree, rows)
        self.entity_count_lbl.configure(text=f"{len(rows)} rows")

    def _setup_results_tab(self):
        parent = self.tab_frames["results"]

        banner = self._create_action_banner(parent)
        tk.Label(
            banner,
            text="Election Results & Party Summary (Using Base Tables)",
            bg=self.BG_CARD,
            fg=self.TEXT_DARK,
            font=("Segoe UI", 11, "bold"),
        ).pack(side=tk.LEFT)

        self._make_button(
            banner,
            "⟳  Reload Results",
            self.refresh_results_tab,
            bg=self.BTN_TEAL,
            hover=self.BTN_TEAL_HOVER,
        ).pack(side=tk.RIGHT)

        card1 = self._create_card(parent, pady=(0, 16))
        hdr1 = tk.Frame(card1, bg=self.BG_CARD)
        hdr1.pack(fill=tk.X, pady=(0, 12))
        tk.Label(
            hdr1,
            text="CONSTITUENCY RESULTS",
            bg=self.BG_CARD,
            fg=self.TEXT_DARK,
            font=("Segoe UI", 11, "bold"),
        ).pack(side=tk.LEFT)
        tk.Label(
            hdr1,
            text="LIVE RESULTS",
            bg="#dcfce7",
            fg="#15803d",
            font=("Segoe UI", 8, "bold"),
            padx=8,
            pady=2,
        ).pack(side=tk.LEFT, padx=(10, 0))

        self.leaderboard_tree = self._create_modern_tree(
            card1,
            ["Nom ID", "Election", "Constituency", "Name", "Type", "Candidate", "Party", "Symbol", "Votes", "Status"],
            [70, 145, 95, 130, 65, 180, 75, 120, 90, 110],
            [tk.CENTER, tk.W, tk.CENTER, tk.W, tk.CENTER, tk.W, tk.CENTER, tk.W, tk.E, tk.CENTER],
            height=6,
        )

        card2 = self._create_card(parent, pady=(0, 0))
        tk.Label(
            card2,
            text="PARTY-WISE STANDINGS",
            bg=self.BG_CARD,
            fg=self.TEXT_DARK,
            font=("Segoe UI", 11, "bold"),
        ).pack(anchor=tk.W, pady=(0, 12))

        self.party_tree = self._create_modern_tree(
            card2,
            ["Party Name", "Abbr", "Symbol", "Candidates", "Seats Won", "Total Votes"],
            [260, 90, 130, 110, 110, 130],
            [tk.W, tk.CENTER, tk.W, tk.E, tk.E, tk.E],
            height=4,
        )

    def refresh_results_tab(self):
        if self.conn is None:
            return
        lb_rows = self._run_query(
            """
            SELECT n.nomination_id, e.election_name, c.constituency_code, c.constituency_name,
                   a.assembly_type, p.full_name, COALESCE(pa.abbreviation, 'IND'),
                   COALESCE(pa.symbol, 'Independent'), COALESCE(cr.total_votes, 0),
                   COALESCE(cr.result_status, n.scrutiny_status)
            FROM nomination n
            JOIN election e ON n.election_id = e.election_id
            JOIN person p ON n.candidate_id = p.person_id
            JOIN constituency c ON n.constituency_id = c.constituency_id
            JOIN assembly a ON c.assembly_id = a.assembly_id
            LEFT JOIN party pa ON n.party_id = pa.party_id
            LEFT JOIN constituency_result cr ON n.nomination_id = cr.nomination_id
            ORDER BY c.constituency_code, COALESCE(cr.total_votes, 0) DESC
            """
        )
        self._populate_tree(self.leaderboard_tree, lb_rows, status_col_idx=9)

        party_rows = self._run_query(
            """
            SELECT COALESCE(pa.party_name, 'Independent Candidates'),
                   COALESCE(pa.abbreviation, 'IND'),
                   COALESCE(pa.symbol, '—'),
                   COUNT(n.nomination_id),
                   SUM(CASE WHEN cr.result_status = 'Winner' THEN 1 ELSE 0 END),
                   COALESCE(SUM(cr.total_votes), 0)
            FROM nomination n
            LEFT JOIN party pa ON n.party_id = pa.party_id
            LEFT JOIN constituency_result cr ON n.nomination_id = cr.nomination_id
            GROUP BY pa.party_name, pa.abbreviation, pa.symbol
            ORDER BY SUM(CASE WHEN cr.result_status = 'Winner' THEN 1 ELSE 0 END) DESC,
                     COALESCE(SUM(cr.total_votes), 0) DESC
            """
        )
        self._populate_tree(self.party_tree, party_rows)

    def _setup_voting_tab(self):
        parent = self.tab_frames["voting"]

        banner = self._create_action_banner(parent)
        self._make_label(banner, "Election ID:", bg=self.BG_CARD, bold=True).pack(side=tk.LEFT, padx=(0, 6))
        self.vote_election_var = tk.StringVar(value="1")
        self._make_entry(banner, self.vote_election_var, width=8).pack(side=tk.LEFT, padx=(0, 14))

        self._make_label(banner, "Voter Person ID:", bg=self.BG_CARD, bold=True).pack(side=tk.LEFT, padx=(0, 6))
        self.vote_voter_var = tk.StringVar()
        self._make_entry(banner, self.vote_voter_var, width=10).pack(side=tk.LEFT, padx=(0, 14))

        self._make_label(banner, "Nomination ID:", bg=self.BG_CARD, bold=True).pack(side=tk.LEFT, padx=(0, 6))
        self.vote_nom_var = tk.StringVar()
        self._make_entry(banner, self.vote_nom_var, width=10).pack(side=tk.LEFT, padx=(0, 14))

        self._make_button(
            banner,
            "⟳  Refresh Voters",
            self.refresh_voting_tab,
            bg="#ffffff",
            fg=self.TEXT_DARK,
            hover="#f1f5f9",
            border=True,
        ).pack(side=tk.RIGHT)

        self._make_button(
            banner,
            "✔  Record Vote",
            self.cast_ballot,
            bg=self.BTN_GREEN,
            hover=self.BTN_GREEN_HOVER,
        ).pack(side=tk.RIGHT, padx=(0, 10))

        card = self._create_card(parent, pady=(0, 0))
        tk.Label(
            card,
            text="REGISTERED VOTERS & POLLING STATION ASSIGNMENT",
            bg=self.BG_CARD,
            fg=self.TEXT_DARK,
            font=("Segoe UI", 11, "bold"),
        ).pack(anchor=tk.W, pady=(0, 12))

        self.voter_tree = self._create_modern_tree(
            card,
            ["Person ID", "CNIC", "Full Name", "Polling Station", "NA Seat", "PA Seat", "Reg. Date", "Status", "Has Voted?"],
            [80, 145, 190, 230, 80, 80, 100, 90, 95],
            [tk.CENTER, tk.CENTER, tk.W, tk.W, tk.CENTER, tk.CENTER, tk.CENTER, tk.CENTER, tk.CENTER],
            height=12,
        )

    def cast_ballot(self):
        try:
            eid = int(self.vote_election_var.get().strip())
            vid = int(self.vote_voter_var.get().strip())
            nid = int(self.vote_nom_var.get().strip())
        except ValueError:
            messagebox.showwarning("Invalid Input", "Election ID, Voter ID, and Nomination ID must be integers.")
            return

        if self.conn is None:
            messagebox.showwarning("Not Connected", "Please connect to SQL Server first.")
            return

        try:
            cur = self.conn.cursor()

            cur.execute("SELECT station_id, voter_status FROM voter WHERE person_id = ?", (vid,))
            voter_row = cur.fetchone()
            if not voter_row:
                messagebox.showerror("Invalid Voter", f"Voter with Person ID {vid} does not exist.")
                return
            station_id, voter_status = voter_row
            if voter_status != "Active":
                messagebox.showerror("Inactive Voter", f"Voter ID {vid} is Inactive and cannot cast a vote.")
                return

            cur.execute("SELECT scrutiny_status FROM nomination WHERE nomination_id = ? AND election_id = ?", (nid, eid))
            nom_row = cur.fetchone()
            if not nom_row or nom_row[0] != "Accepted":
                messagebox.showerror("Invalid Nomination", "Votes can only be cast for Accepted nominations.")
                return

            cur.execute("INSERT INTO vote_record (election_id, voter_id, voted_at) VALUES (?, ?, GETDATE())", (eid, vid))

            cur.execute("SELECT result_id FROM polling_result WHERE nomination_id = ? AND station_id = ?", (nid, station_id))
            if cur.fetchone():
                cur.execute(
                    "UPDATE polling_result SET votes = votes + 1 WHERE nomination_id = ? AND station_id = ?",
                    (nid, station_id),
                )
            else:
                cur.execute(
                    "INSERT INTO polling_result (nomination_id, station_id, votes) VALUES (?, ?, 1)",
                    (nid, station_id),
                )

            cur.execute(
                """
                UPDATE cr
                SET cr.total_votes = (
                    SELECT COALESCE(SUM(pr.votes), 0)
                    FROM polling_result pr
                    WHERE pr.nomination_id = cr.nomination_id
                )
                FROM constituency_result cr
                WHERE cr.nomination_id = ?
                """,
                (nid,),
            )

            self.conn.commit()
            cur.close()
            self.refresh_voting_tab()
            self.refresh_results_tab()
            self.load_selected_entity()
            messagebox.showinfo("Vote Recorded", f"Vote successfully recorded for Voter ID {vid}!")
        except pyodbc.Error as exc:
            self.conn.rollback()
            messagebox.showerror("Database Error", str(exc))

    def refresh_voting_tab(self):
        if self.conn is None:
            return
        rows = self._run_query(
            """
            SELECT p.person_id, p.cnic, p.full_name, ps.station_name,
                   c_na.constituency_code, c_pa.constituency_code,
                   v.registration_date, v.voter_status,
                   CASE WHEN vr.voter_id IS NOT NULL THEN 'Yes' ELSE 'No' END
            FROM voter v
            JOIN person p ON v.person_id = p.person_id
            JOIN polling_station ps ON v.station_id = ps.station_id
            JOIN constituency c_na ON ps.na_constituency_id = c_na.constituency_id
            JOIN constituency c_pa ON ps.pa_constituency_id = c_pa.constituency_id
            LEFT JOIN vote_record vr ON v.person_id = vr.voter_id AND vr.election_id = 1
            ORDER BY p.person_id
            """
        )
        self._populate_tree(self.voter_tree, rows, status_col_idx=7)

    def _setup_nominations_tab(self):
        parent = self.tab_frames["nominations"]

        banner = self._create_action_banner(parent)
        self._make_label(banner, "Nomination ID:", bg=self.BG_CARD, bold=True).pack(side=tk.LEFT, padx=(0, 6))
        self.nom_id_var = tk.StringVar()
        self._make_entry(banner, self.nom_id_var, width=8).pack(side=tk.LEFT, padx=(0, 14))

        self._make_label(banner, "Scrutiny Status:", bg=self.BG_CARD, bold=True).pack(side=tk.LEFT, padx=(0, 6))
        self.nom_status_var = tk.StringVar(value="Accepted")
        ttk.Combobox(
            banner,
            textvariable=self.nom_status_var,
            values=["Pending", "Accepted", "Rejected", "Withdrawn"],
            width=14,
            state="readonly",
            style="Modern.TCombobox",
        ).pack(side=tk.LEFT, padx=(0, 14))

        self._make_label(banner, "Rejection Reason:", bg=self.BG_CARD, bold=True).pack(side=tk.LEFT, padx=(0, 6))
        self.nom_reason_var = tk.StringVar()
        self._make_entry(banner, self.nom_reason_var, width=28).pack(side=tk.LEFT, padx=(0, 14))

        self._make_button(
            banner,
            "⟳  Refresh",
            self.refresh_nominations_tab,
            bg="#ffffff",
            fg=self.TEXT_DARK,
            hover="#f1f5f9",
            border=True,
        ).pack(side=tk.RIGHT)

        self._make_button(
            banner,
            "Update Scrutiny (Fires Trigger)",
            self.update_nomination_scrutiny,
            bg=self.BTN_TEAL,
            hover=self.BTN_TEAL_HOVER,
        ).pack(side=tk.RIGHT, padx=(0, 10))

        card = self._create_card(parent, pady=(0, 0))
        tk.Label(
            card,
            text="CANDIDATE NOMINATIONS  (Click any row to edit — fires trg_nomination_audit)",
            bg=self.BG_CARD,
            fg=self.TEXT_DARK,
            font=("Segoe UI", 11, "bold"),
        ).pack(anchor=tk.W, pady=(0, 12))

        self.nom_tree = self._create_modern_tree(
            card,
            ["Nom ID", "Election", "Candidate", "Constituency", "Party", "Filing Date", "Scrutiny Status", "Rejection Reason"],
            [70, 150, 185, 100, 80, 105, 115, 260],
            [tk.CENTER, tk.W, tk.W, tk.CENTER, tk.CENTER, tk.CENTER, tk.CENTER, tk.W],
            height=12,
        )
        self.nom_tree.bind("<<TreeviewSelect>>", self._on_nomination_select)

    def _on_nomination_select(self, _event):
        selected = self.nom_tree.selection()
        if not selected:
            return
        values = self.nom_tree.item(selected[0], "values")
        if values:
            self.nom_id_var.set(values[0])
            self.nom_status_var.set(values[6] if values[6] else "Pending")
            self.nom_reason_var.set(values[7] if len(values) > 7 else "")

    def update_nomination_scrutiny(self):
        try:
            nom_id = int(self.nom_id_var.get().strip())
        except ValueError:
            messagebox.showwarning("Invalid Input", "Nomination ID must be an integer.")
            return

        status = self.nom_status_var.get().strip()
        reason = self.nom_reason_var.get().strip() or None

        if status == "Rejected" and not reason:
            messagebox.showwarning("Reason Required", "Please enter a rejection reason when setting status to Rejected.")
            return

        self._run_query(
            """
            UPDATE nomination
            SET scrutiny_status = ?,
                rejection_reason = CASE WHEN ? = 'Rejected' THEN ? ELSE NULL END
            WHERE nomination_id = ?
            """,
            (status, status, reason, nom_id),
            fetch=False,
        )
        self.refresh_nominations_tab()
        self.refresh_audit_tab()
        self.load_selected_entity()
        messagebox.showinfo("Updated", f"Nomination {nom_id} updated to '{status}'. Audit trigger logged.")

    def refresh_nominations_tab(self):
        if self.conn is None:
            return
        rows = self._run_query(
            """
            SELECT n.nomination_id, e.election_name, p.full_name, c.constituency_code,
                   COALESCE(pa.abbreviation, 'IND'), n.filing_date, n.scrutiny_status, n.rejection_reason
            FROM nomination n
            JOIN election e ON n.election_id = e.election_id
            JOIN person p ON n.candidate_id = p.person_id
            JOIN constituency c ON n.constituency_id = c.constituency_id
            LEFT JOIN party pa ON n.party_id = pa.party_id
            ORDER BY n.nomination_id
            """
        )
        self._populate_tree(self.nom_tree, rows, status_col_idx=6)

    def _setup_staff_tab(self):
        parent = self.tab_frames["staff"]

        banner = self._create_action_banner(parent)
        tk.Label(
            banner,
            text="Polling Staff & Duty Assignments",
            bg=self.BG_CARD,
            fg=self.TEXT_DARK,
            font=("Segoe UI", 11, "bold"),
        ).pack(side=tk.LEFT)

        self._make_button(
            banner,
            "⟳  Refresh Staff",
            self.refresh_staff_tab,
            bg=self.BTN_TEAL,
            hover=self.BTN_TEAL_HOVER,
        ).pack(side=tk.RIGHT)

        card = self._create_card(parent, pady=(0, 0))
        self.staff_tree = self._create_modern_tree(
            card,
            ["Assign ID", "Election", "Staff Name", "CNIC", "Department", "Grade", "Duty Role", "Polling Station"],
            [80, 155, 180, 140, 185, 80, 175, 230],
            [tk.CENTER, tk.W, tk.W, tk.CENTER, tk.W, tk.CENTER, tk.W, tk.W],
            height=12,
        )

    def refresh_staff_tab(self):
        if self.conn is None:
            return
        rows = self._run_query(
            """
            SELECT sa.assignment_id, e.election_name, p.full_name, p.cnic,
                   ps.department, ps.grade, sa.duty_role, st.station_name
            FROM staff_assignment sa
            JOIN election e ON sa.election_id = e.election_id
            JOIN person p ON sa.staff_id = p.person_id
            JOIN polling_staff ps ON sa.staff_id = ps.person_id
            JOIN polling_station st ON sa.station_id = st.station_id
            ORDER BY sa.assignment_id
            """
        )
        self._populate_tree(self.staff_tree, rows)

    def _setup_audit_tab(self):
        parent = self.tab_frames["audit"]

        banner = self._create_action_banner(parent)
        tk.Label(
            banner,
            text="Nomination Scrutiny Trigger Audit Log (trg_nomination_audit)",
            bg=self.BG_CARD,
            fg=self.TEXT_DARK,
            font=("Segoe UI", 11, "bold"),
        ).pack(side=tk.LEFT)

        self._make_button(
            banner,
            "⟳  Refresh Audit Log",
            self.refresh_audit_tab,
            bg=self.BTN_TEAL,
            hover=self.BTN_TEAL_HOVER,
        ).pack(side=tk.RIGHT)

        card = self._create_card(parent, pady=(0, 0))
        self.audit_tree = self._create_modern_tree(
            card,
            ["Log ID", "Table Name", "Record ID", "Action", "Changed At"],
            [90, 170, 100, 440, 200],
            [tk.CENTER, tk.W, tk.CENTER, tk.W, tk.CENTER],
            height=14,
        )

    def refresh_audit_tab(self):
        if self.conn is None:
            return
        rows = self._run_query(
            "SELECT log_id, table_name, record_id, action, changed_at FROM audit_log ORDER BY log_id DESC"
        )
        self._populate_tree(self.audit_tree, rows)

    def refresh_all_tabs(self):
        self.load_selected_entity()
        self.refresh_results_tab()
        self.refresh_voting_tab()
        self.refresh_nominations_tab()
        self.refresh_staff_tab()
        self.refresh_audit_tab()

    def _make_label(self, parent, text, bg="#ffffff", bold=False):
        font = ("Segoe UI", 10, "bold") if bold else ("Segoe UI", 10)
        return tk.Label(parent, text=text, bg=bg, fg=self.TEXT_DARK, font=font)

    def _make_entry(self, parent, variable, width=16, show="", state="normal"):
        bg = "#ffffff" if state == "normal" else "#f1f5f9"
        return tk.Entry(
            parent,
            textvariable=variable,
            width=width,
            show=show,
            state=state,
            font=("Segoe UI", 10),
            bg=bg,
            fg=self.TEXT_DARK,
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightbackground=self.BORDER_LIGHT,
            highlightcolor=self.BTN_BLUE,
        )

    def _make_button(self, parent, text, command, bg, hover, fg="#ffffff", border=False):
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=hover,
            activeforeground=fg,
            font=("Segoe UI", 10, "bold"),
            bd=1 if border else 0,
            relief="solid" if border else "flat",
            highlightbackground=self.BORDER_LIGHT,
            padx=16,
            pady=6,
            cursor="hand2",
        )
        btn.bind("<Enter>", lambda _e: btn.configure(bg=hover))
        btn.bind("<Leave>", lambda _e: btn.configure(bg=bg))
        return btn


def main():
    root = tk.Tk()
    ModernElectionApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
