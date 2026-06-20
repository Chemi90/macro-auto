import tkinter as tk
from tkinter import messagebox
import time
import threading
import random
from pynput import mouse, keyboard
from pynput.mouse import Button, Controller as MouseController
from pynput.keyboard import Controller as KeyboardController, Key

class MacroRecorder:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Macro Auto-Minimizable")
        self.root.geometry("320x315")
        self.root.attributes("-topmost", True)

        self.events = []
        self.is_recording = False
        self.is_playing = False
        self.start_time = 0
        
        self.mouse_ctrl = MouseController()
        self.kb_ctrl = KeyboardController()

        # Interfaz
        self.lbl_status = tk.Label(self.root, text="Estado: Listo", font=("Arial", 10, "bold"))
        self.lbl_status.pack(pady=10)

        self.btn_record = tk.Button(self.root, text="🔴 Empezar a Grabar", command=self.start_recording, width=25, bg="lightgreen")
        self.btn_record.pack(pady=5)

        self.btn_stop_rec = tk.Button(self.root, text="⏹️ Parar Grabación", command=self.stop_recording, width=25, state=tk.DISABLED)
        self.btn_stop_rec.pack(pady=5)

        self.btn_play = tk.Button(self.root, text="▶️ Reproducir (Minimizar)", command=self.play_macro, width=25, bg="lightblue")
        self.btn_play.pack(pady=5)

        self.btn_stop_play = tk.Button(self.root, text="🛑 Detener (ESC)", command=self.stop_playback, width=25, bg="orange", state=tk.DISABLED)
        self.btn_stop_play.pack(pady=5)

        validate_numbers = (self.root.register(self.only_numbers), "%P")
        self.interval_frame = tk.Frame(self.root)
        self.interval_frame.pack(pady=10)

        tk.Label(self.interval_frame, text="Intervalo aleatorio (seg)").grid(row=0, column=0, columnspan=4, pady=(0, 4))
        tk.Label(self.interval_frame, text="Min").grid(row=1, column=0, padx=(0, 4))
        self.entry_min_delay = tk.Entry(self.interval_frame, width=6, justify="center", validate="key", validatecommand=validate_numbers)
        self.entry_min_delay.insert(0, "1")
        self.entry_min_delay.grid(row=1, column=1, padx=(0, 10))

        tk.Label(self.interval_frame, text="Max").grid(row=1, column=2, padx=(0, 4))
        self.entry_max_delay = tk.Entry(self.interval_frame, width=6, justify="center", validate="key", validatecommand=validate_numbers)
        self.entry_max_delay.insert(0, "9")
        self.entry_max_delay.grid(row=1, column=3)

        # Listener global para la tecla ESC (Emergencia)
        self.esc_listener = keyboard.Listener(on_press=self.check_esc)
        self.esc_listener.start()

    def only_numbers(self, value):
        return value == "" or value.isdigit()

    def get_delay_interval(self):
        min_text = self.entry_min_delay.get()
        max_text = self.entry_max_delay.get()

        if not min_text or not max_text:
            messagebox.showwarning("Aviso", "Pon un minimo y un maximo para el intervalo.")
            return None

        min_delay = int(min_text)
        max_delay = int(max_text)

        if min_delay > max_delay:
            messagebox.showwarning("Aviso", "El minimo no puede ser mayor que el maximo.")
            return None

        return min_delay, max_delay

    def set_interval_controls(self, state):
        self.entry_min_delay.config(state=state)
        self.entry_max_delay.config(state=state)

    def check_esc(self, key):
        if key == keyboard.Key.esc:
            if self.is_playing:
                self.root.after(0, self.stop_playback)

    def start_recording(self):
        self.events = []
        self.is_recording = True
        self.start_time = time.time()
        self.lbl_status.config(text="GRABANDO...", fg="red")
        self.btn_record.config(state=tk.DISABLED)
        self.btn_stop_rec.config(state=tk.NORMAL)
        self.btn_play.config(state=tk.DISABLED)
        
        self.mouse_listener = mouse.Listener(on_click=self.on_click, on_move=self.on_move, on_scroll=self.on_scroll)
        self.kb_listener = keyboard.Listener(on_press=self.on_press)
        self.mouse_listener.start()
        self.kb_listener.start()

    def stop_recording(self):
        self.is_recording = False
        if hasattr(self, 'mouse_listener'): self.mouse_listener.stop()
        if hasattr(self, 'kb_listener'): self.kb_listener.stop()
        
        # Eliminar clics accidentales en el botón "Parar"
        while self.events and (self.events[-1]['type'] == 'click' or self.events[-1]['type'] == 'key'):
            # Si el último evento fue soltar el clic o pulsar una tecla, lo quitamos
            self.events.pop()

        self.lbl_status.config(text="Grabación guardada", fg="green")
        self.btn_record.config(state=tk.NORMAL)
        self.btn_stop_rec.config(state=tk.DISABLED)
        self.btn_play.config(state=tk.NORMAL)

    def on_move(self, x, y):
        if self.is_recording:
            self.events.append({'type': 'move', 'time': time.time() - self.start_time, 'pos': (x, y)})

    def on_click(self, x, y, button, pressed):
        if self.is_recording:
            self.events.append({'type': 'click', 'time': time.time() - self.start_time, 'pos': (x, y), 'button': button, 'pressed': pressed})

    def on_scroll(self, x, y, dx, dy):
        if self.is_recording:
            self.events.append({'type': 'scroll', 'time': time.time() - self.start_time, 'pos': (x, y), 'dx': dx, 'dy': dy})

    def on_press(self, key):
        if self.is_recording:
            self.events.append({'type': 'key', 'time': time.time() - self.start_time, 'key': key})

    # --- Reproducción ---
    def play_macro(self):
        if not self.events:
            messagebox.showwarning("Aviso", "No hay nada grabado.")
            return

        delay_interval = self.get_delay_interval()
        if delay_interval is None:
            return

        min_delay, max_delay = delay_interval
        self.is_playing = True
        self.lbl_status.config(text="REPRODUCIENDO...", fg="blue")
        self.btn_play.config(state=tk.DISABLED)
        self.btn_record.config(state=tk.DISABLED)
        self.btn_stop_play.config(state=tk.NORMAL)
        self.set_interval_controls(tk.DISABLED)

        # --- AQUÍ SE MINIMIZA ---
        self.root.iconify()

        def run_loop():
            while self.is_playing:
                delay_seconds = random.randint(min_delay, max_delay)
                self.root.after(0, lambda seconds=delay_seconds: self.lbl_status.config(text=f"Esperando {seconds}s...", fg="blue"))

                wait_start = time.time()
                while self.is_playing and time.time() - wait_start < delay_seconds:
                    time.sleep(0.1)

                if not self.is_playing:
                    break

                self.root.after(0, lambda: self.lbl_status.config(text="REPRODUCIENDO...", fg="blue"))
                start_cycle = time.time()
                for event in self.events:
                    if not self.is_playing: break
                    
                    target_time = event['time']
                    current_elapsed = time.time() - start_cycle
                    if target_time > current_elapsed:
                        time.sleep(target_time - current_elapsed)
                    
                    try:
                        if event['type'] == 'move':
                            self.mouse_ctrl.position = event['pos']
                        elif event['type'] == 'click':
                            self.mouse_ctrl.position = event['pos']
                            if event['pressed']: self.mouse_ctrl.press(event['button'])
                            else: self.mouse_ctrl.release(event['button'])
                        elif event['type'] == 'scroll':
                            self.mouse_ctrl.scroll(event['dx'], event['dy'])
                        elif event['type'] == 'key':
                            self.kb_ctrl.press(event['key'])
                            self.kb_ctrl.release(event['key'])
                    except:
                        pass
                
                time.sleep(0.2) # Pausa mínima entre ciclos

        threading.Thread(target=run_loop, daemon=True).start()

    def stop_playback(self):
        self.is_playing = False
        # --- AQUÍ SE RESTAURA LA VENTANA ---
        self.root.deiconify()
        self.lbl_status.config(text="Reproducción detenida", fg="black")
        self.btn_play.config(state=tk.NORMAL)
        self.btn_record.config(state=tk.NORMAL)
        self.btn_stop_play.config(state=tk.DISABLED)
        self.set_interval_controls(tk.NORMAL)

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = MacroRecorder()
    app.run()
