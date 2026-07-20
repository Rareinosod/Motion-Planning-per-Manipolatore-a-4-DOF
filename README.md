# Motion-Planning-per-Manipolatore-a-4-DOF

Progettazione cinematica e controllo di un braccio robotico a 4 gradi di libertà, con architettura software interamente in Python. 

Il progetto si concentra su:
* Implementazione di cinematica diretta e inversa tramite controllo del moto con Jacobiano pseudoinverso.
* Sviluppo di un algoritmo di Obstacle Avoidance per traiettorie curve in spazi operativi, sfruttando la ridondanza cinematica del manipolatore.

---

## Architettura del Sistema e Descrizione dei Moduli

Di seguito i moduli software sviluppati per la simulazione e il controllo del braccio robotico:

### 1. Controllo EV3 in Spazio Operativo (`main.py`)
* **Funzione principale:** Script di controllo per movimentare il manipolatore lungo una traiettoria desiderata nello spazio operativo.
* **Dettagli tecnici:** Applica l'inversione cinematica calcolata tramite la pseudoinversa di Moore-Penrose, traducendo i punti cartesiani (pianificati tramite interpolazione polinomiale) in rotazioni articolari.

### 2. Analisi Dinamica Simbolica (`directDynamicModel.ipynb`)
* **Funzione principale:** Calcolo puramente analitico e formale del modello dinamico del robot.
* **Dettagli tecnici:** Ricava le equazioni differenziali del moto e le matrici fondamentali (Inerzia, Coriolis, Gravità) utilizzando il calcolo simbolico (SymPy), calcolando i centri di massa e i tensori di inerzia tramite le matrici di Denavit-Hartenberg.

### 3. Valutazione Spazio di Lavoro e Cinematica Diretta (`plot_workspace.py`)
* **Funzione principale:** Generazione grafica 3D e 2D del robot e del volume di spazio raggiungibile dall'End-Effector (Workspace).
* **Dettagli tecnici:** Valida il modello cinematico diretto derivato dai parametri DH e discretizza lo spazio di lavoro spazzolando le variabili di giunto.

### 4. Sintesi della Funzione di Costo Ostacolo (`funzionale_ostacolo.py`)
* **Funzione principale:** Definizione matematica di un ostacolo e generazione del funzionale di costo dipendente dalla configurazione del robot.
* **Dettagli tecnici:** Calcola il gradiente della distanza tra il robot e l'ostacolo. Serializza l'espressione in una funzione ottimizzata (es. `derivata_q2_function.pkl`) per l'utilizzo in tempo reale.

### 5. Simulazione Offline Obstacle Avoidance (`simulazione.py`)
* **Funzione principale:** Framework di simulazione che confronta l'inversione cinematica classica con quella dotata di risoluzione della ridondanza per l'aggiramento ostacoli.
* **Dettagli tecnici:** Implementa la legge di controllo del gradiente proiettato nello spazio nullo dello Jacobiano. Mostra l'animazione 3D in cui il braccio riorganizza la propria postura per schivare l'ostacolo senza alterare la traiettoria dell'End-Effector.
