# Motion Planning & Controllo Cinematico per Manipolatore a 4-DOF
### Risoluzione della Ridondanza nello Spazio Nullo dello Jacobiano, Obstacle Avoidance Analitico e Validazione Sperimentale su Piattaforma Meccatronica

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python)](https://www.python.org/)
[![SymPy](https://img.shields.io/badge/Calcolo%20Simbolico-SymPy-darkgreen.svg)](https://www.sympy.org/)
[![Control](https://img.shields.io/badge/Controllo-CLIK%20%26%20Spazio%20Nullo-orange.svg)](#cinematica-differenziale-e-algoritmo-clik)
[![Hardware](https://img.shields.io/badge/Hardware-Manipolatore%204--DOF%20%28Catena%20RRRR%29-red.svg)](#piattaforma-meccatronica-hardware-e-controllo-embedded)
[![Target](https://img.shields.io/badge/Embedded-Linux%20EV3dev%20ARM-lightgrey.svg?logo=linux)](#controllo-del-manipolatore-reale)
[![Licenza](https://img.shields.io/badge/Licenza-Progetto%20Accademico-blueviolet.svg)](#autore--crediti)

---

## Sommario Esecutivo

Questo repository racchiude l'architettura software e il framework matematico per la **modellazione cinematica**, la **pianificazione di traiettorie complesse 3D** (combinazione di segmenti lineari e archi di circonferenza) e il **controllo del moto ad anello chiuso** di un manipolatore seriale a 4 gradi di libertà (Catena articolata RRRR).

Il fulcro scientifico del progetto risiede nella **gestione della ridondanza cinematica intrinseca** ($n=4$ giunti per $m=3$ coordinate cartesiane di posizione dell'End-Effector, fornendo 1 grado di libertà interno). Attraverso la **proiezione nello Spazio Nullo dello Jacobiano** ($P = I - J^\dagger J$), il sistema ottimizza in tempo reale un funzionale secondario di **Obstacle Avoidance** derivato simbolicamente in forma analitica chiusa tramite **SymPy**:
* Il gomito del robot (Giunto 2) si riconfigura attivamente nello spazio per aggirare un ostacolo volumetrico tridimensionale, garantendo un clearance di sicurezza di oltre **$6\text{ cm}$** (a fronte di una penetrazione di **$-0.2\text{ cm}$** con inversione standard).
* L'End-Effector preserva matematicamente il tracking della traiettoria cartesiana desiderata con un errore massimo inferiore a **$0.75\text{ cm}$**.

Il sistema include la validazione su simulatore grafico tridimensionale e il deployment dell'architettura di controllo su una **piattaforma meccatronica reale** dotata di servomotori intelligenti, feedback da encoder ottici in quadratura e controllore embedded Linux ARM (`ev3dev2`).

---

## Architettura di Controllo

```mermaid
flowchart TD
    subgraph TRAJ ["1. Pianificazione di Traiettoria 3D"]
        P_A["Punto Iniziale pA"] --> SEG["Tratto Lineare (Segmento)"]
        SEG --> ARC["Tratto Curvilineo (Arco di Circonferenza)"]
        ARC --> XD["Traiettoria Desiderata: xd(t), xdot_d(t)"]
    end

    subgraph CLIK ["2. Closed-Loop Inverse Kinematics (CLIK)"]
        XD --> ERR["Calcolo Errore Cartesiano: e = xd - x_ee"]
        ERR --> K_ERR["Termine Proporzionale: Ke * e"]
        K_ERR --> SUM_V["Velocità Riferimento: v = xdot_d + Ke * e"]
        SUM_V --> PINV["Inversione tramite Pseudoinversa: J^+ * v"]
    end

    subgraph NULLSPACE ["3. Risoluzione della Ridondanza (Spazio Nullo)"]
        OBS["Ostacolo 3D: p_obs"] --> FUNC["Funzione Obiettivo: w(q) = ||p2(q) - p_obs||^2"]
        FUNC --> GRAD["Gradiente Simbolico: dw/dq (SymPy)"]
        GRAD --> KA["Scalatura con Guadagno Ottimale: ka * grad(w)"]
        KA --> PROJ["Proiettore Spazio Nullo: (I - J^+ J) * ka * grad(w)"]
    end

    subgraph INTEGRATION ["4. Integrazione & Attuazione"]
        PINV --> SUM_Q["qdot = J^+ v + (I - J^+ J) ka grad(w)"]
        PROJ --> SUM_Q
        SUM_Q --> EULER["Integrazione Numerica di Eulero: q[k] = q[k-1] + qdot * dt"]
        EULER --> HW["Attuatori Meccatronici con Feedback Encoder"]
        HW --> FK["Cinematica Diretta: Calcolo Posizione Effettiva x_ee"]
        FK -.-> ERR
    end

    style TRAJ fill:#1e293b,stroke:#3b82f6,stroke-width:2px,color:#fff
    style CLIK fill:#0f172a,stroke:#06b6d4,stroke-width:2px,color:#fff
    style NULLSPACE fill:#1e1b4b,stroke:#8b5cf6,stroke-width:2px,color:#fff
    style INTEGRATION fill:#064e3b,stroke:#10b981,stroke-width:2px,color:#fff
```

---

## Modellazione Cinematica di Denavit-Hartenberg (D-H)

Il manipolatore è strutturato secondo la **Catena D** (4 giunti rotoidali in serie, RRRR). I parametri cinematici secondo la convenzione di Denavit-Hartenberg standard sono riassunti nella tabella seguente:

<p align="center">
  <img src="docs/assets/struttura_cinematica_dh.jpg" alt="Terne Denavit-Hartenberg su Manipolatore" width="600" />
  <br>
  <em>Figura 1: Piattaforma meccatronica con sovrapposte le terne di riferimento articolari Denavit-Hartenberg ($z_0..z_4, x_0..x_4$).</em>
</p>

### Tabella Parametri D-H

| Giunto ($i$) | Tipo | $a_i$ (Lunghezza Link) [cm] | $\alpha_i$ (Twist) [rad] | $d_i$ (Offset lungo $z$) [cm] | $\theta_i$ (Variabile) [rad] | Range Operativo Ammissibile [rad] |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **1** | Rotoidale | $9.5$ | $+\pi/2$ ($+90^\circ$) | $5.0$ | $\theta_1 = q_1$ | $[-2.35, +2.35]$ |
| **2** | Rotoidale | $1.8$ | $-\pi/2$ ($-90^\circ$) | $-3.5$ | $\theta_2 = q_2$ | $[-1.30, +1.30]$ |
| **3** | Rotoidale | $3.5$ | $+\pi/2$ ($+90^\circ$) | $2.0$ | $\theta_3 = q_3$ | $[-2.25, +2.25]$ |
| **4** | Rotoidale | $3.5$ | $0.0$ ($0^\circ$) | $3.2$ | $\theta_4 = q_4$ | $[-3.14, +3.14]$ |

> **Nota di Sicurezza Meccanica:** Ai limiti angolari teorici è stata applicata una riduzione del **6%** come margine di sicurezza per prevenire finecorsa meccanici e sovraccarichi di coppia sui motori.

### Matrice di Trasformazione Omogenea

Ciascuna trasformazione locale $T_{i}^{i-1}$ dalla terna $i-1$ alla terna $i$ è calcolata come:

$$
T_{i}^{i-1} = \begin{bmatrix}
\cos\theta_i & -\sin\theta_i \cos\alpha_i & \sin\theta_i \sin\alpha_i & a_i \cos\theta_i \\
\sin\theta_i & \cos\theta_i \cos\alpha_i & -\cos\theta_i \sin\alpha_i & a_i \sin\theta_i \\
0 & \sin\alpha_i & \cos\alpha_i & d_i \\
0 & 0 & 0 & 1
\end{bmatrix}
$$

La cinematica diretta complessiva dell'End-Effector rispetto alla base risulta:

$$
T_{ee}^0(q) = T_1^0(q_1) \cdot T_2^1(q_2) \cdot T_3^2(q_3) \cdot T_{ee}^3(q_4)
$$

---

## Pianificazione di Traiettoria nello Spazio Operativo 3D

La traiettoria nello spazio di lavoro cartesiano è definita da una composizione continua di due tratti geometrici distinti, per una durata temporale totale di **$T = 20.0\text{ s}$**:

<p align="center">
  <img src="docs/assets/spazio_lavoro_3d_e_ostacolo.png" alt="Spazio di Lavoro 3D e Ostacolo" width="750" />
  <br>
  <em>Figura 2: Nuvola di punti dello Spazio di Lavoro 3D (Workspace), ostacolo volumetrico cubico e traiettoria composita (segmento $p_A \to p_B$ e arco $p_B \to p_C$).</em>
</p>

1. **Tratto Lineare (Segmento $p_A \to p_B$):**
   - Dal punto iniziale $p_A = [18.3, 0.35, 7.0]\text{ cm}$ al punto intermedio $p_B = [18.3, -4.75, 7.0]\text{ cm}$.
   - Intervallo temporale: $t \in [0, 10]\text{ s}$.
   - Profilo di avanzamento polinomiale quintico a velocità e accelerazioni di frontiera nulle per garantire continuità di moto:

$$
s(t) = 10 \left(\frac{t}{T_1}\right)^3 - 15 \left(\frac{t}{T_1}\right)^4 + 6 \left(\frac{t}{T_1}\right)^5
$$

2. **Tratto Curvilineo (Arco di Circonferenza $p_B \to p_C$):**
   - Dal punto intermedio $p_B$ al punto finale $p_C = [18.3, -4.75, 9.0]\text{ cm}$.
   - Intervallo temporale: $t \in [10, 20]\text{ s}$.
   - Arco circolare sul piano cartesiano Y-Z di raggio $R = 1.0\text{ cm}$.

---

## Cinematica Differenziale e Algoritmo CLIK

La relazione tra la velocità nello spazio cartesiano $\dot{x}_{ee} \in \mathbb{R}^3$ e le velocità articolari $\dot{q} \in \mathbb{R}^4$ è retta dallo Jacobiano geometrico $J(q) \in \mathbb{R}^{3 \times 4}$:

$$
\dot{x}_{ee} = J(q) \dot{q}, \qquad J(q) = \frac{\partial x_{ee}(q)}{\partial q}
$$

Essendo il manipolatore **ridondante** per il task di posizionamento 3D ($n - m = 4 - 3 = 1$), la matrice Jacobiana è rettangolare. L'inversione cinematica sfrutta la **pseudoinversa destra di Moore-Penrose**:

$$
J^\dagger = J^T \left( J J^T \right)^{-1}
$$

Per compensare la deriva numerica derivante dall'integrazione discreta a tempo finito ($dt$), viene adottata la formulazione **CLIK (Closed-Loop Inverse Kinematics)** con guadagno di correzione proporzionale $K_e$:

$$
\dot{q} = J^\dagger \left( \dot{x}_d + K_e (x_d - x_{ee}) \right) + \left( I - J^\dagger J \right) \dot{q}_0
$$

dove:
- $e = x_d - x_{ee}$ è l'errore istantaneo di tracciamento cartesiano.
- $K_e = 0.5$ è la matrice diagonale dei guadagni proporzionali.
- $P = I - J^\dagger J \in \mathbb{R}^{4 \times 4}$ è l'operatore di **proiezione ortogonale sullo spazio nullo** di $J(q)$.
- $\dot{q}_0$ è una velocità di giunto arbitraria che non altera la velocità dell'End-Effector, in quanto:

$$
J(q) \cdot P \dot{q}_0 = J(q) \left( I - J^\dagger J \right) \dot{q}_0 = \left( J - J J^\dagger J \right) \dot{q}_0 = \mathbf{0}
$$

---

## Risoluzione della Ridondanza: Obstacle Avoidance Analitico

Lungo la traiettoria nominale del braccio è collocato un ostacolo cubico (centro in $p_{\text{obs}} = [11.5, 2.5, 5.0]\text{ cm}$, lato $0.5\text{ cm}$, raggio di ingombro $0.45\text{ cm}$).

<p align="center">
  <img src="docs/assets/confronto_distanza_ostacolo.png" alt="Confronto Distanza Ostacolo" width="850" />
  <br>
  <em>Figura 3: Distanza istantanea dei 4 giunti dall'ostacolo nel tempo: senza funzionale (linea blu) il Giunto 2 entra in collisione ($d < 0$ a $t \approx 3.5\text{ s}$); con funzionale di spazio nullo (linea rossa), la distanza minima supera i $6\text{ cm}$.</em>
</p>

### Formulazione del Funzionale di Costo
Dall'analisi cinematica, il **Giunto 2 ($p_2(q)$)** è il punto della struttura che rischia la collisione. L'obiettivo è massimizzare la distanza euclidea tra $p_2(q)$ e $p_{\text{obs}}$:

$$
w(q) = \| p_2(q) - p_{\text{obs}} \|^2
$$

Il vettore di riconfigurazione nello spazio nullo viene generato lungo la direzione di massima pendenza positiva del gradiente della funzione di costo:

$$
\dot{q}_0 = k_a \nabla_q w(q) = k_a \begin{bmatrix}
\frac{\partial w}{\partial q_1} \\
\frac{\partial w}{\partial q_2} \\
\frac{\partial w}{\partial q_3} \\
\frac{\partial w}{\partial q_4}
\end{bmatrix}
$$

Le derivate parziali analitiche esatte $\frac{\partial w}{\partial q_i}$ sono state calcolate simbolicamente tramite **SymPy** nello script `funzionale_ostacolo.py` e serializzate in memoria (`derivata_q2_function.pkl`) per consentire un'esecuzione istantanea ad ogni ciclo di controllo numerico.

### Tuning dei Guadagni Ottimali
Tramite una ricerca a griglia multidimensionale (`Calcolo_K_ottimali.py`), è stata identificata la coppia di parametri ottima:

$$
K_e = 0.5, \qquad k_a = 0.5
$$
Questo bilanciamento garantisce:
1. **Evitamento Totale dell'Ostacolo:** Clearance minima del gomito incrementata da $-0.2\text{ cm}$ (urto) a **$+6.1\text{ cm}$**.
2. **Precisione di Tracciamento Cartesiano:** L'errore dell'End-Effector resta confinato entro **$0.75\text{ cm}$** sul picco transitorio e si riannulla asintoticamente.

<p align="center">
  <img src="docs/assets/tracking_errore_cartesiano.png" alt="Tracking Cartesiano ed Errore" width="800" />
  <br>
  <em>Figura 4: Coordinate cartesiane simulate vs desiderate lungo X, Y, Z ed evoluzione temporale dell'errore euclideo di inseguimento con funzionale attivo.</em>
</p>

---

## Piattaforma Meccatronica Hardware e Controllo Embedded

La validazione sperimentale è stata condotta assemblando un manipolatore seriale reale conforme alla cinematica di progetto:

<p align="center">
  <img src="docs/assets/foto_manipolatore_reale.jpg" alt="Manipolatore Reale sul Banco di Lavoro" width="550" />
  <br>
  <em>Figura 5: Banco di prova meccatronico con manipolatore a 4-DOF, unità di controllo intelligente e servomotori digitali.</em>
</p>

### Specifiche Hardware e Sensoristica:
* **Attuazione Articolare:** 
  - 2 Servomotori EV3 Large (Giunto 1 di base e Giunto 2 di spalla per gestire coppie elevate).
  - 2 Servomotori EV3 Medium (Giunto 3 di gomito e Giunto 4 di polso per contenere l'inerzia distale).
* **Sensoristica di Feedback:** Encoder ottici integrati ad alta risoluzione in quadratura ($1^\circ$ di risoluzione angolare).
* **Unità di Controllo:** Intelligent Brick EV3 con processore ARM9 a 300 MHz e sistema operativo Linux embedded (`ev3dev2`).

### Architettura del Ciclo di Controllo (`main.py`)
Lo script esegue un loop a tempo discreto con compensazione del ritardo:
```python
# Ciclo discreto di controllo del manipolatore
while i < len(P_d):
    t_start = time.time()
    
    # 1. Lettura feedback encoder in tempo reale
    q_reale = [m1.position, m2.position, m3.position, m4.position]
    
    # 2. Inversione cinematica e proiezione nello spazio nullo
    qdot = J_dagger @ v_des + P_null @ (ka * dw_dq(*q))
    
    # 3. Aggiornamento posizione e comando ai motori
    q = q + qdot * dt
    m1.on_to_position(SpeedPercent(speed[0]), q_deg[0])
    
    # 4. Compensazione temporale del ciclo
    iteration_time = time.time() - t_start
    if iteration_time < dt:
        time.sleep(dt - iteration_time)
```

### Analisi del Jitter Temporale e Considerazioni di Real-Time
Nel report sperimentale è emerso che il tempo medio di calcolo di ciascuna iterazione ($t_{\text{calc}}$) sul processore ARM embedded talvolta superava il passo nominale $dt$, causando il salto della chiamata `time.sleep()`. Questa discrepanza ha portato l'esecuzione fisica della traiettoria da $20\text{ s}$ nominali a circa $10\text{ s}$ reali. L'analisi ha consentito di evidenziare in sede accademica la differenza critica tra un sistema operativo generico non-preemptive e un **Real-Time Operating System (RTOS)** deterministico con interrupt hard-real-time.

---

## Struttura del Repository

```
Motion-Planning-per-Manipolatore-a-4-DOF/
├── src/                               # Codice di controllo per l'hardware reale
│   ├── main.py                        # Script principale di controllo motori ed encoder
│   ├── stampadati.py                  # Utility per la lettura e formattazione dei log encoder
│   └── dati_encoder_reale.txt         # Dati grezzi acquisiti dagli encoder durante il test reale
├── simulation/                        # Framework di simulazione cinematica e ottimizzazione
│   ├── simulazione.py                 # Simulazione 3D e confronto con/senza spazio nullo
│   ├── funzionale_ostacolo.py         # Derivazione simbolica analitica del gradiente (SymPy)
│   ├── Calcolo_K_ottimali.py          # Grid search per la sintesi dei guadagni Ke e ka
│   └── derivata_q2_function.pkl       # Funzione compilata e serializzata del gradiente
├── kinematics/                        # Analisi cinematica e calcolo dinamico simbolico
│   ├── directDynamicModel.ipynb       # Notebook per le matrici dinamiche di Eulero-Lagrange
│   ├── plot_manipolatore_reale.py     # Script di visualizzazione geometrica del manipolatore
│   ├── plot_workspace_3d.py           # Discretizzazione volumetrica dello spazio di lavoro
│   └── plot_traiettoria.py            # Generazione dei grafici di traiettoria cartesiana
├── docs/
│   └── assets/                        # Schemi, grafici ad alta risoluzione e fotografie
│       ├── struttura_cinematica_dh.jpg
│       ├── spazio_lavoro_3d_e_ostacolo.png
│       ├── confronto_distanza_ostacolo.png
│       ├── tracking_errore_cartesiano.png
│       ├── range_angolari_giunti.png
│       ├── catena_cinematica_schema.png
│       └── foto_manipolatore_reale.jpg
├── requirements.txt                   # Dipendenze Python necessarie
├── .gitignore                         # Esclusioni Git standard per Python e cache
└── README.md                          # Documentazione tecnica approfondita
```

---

## Guida all'Installazione e all'Uso

### 1. Prerequisiti Software
Clonare il repository e installare le dipendenze in un ambiente virtuale Python:
```bash
git clone https://github.com/Rareinosod/Motion-Planning-per-Manipolatore-a-4-DOF.git
cd Motion-Planning-per-Manipolatore-a-4-DOF
python -m venv venv
source venv/bin/activate  # Su Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Esecuzione della Simulazione con Obstacle Avoidance
Per lanciare la simulazione tridimensionale e visualizzare l'animazione del robot che schiva l'ostacolo nello spazio nullo:
```bash
cd simulation
python simulazione.py
```

### 3. Rigenerazione Simbolica del Gradiente
Per ricalcolare analiticamente le derivate della funzione di costo e ricompilare il file `.pkl`:
```bash
python funzionale_ostacolo.py
```

### 4. Deploy su Manipolatore Reale
Caricare la cartella `src/` sul controller EV3 tramite SCP/SSH ed eseguire:
```bash
ssh robot@ev3dev.local
cd src
python3 main.py
```

---

## Autore & Crediti

Progetto individuale ideato, modellato e sviluppato da:
* **Alessandro Ronan Reinoso Dominguez**
* **Corso di Robotica Industriale e Medica**, Anno Accademico 2024/2025.

---
*Per domande, feedback o collaborazioni nel campo della cinematica dei manipolatori e del motion planning avanzato, visita [ronanreinoso.dev](https://porfolio-rard.web.app).*
