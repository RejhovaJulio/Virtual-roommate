import tkinter as tk
import random
import time

# nya.py
# Ventana "personaje mareado" que pide una respuesta, responde incoherente y sigue moviéndose.
# Ejecuta: python nya.py


WINDOW_W, WINDOW_H = 320, 140
SPEED_MIN, SPEED_MAX = 1, 4            # un pelín más lento
UPDATE_INTERVAL_MS = 100              # update más lento (ms)
SPEAK_INTERVAL_MS = 4500  # cada cuánto "habla" después de la primera respuesta

class MareadoApp:
    def __init__(self, root):
        self.root = root
        root.title("Personaje muy mareado")
        root.resizable(False, False)

        # interceptar la X de la ventana para que no cierre salvo con "vete"
        self.root.protocol("WM_DELETE_WINDOW", self.on_wm_close)
        # opcional: bloquear Alt+F4 a nivel de evento
        try:
            self.root.bind_all("<Alt-F4>", lambda e: "break")
        except Exception:
            pass

        self.screen_w = root.winfo_screenwidth()
        self.screen_h = root.winfo_screenheight()

        # posición inicial
        self.x = 100
        self.y = 100
        self.vx = random.choice((-1, 1)) * random.randint(SPEED_MIN, SPEED_MAX)
        self.vy = random.choice((-1, 1)) * random.randint(SPEED_MIN, SPEED_MAX)

        # memoria de palabras
        self.memory = ["gira", "estrella", "café", "zapato", "bosque", "hola", "luz"]
        self.last_words = []

        # UI interno
        self.frame = tk.Frame(root, width=WINDOW_W, height=WINDOW_H)
        self.frame.pack_propagate(False)
        self.frame.pack()

        self.char_label = tk.Label(self.frame, text="😵\n¡Estoy muy mareado!", font=("Segoe UI", 12), justify="center")
        self.char_label.pack(pady=(6, 0))

        self.prompt_label = tk.Label(self.frame, text="¿Cómo te llamas? (¡responde y presiona Enviar!)", font=("Segoe UI", 9))
        self.prompt_label.pack()

        entry_frame = tk.Frame(self.frame)
        entry_frame.pack(pady=(4, 0))

        self.entry = tk.Entry(entry_frame, width=28)
        self.entry.pack(side="left", padx=(4, 6))
        self.entry.focus()
        self.entry.bind("<Return>", lambda e: self.on_send())  # permitir Enter

        self.send_btn = tk.Button(entry_frame, text="Enviar", command=self.on_send)
        self.send_btn.pack(side="left")
        # hacer que el botón sea "escurridizo" para el ratón
        self.send_btn.bind("<Enter>", self.on_send_enter)
        self.send_btn.bind("<Button-1>", self.on_send_mouse_click)  # evita clicks del ratón

        self.reply_label = tk.Label(self.frame, text="", font=("Segoe UI", 9), fg="blue", wraplength=WINDOW_W-20, justify="center")
        self.reply_label.pack(pady=(6, 2))

        # El botón Terminar ya no cierra directamente; solicita "vete"
        self.quit_btn = tk.Button(self.frame, text="Terminar", command=self.on_try_quit)
        self.quit_btn.pack(side="bottom", pady=(0,6))

        # mover la ventana
        self.update_position()
        # flag para saber si ya respondió al menos una vez
        self.answered = False

    def update_position(self):
        # mover la ventana por la pantalla, rebotando en los bordes
        self.x += self.vx
        self.y += self.vy

        if self.x <= 0:
            self.x = 0
            self.vx = abs(self.vx)
        if self.y <= 0:
            self.y = 0
            self.vy = abs(self.vy)
        if self.x + WINDOW_W >= self.screen_w:
            self.x = self.screen_w - WINDOW_W
            self.vx = -abs(self.vx)
        if self.y + WINDOW_H >= self.screen_h:
            self.y = self.screen_h - WINDOW_H
            self.vy = -abs(self.vy)

        geom = f"{WINDOW_W}x{WINDOW_H}+{int(self.x)}+{int(self.y)}"
        try:
            self.root.geometry(geom)
        except tk.TclError:
            # en caso de problemas con geometry, ignorar
            pass

        # animación leve del emoji (alternar un poco)
        current = self.char_label.cget("text")
        if random.random() < 0.12:
            self.char_label.configure(text="🤢\n¡Uh...!")
        elif random.random() < 0.12:
            self.char_label.configure(text="😵\n¡Mareado!")
        else:
            # mantener el que haya
            pass

        # volver a llamar
        self.root.after(UPDATE_INTERVAL_MS, self.update_position)

    def on_send(self):
        text = self.entry.get().strip()
        if not text:
            # obligar a escribir: mostrar aviso y no continuar
            self.reply_label.configure(text="¡Escribe algo primero, por favor!")
            self.entry.focus()
            return

        # si el usuario pide que se vaya, cerrar
        if self.is_quit_command(text):
            self.reply_label.configure(text="... Está bien. Me voy. Adiós.")
            # pequeña pausa antes de cerrar para que se vea la respuesta
            self.root.after(800, self.root.destroy)
            return

        # registrar palabras en memoria
        words = [w for w in (word.strip(".,!?;:") for word in text.split()) if w]
        if words:
            self.last_words = words
            for w in words:
                if w.lower() not in self.memory:
                    self.memory.append(w.lower())
            # limitar memoria
            if len(self.memory) > 40:
                self.memory = self.memory[-40:]

        # generar respuesta incoherente
        resp = self.make_incoherent_reply(words)
        self.reply_label.configure(text=resp)
        self.entry.delete(0, "end")
        self.answered = True

        # después de responder, programar que siga "hablando" incoherencias de vez en cuando
        self.root.after(SPEAK_INTERVAL_MS, self.say_random_incoherence)

    def make_incoherent_reply(self, user_words):
        tokens = []
        # mezclar algunas palabras del usuario y memoria
        sample_mem = random.sample(self.memory, k=min(4, len(self.memory)))
        tokens.extend(sample_mem)
        tokens.extend(user_words)
        # añadir ruido
        noise = ["bla", "zz", "eh?", "¿?", "shh", "rum", "tir"]
        tokens.extend(random.choices(noise, k=2))
        random.shuffle(tokens)

        # construir frase con errores y repeticiones absurdas
        pieces = []
        for t in tokens:
            t2 = t
            # a veces duplicar letras o eliminar alguna
            if random.random() < 0.2 and len(t2) > 2:
                i = random.randrange(len(t2))
                t2 = t2[:i] + t2[i] * random.randint(2,4) + t2[i+1:]
            if random.random() < 0.1:
                t2 = ''.join(random.sample(t2, len(t2)))  # desordenar
            if random.random() < 0.12:
                t2 = t2 + random.choice(["...", "?!", "!!"])
            pieces.append(t2)

        sentence = " ".join(pieces)
        # capitalizar de vez en cuando y añadir final raro
        if random.random() < 0.5:
            sentence = sentence.capitalize()
        sentence += random.choice([".", "?!", "...", ""])

        # acortarla si muy larga y añadir un final confuso
        if len(sentence) > 120:
            sentence = sentence[:120] + "..."
        if random.random() < 0.25:
            sentence += " (¿o no?)"

        return sentence

    def say_random_incoherence(self):
        # Solo hablar si ya respondió al menos una vez
        if not self.answered:
            return
        # generar usando memoria y últimas palabras
        mixed = []
        mixed.extend(random.sample(self.memory, k=min(3,len(self.memory))))
        mixed.extend(random.sample(self.last_words, k=min(2,len(self.last_words))) if self.last_words else [])
        # añadir ruido
        mixed.extend(["eh", "z", "rum", "glub"])
        random.shuffle(mixed)
        text = self.make_incoherent_reply(mixed)
        self.reply_label.configure(text=text)
        # programar siguiente
        next_ms = SPEAK_INTERVAL_MS + random.randint(-1500, 2500)
        next_ms = max(1500, next_ms)
        self.root.after(next_ms, self.say_random_incoherence)

    # --- métodos nuevos para evasión del botón y cierre por palabra ---
    def on_send_enter(self, event):
        # al entrar el ratón, hay alta probabilidad de que el botón se mueva ventana
        if random.random() < 0.8:
            self.evade_window(jitter=120)

    def on_send_mouse_click(self, event):
        # interceptar clicks del ratón: mover antes de que se registre el click
        self.evade_window(jitter=160)
        return "break"  # evita que el click active el botón

    def evade_window(self, jitter=100):
        # desplazar la ventana una cantidad aleatoria, dentro de la pantalla
        dx = random.randint(-jitter, jitter)
        dy = random.randint(-jitter, jitter)
        new_x = max(0, min(self.screen_w - WINDOW_W, int(self.x + dx)))
        new_y = max(0, min(self.screen_h - WINDOW_H, int(self.y + dy)))
        self.x = new_x
        self.y = new_y
        geom = f"{WINDOW_W}x{WINDOW_H}+{self.x}+{self.y}"
        try:
            self.root.geometry(geom)
        except tk.TclError:
            pass

    def on_try_quit(self):
        # no cierra: instruye al usuario para escribir la palabra mágica
        self.reply_label.configure(text="Si quieres cerrar, escríbeme 'vete' (o algo similar) y presiona Enviar.")
        self.entry.focus()

    def on_wm_close(self):
        # manejador para la X de la ventana: no cerrar, pedir 'vete'
        # reutiliza el mismo mensaje que on_try_quit
        try:
            self.reply_label.configure(text="La ventana no se cierra con la X. Así no se hacen las cosas...")
            self.entry.focus()
        except Exception:
            # si aún no está listo el UI, simplemente ignorar y no cerrar
            pass

    def is_quit_command(self, text):
        t = text.lower().strip()
        # aceptar variantes simples
        checks = ["vete", "vete ya", "vamonos", "vámonos", "lárgate", "vete por favor", "vete ahora", "vete, por favor"]
        for c in checks:
            if c in t:
                return True
        # también si la palabra sola aparece
        tokens = [w.strip(".,!?;:") for w in t.split()]
        if "vete" in tokens or "lárgate" in tokens or "vámonos" in tokens or "vamonos" in tokens:
            return True
        return False

if __name__ == "__main__":
    root = tk.Tk()
    app = MareadoApp(root)
    root.mainloop()
