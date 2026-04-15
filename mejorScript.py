import tkinter as tk
from tkinter import messagebox
import time
import threading
from pynput import mouse, keyboard
from pynput.mouse import Button, Controller as MouseController
from pynput.keyboard import Controller as KeyboardController, Key

class MacroRecorder:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Macro Auto-Minimizable")
        self.root.geometry("300x250")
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

        # Listener global para la tecla ESC (Emergencia)
        self.esc_listener = keyboard.Listener(on_press=self.check_esc)
        self.esc_listener.start()

    def check_esc(self, key):
        if key == keyboard.Key.esc:
            if self.is_playing:
                self.stop_playback()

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

        self.is_playing = True
        self.lbl_status.config(text="REPRODUCIENDO...", fg="blue")
        self.btn_play.config(state=tk.DISABLED)
        self.btn_record.config(state=tk.DISABLED)
        self.btn_stop_play.config(state=tk.NORMAL)

        # --- AQUÍ SE MINIMIZA ---
        self.root.iconify()

        def run_loop():
            while self.is_playing:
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

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = MacroRecorder()
    app.run()