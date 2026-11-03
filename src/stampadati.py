import matplotlib.pyplot as plt
import numpy as np

# Inizializza liste vuote per i dati
time = []
q_des = [[] for _ in range(4)]
q_real = [[] for _ in range(4)]

# Leggi i dati dal file (in gradi)
with open('fie_dati_finale_AR.txt', 'r') as file:
    for line in file:
        parts = [p.strip() for p in line.strip().split(";") if p.strip()]
        if len(parts) < 9:
            continue  # salta righe incomplete
        try:
            # Rimuovi '<' se presente nel timestamp
            time.append(float(parts[0].lstrip('<')))
            for i in range(4):
                # Converti in radianti i valori desiderati e reali
                q_des[i].append(np.radians(float(parts[1 + i * 2])))
                q_real[i].append(np.radians(float(parts[2 + i * 2])))
        except ValueError as e:
            print(f"Errore di conversione nella riga: {line}")
            print(f"Dettaglio errore: {e}")
            continue

# Crea i plot
fig, axs = plt.subplots(4, 1, figsize=(10, 12), sharex=True)

for i in range(4):
    axs[i].plot(time, q_des[i], label=f'Giunto {i+1} desiderato (rad)', linestyle='--')
    axs[i].plot(time, q_real[i], label=f'Giunto {i+1} reale (rad)')
    axs[i].set_ylabel('Angolo (rad)')
    axs[i].legend()
    axs[i].grid(True)

axs[-1].set_xlabel('Tempo (s)')
plt.suptitle("Traiettorie in radianti dei giunti")
plt.tight_layout()
plt.show()
