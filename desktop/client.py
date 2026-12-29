"""Cliente de escritorio para Armenia Fauna (Tkinter + API REST FastAPI)."""
import base64
import json
import os
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API_URL = os.environ.get("API_URL", "http://localhost:8000/api/v1")
TOKEN = None


def api(path, method="GET", body=None, form=None):
    headers = {}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    data = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body).encode("utf-8")
    elif form is not None:
        headers["Content-Type"] = "application/x-www-form-urlencoded"
        data = urlencode(form).encode("utf-8")
    req = Request(f"{API_URL}{path}", data=data, headers=headers, method=method)
    try:
        with urlopen(req, timeout=15) as resp:
            raw = resp.read()
            return json.loads(raw) if raw else None
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="ignore")
        try:
            detail = json.loads(detail).get("detail", detail)
        except ValueError:
            pass
        raise RuntimeError(str(detail)) from exc
    except URLError as exc:
        raise RuntimeError(f"No se pudo conectar con {API_URL}: {exc.reason}") from exc


def calc_age_months(month, year):
    now = datetime.now()
    return (now.year - year) * 12 + (now.month + 1 - month)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Armenia Fauna — Gestión de fauna callejera")
        self.geometry("1080x720")
        self.animals = []
        self._build_login()

    def _clear(self):
        for w in self.winfo_children():
            w.destroy()

    def _build_login(self):
        self._clear()
        frame = ttk.Frame(self, padding=30)
        frame.place(relx=0.5, rely=0.5, anchor="center")
        ttk.Label(frame, text="Armenia Fauna Callejera", font=("TkDefaultFont", 18, "bold")).grid(row=0, column=0, columnspan=2, pady=12)
        ttk.Label(frame, text="Correo:").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Label(frame, text="Contraseña:").grid(row=2, column=0, sticky="w", pady=4)
        self.email = ttk.Entry(frame, width=34)
        self.password = ttk.Entry(frame, width=34, show="*")
        self.email.grid(row=1, column=1, pady=4)
        self.password.grid(row=2, column=1, pady=4)
        ttk.Button(frame, text="Ingresar", command=self._login).grid(row=3, column=0, columnspan=2, pady=14)

    def _login(self):
        global TOKEN
        try:
            res = api("/auth/login", "POST", form={"username": self.email.get(), "password": self.password.get()})
            TOKEN = res["access_token"]
            user = api("/auth/me")
            self._build_main(user)
        except Exception as exc:
            messagebox.showerror("Error de autenticación", str(exc))

    def _build_main(self, user):
        self._clear()
        top = ttk.Frame(self, padding=(12, 8))
        top.pack(fill="x")
        ttk.Label(top, text=f"Usuario: {user['full_name']} ({user['role']})", font=("TkDefaultFont", 10, "bold")).pack(side="left")
        ttk.Button(top, text="Registrar animal", command=self._build_create).pack(side="right", padx=4)
        ttk.Button(top, text="Actualizar", command=self._load_animals).pack(side="right", padx=4)
        ttk.Button(top, text="Ver ficha", command=self._show_detail).pack(side="right", padx=4)
        ttk.Button(top, text="Eliminar", command=self._delete_animal).pack(side="right", padx=4)
        ttk.Button(top, text="Salir", command=self._build_login).pack(side="right", padx=4)

        filt = ttk.Frame(self, padding=(12, 4))
        filt.pack(fill="x")
        ttk.Label(filt, text="Buscar código/nombre:").pack(side="left")
        self.search = ttk.Entry(filt, width=24)
        self.search.pack(side="left", padx=6)
        self.search.bind("<Return>", lambda _e: self._load_animals())
        ttk.Button(filt, text="Buscar", command=self._load_animals).pack(side="left")

        cols = ("code", "name", "species", "situation", "comuna", "age")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=20)
        for c, label in zip(cols, ["Código", "Nombre", "Especie", "Situación", "Comuna", "Edad"]):
            self.tree.heading(c, text=label)
        self.tree.pack(fill="both", expand=True, padx=12, pady=8)
        self._load_animals()

    def _load_animals(self):
        try:
            self.animals = api("/animals/?limit=200")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))
            return
        q = self.search.get().strip().lower() if hasattr(self, "search") else ""
        for item in self.tree.get_children():
            self.tree.delete(item)
        for a in self._filter_animals(q):
            self.tree.insert("", "end", iid=a["id"], values=self._row_values(a))

    def _filter_animals(self, query):
        if not query:
            return self.animals
        return [a for a in self.animals if query in (a.get("code", "") + " " + (a.get("name") or "")).lower()]

    @staticmethod
    def _row_values(animal):
        age = animal.get("estimated_age_months")
        return (
            animal["code"], animal.get("name") or "—", animal["species"],
            animal["situation"], animal.get("comuna") or "—",
            f"{age} mes(es)" if age is not None else "—"
        )

    def _selected_animal(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Seleccione", "Seleccione un animal de la lista")
            return None
        return next((a for a in self.animals if a["id"] == sel[0]), None)

    def _show_detail(self):
        animal = self._selected_animal()
        if not animal:
            return
        win = tk.Toplevel(self)
        win.title(f"Ficha: {animal.get('name') or animal['code']}")
        win.geometry("760x620")
        canvas = tk.Canvas(win)
        scroll = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
        content = ttk.Frame(canvas, padding=12)
        canvas.create_window((0, 0), window=content, anchor="nw")
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        content.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))

        self._render_animal_header(content, animal)
        aid = animal["id"]
        sections = [
            ("Vacunas", f"/health/animals/{aid}/vaccinations", ["vaccine_type", "applied_at", "next_due_at", "veterinarian"]),
            ("Desparasitación", f"/health/animals/{aid}/dewormings", ["kind", "active_ingredient", "applied_at", "next_due_at"]),
            ("Historial clínico", f"/health/animals/{aid}/clinical-records", ["diagnosis", "treatment", "zoonotic_alert", "veterinarian"]),
            ("Esterilización", f"/sterilizations/animals/{aid}", ["status", "procedure_date", "veterinarian", "responsible_entity"]),
        ]
        for title, path, keys in sections:
            self._render_annotation_section(content, title, path, keys)
        self._render_adoptions_section(content, aid)

    def _render_animal_header(self, parent, animal):
        ttk.Label(parent, text=f"{animal.get('name') or 'Sin nombre'} ({animal['code']})",
                  font=("TkDefaultFont", 14, "bold")).pack(anchor="w", pady=6)
        if animal.get("photo_url"):
            try:
                raw = animal["photo_url"]
                if raw.startswith("data:image"):
                    raw = raw.split(",", 1)[1]
                img = tk.PhotoImage(data=base64.b64encode(base64.b64decode(raw)).decode())
                lbl = ttk.Label(parent)
                lbl.image = img
                lbl.pack(anchor="w", pady=6)
            except Exception:
                ttk.Label(parent, text="(Foto disponible en el navegador)").pack(anchor="w")
        for k, v in animal.items():
            if k not in ("photo_url", "id"):
                ttk.Label(parent, text=f"{k}: {v}").pack(anchor="w")

    def _render_annotation_section(self, parent, title, path, keys):
        ttk.Label(parent, text=title, font=("TkDefaultFont", 11, "bold")).pack(anchor="w", pady=(12, 4))
        try:
            rows = api(path)
            if not rows:
                ttk.Label(parent, text="  Sin registros").pack(anchor="w")
            for r in rows:
                ttk.Label(parent, text="  " + " | ".join(f"{k}={r.get(k) or '—'}" for k in keys)).pack(anchor="w")
        except Exception as exc:
            ttk.Label(parent, text=f"  No disponible: {exc}").pack(anchor="w")

    def _render_adoptions_section(self, parent, animal_id):
        ttk.Label(parent, text="Adopciones", font=("TkDefaultFont", 11, "bold")).pack(anchor="w", pady=(12, 4))
        try:
            reqs = [r for r in api("/adoptions/requests?limit=200") if r["animal_id"] == animal_id]
            for r in reqs or ["  Sin solicitudes"]:
                ttk.Label(parent, text=("  " + str(r)) if isinstance(r, dict) else r).pack(anchor="w")
        except Exception as exc:
            ttk.Label(parent, text=f"  No disponible: {exc}").pack(anchor="w")

    def _delete_animal(self):
        animal = self._selected_animal()
        if not animal:
            return
        if not messagebox.askyesno("Confirmar", f"¿Eliminar a {animal.get('name') or animal['code']}?"):
            return
        try:
            api(f"/animals/{animal['id']}", "DELETE")
            self._load_animals()
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def _build_create(self):
        win = tk.Toplevel(self)
        win.title("Registrar animal")
        win.geometry("460x560")
        f = ttk.Frame(win, padding=14)
        f.pack(fill="both", expand=True)
        fields = {}
        labels = [
            ("name", "Nombre"), ("code", "Código (vacío = automático)"), ("breed", "Raza"),
            ("color_marks", "Color / señas"), ("birth_month", "Mes nacimiento (1-12)"),
            ("birth_year", "Año nacimiento"), ("latitude", "Latitud"), ("longitude", "Longitud"),
            ("neighborhood", "Barrio"), ("comuna", "Comuna"),
        ]
        row = 0
        for key, label in labels:
            ttk.Label(f, text=label).grid(row=row, column=0, sticky="w", pady=3)
            fields[key] = ttk.Entry(f, width=30)
            fields[key].grid(row=row, column=1, pady=3)
            row += 1
        for key, label, values in [
            ("species", "Especie", ["canino", "felino"]),
            ("sex", "Sexo", ["desconocido", "macho", "hembra"]),
            ("situation", "Situación", ["en_calle", "en_hogar_paso", "en_centro_bienestar", "en_proceso_adopcion", "adoptado", "fallecido"]),
            ("health_status", "Salud", ["desconocido", "sano", "enfermo", "en_tratamiento", "critico"]),
            ("vulnerability_level", "Vulnerabilidad", ["baja", "media", "alta", "critica"]),
            ("temperament", "Temperamento", ["desconocido", "docil", "timido", "agresivo"]),
        ]:
            ttk.Label(f, text=label).grid(row=row, column=0, sticky="w", pady=3)
            cb = ttk.Combobox(f, values=values, state="readonly", width=27)
            cb.current(0)
            cb.grid(row=row, column=1, pady=3)
            fields[key] = cb
            row += 1

        def save():
            payload = {}
            for k, widget in fields.items():
                v = widget.get().strip()
                if v:
                    payload[k] = v
            if payload.get("birth_month") and payload.get("birth_year"):
                try:
                    payload["estimated_age_months"] = calc_age_months(int(payload.pop("birth_month")), int(payload.pop("birth_year")))
                except ValueError:
                    messagebox.showerror("Validación", "Mes y año de nacimiento deben ser numéricos")
                    return
            else:
                payload.pop("birth_month", None)
                payload.pop("birth_year", None)
            for k in ("latitude", "longitude"):
                if k in payload:
                    payload[k] = float(payload[k])
            try:
                api("/animals/", "POST", body=payload)
                win.destroy()
                self._load_animals()
                messagebox.showinfo("Éxito", "Animal registrado correctamente")
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

        ttk.Button(f, text="Guardar", command=save).grid(row=row, column=0, columnspan=2, pady=12)


if __name__ == "__main__":
    App().mainloop()
