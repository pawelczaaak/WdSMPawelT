import tkinter as tk
import random
import matplotlib.pyplot as plt


class BaseStationSimulator:
    def __init__(self, root):
        self.root = root
        self.root.title("symulator stacji bazowej")

        self.params = {
            "liczba kanałów (S)": tk.IntVar(value=5),
            "lambda - zgloszenia": tk.DoubleVar(value=0.5),
            "N śr. czas rozmowy": tk.DoubleVar(value=10.0),
            "sigma - odchylenie std": tk.DoubleVar(value=2.0),
            "min czas rozmowy": tk.IntVar(value=2),
            "max czas rozmowy": tk.IntVar(value=30),
            "pojemnosc kolejki": tk.IntVar(value=10),
            "czas symulacji (s)": tk.IntVar(value=100)
        }

        self.is_running = False
        self.current_time = 0
        self.channels = []
        self.queue = []

        self.history_rho = []
        self.history_Q = []
        self.history_W = []
        self.cumulative_utilization = 0
        self.cumulative_Q = 0
        self.total_wait_time = 0
        self.finished_wait_calls = 0

        self.setup_ui()

    def setup_ui(self):
        frame_inputs = tk.LabelFrame(self.root, text="parametry symulacji", padx=10, pady=10)
        frame_inputs.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        row = 0
        for label_text, var in self.params.items():
            tk.Label(frame_inputs, text=label_text).grid(row=row, column=0, sticky="w")
            tk.Entry(frame_inputs, textvariable=var, width=10).grid(row=row, column=1, pady=2)
            row += 1

        self.btn_start = tk.Button(frame_inputs, text="start symulacji", command=self.start_simulation, bg="lightgreen")
        self.btn_start.grid(row=row, column=0, columnspan=2, pady=15, sticky="we")

        frame_visuals = tk.LabelFrame(self.root, text="podglad stacji bazowej", padx=10, pady=10)
        frame_visuals.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.lbl_time = tk.Label(frame_visuals, text="czas: 0 s", font=("Arial", 14, "bold"))
        self.lbl_time.pack(anchor="w")

        self.canvas = tk.Canvas(frame_visuals, height=150, bg="white")
        self.canvas.pack(fill=tk.X, pady=10)

        self.lbl_stats = tk.Label(frame_visuals,
                                  text="obsluzone: 0 | srednia kolejka (Q): 0.0 | sredni czas oczekiwania (W): 0.0 s",
                                  justify=tk.LEFT)
        self.lbl_stats.pack(anchor="w")

    def generate_call_duration(self):
        N = self.params["N śr. czas rozmowy"].get()
        sigma = self.params["sigma - odchylenie std"].get()
        min_val = self.params["min czas rozmowy"].get()
        max_val = self.params["max czas rozmowy"].get()

        duration = random.gauss(N, sigma)
        duration = max(min_val, min(max_val, int(duration)))
        return duration

    def start_simulation(self):
        if self.is_running:
            return

        self.is_running = True
        self.current_time = 0
        self.handled_calls = 0

        self.history_rho = []
        self.history_Q = []
        self.history_W = []
        self.cumulative_utilization = 0
        self.cumulative_Q = 0
        self.total_wait_time = 0
        self.finished_wait_calls = 0

        num_channels = self.params["liczba kanałów (S)"].get()
        self.channels = [0] * num_channels
        self.queue = []

        lam_param = self.params["lambda - zgloszenia"].get()
        max_time = self.params["czas symulacji (s)"].get()

        self.arrival_intervals = []
        self.call_durations = []

        total_generated_time = 0
        while total_generated_time <= max_time + 10:
            interval = random.expovariate(lam_param)
            self.arrival_intervals.append(interval)
            total_generated_time += interval

            self.call_durations.append(self.generate_call_duration())

        self.wyniki_plik = open("wyniki.txt", "w", encoding="utf-8")
        self.wyniki_plik.write("Parametry symulacji\n")
        for key, var in self.params.items():
            self.wyniki_plik.write(f"{key}: {var.get()}\n")
        self.wyniki_plik.write("\nczas(s)\trho\tQ\tW\n")

        self.btn_start.config(state=tk.DISABLED)
        self.run_step()

    def run_step(self):
        if not self.is_running:
            return

        max_time = self.params["czas symulacji (s)"].get()
        self.current_time += 1

        for i in range(len(self.channels)):
            if self.channels[i] > 0:
                self.channels[i] -= 1
                if self.channels[i] == 0:
                    self.handled_calls += 1

        k = 0
        sum_lam = 0.0
        while len(self.arrival_intervals) > k:
            if sum_lam + self.arrival_intervals[k] <= 1.0:
                sum_lam += self.arrival_intervals[k]
                k += 1
            else:
                break

        new_calls = []
        for _ in range(k):
            self.arrival_intervals.pop(0)
            dur = self.call_durations.pop(0)
            new_calls.append(dur)

        if len(self.arrival_intervals) > 0:
            self.arrival_intervals[0] -= (1.0 - sum_lam)

        max_queue = self.params["pojemnosc kolejki"].get()

        for call_dur in new_calls:
            if 0 in self.channels:
                free_index = self.channels.index(0)
                self.channels[free_index] = call_dur
            else:
                if len(self.queue) < max_queue:
                    self.queue.append({'duration': call_dur, 'wait_time': 0})

        for q_item in self.queue:
            q_item['wait_time'] += 1

        while self.queue and 0 in self.channels:
            free_index = self.channels.index(0)
            call = self.queue.pop(0)
            self.channels[free_index] = call['duration']

            self.total_wait_time += call['wait_time']
            self.finished_wait_calls += 1

        num_channels = self.params["liczba kanałów (S)"].get()
        busy_channels = sum(1 for c in self.channels if c > 0)

        self.cumulative_utilization += (busy_channels / num_channels)
        current_rho = self.cumulative_utilization / self.current_time

        self.cumulative_Q += len(self.queue)
        current_Q = self.cumulative_Q / self.current_time

        current_W = self.total_wait_time / self.finished_wait_calls if self.finished_wait_calls > 0 else 0.0

        self.history_rho.append(current_rho)
        self.history_Q.append(current_Q)
        self.history_W.append(current_W)

        self.wyniki_plik.write(f"{self.current_time}\t{current_rho:.4f}\t{current_Q:.4f}\t{current_W:.4f}\n")

        self.update_ui(current_rho, current_Q, current_W)

        if self.current_time >= max_time:
            self.is_running = False
            self.btn_start.config(state=tk.NORMAL)
            self.wyniki_plik.close()
            self.show_plots()
        else:
            self.root.after(100, self.run_step)

    def update_ui(self, rho, Q, W):
        self.lbl_time.config(text=f"czas: {self.current_time} / {self.params['czas symulacji (s)'].get()} s")

        self.lbl_stats.config(
            text=f"obsluzone: {self.handled_calls} | srednia kolejka (Q): {Q:.2f} | sredni czas oczek. (W): {W:.2f} s")

        self.canvas.delete("all")
        c_width = 40
        spacing = 10
        x_start = 10

        for i, time_left in enumerate(self.channels):
            x = x_start + i * (c_width + spacing)
            color = "red" if time_left > 0 else "lightgrey"
            self.canvas.create_rectangle(x, 20, x + c_width, 100, fill=color, outline="black")

            text = f"{time_left}s" if time_left > 0 else "WOLNY"
            self.canvas.create_text(x + c_width / 2, 60, text=text, font=("Arial", 8, "bold"),
                                    fill="white" if time_left > 0 else "black")
            self.canvas.create_text(x + c_width / 2, 110, text=f"kanal {i + 1}")

        self.canvas.create_text(x_start, 140, text=f"oczekujacy w kolejce: {len(self.queue)}", anchor="w",
                                font=("Arial", 10, "italic"))

    def show_plots(self):
        czas_os_x = list(range(1, len(self.history_rho) + 1))

        plt.figure(figsize=(10, 8))
        plt.suptitle("wyniki symulacji", fontsize=16)

        plt.subplot(3, 1, 1)
        plt.plot(czas_os_x, self.history_rho, color='blue')
        plt.title('intensywnosc ruchu (rho)')
        plt.ylabel('rho')
        plt.grid(True)

        plt.subplot(3, 1, 2)
        plt.plot(czas_os_x, self.history_Q, color='red')
        plt.title('sr dlugosc kolejki (Q)')
        plt.ylabel('Q')
        plt.grid(True)

        plt.subplot(3, 1, 3)
        plt.plot(czas_os_x, self.history_W, color='green')
        plt.title('sr czas oczekiwania (W)')
        plt.xlabel('czas (s)')
        plt.ylabel('W (s)')
        plt.grid(True)

        plt.tight_layout()
        plt.show()


if __name__ == "__main__":
    root = tk.Tk()
    app = BaseStationSimulator(root)
    root.mainloop()