import numpy as np
import matplotlib.pyplot as plt


# Definizione della funzione per calcolare la matrice di trasformazione omogenea
def trasf_DH(d, a, alpha, theta):
    """
    Calcola la matrice di trasformazione omogenea usando i parametri DH (Denavit-Hartenberg).
    
    Args:
        d (float): Traslazione lungo l'asse z.
        a (float): Traslazione lungo l'asse x.
        alpha (float): Rotazione intorno all'asse x.
        theta (float): Rotazione intorno all'asse z.
        
    Returns:
        np.array: Matrice di trasformazione omogenea 4x4.
    """
    # Creazione della matrice di trasformazione omogenea 4x4
    T = np.array([
        [np.cos(theta), -np.sin(theta)*np.cos(alpha), np.sin(theta)*np.sin(alpha), a*np.cos(theta)],
        [np.sin(theta), np.cos(theta)*np.cos(alpha), -np.cos(theta)*np.sin(alpha), a*np.sin(theta)],
        [0.0,           np.sin(alpha),               np.cos(alpha),               d],
        [0.0,           0.0,                         0.0,                         1.0]
    ])
    return T




#Parametri DH in cm

l = np.array([9.5,1.8,3.5,3.5])  #lunghezza link

q = np.array([0, 0,0,0])  # Angoli del primo e del secondo giunto

d = np.array([5.0,-3.5,2.0,3.2])  # Traslazione lungo z per i due giunti

alpha = np.array([np.pi/2, -np.pi/2, np.pi/2, 0.0]) # Rotazione lungo x per i due giunti





'''SPAZIO LAVORO 2d'''


for q0 in np.linspace(np.pi/4*3, -29*np.pi/36, 10): 
    for q1 in np.linspace(-5* np.pi/12, np.pi/5*2, 10):
        for q2 in np.linspace(-np.pi/18*13, np.pi/180*79, 10):
            for q3 in np.linspace(0, np.pi*2, 10):
                
                #print("q0 = ", q0, " q1 = ", q1,"q2 = ", q2,"q3 = ", q3)
        
                
                T01 = trasf_DH(d[0], l[0], alpha[0], q0)
                T12 = trasf_DH(d[1], l[1], alpha[1], q1)
                T23 = trasf_DH(d[2], l[2], alpha[2], q2)
                T3e = trasf_DH(d[3], l[3], alpha[3], q3)

                T02 = np.matmul(T01,T12)
                T03 = np.matmul(T02,T23)
                T0e = np.matmul(T03,T3e)
                
                pee = T0e[:3, 3]

        
        
        
                plt.plot(pee[0], pee[1], '.', ms = 5, c = 'orange')
    
# Imposta i limiti degli assi per il grafico
plt.xlim(-np.sum(l), np.sum(l))  # Limiti dell'asse x basati sulla somma delle lunghezze dei link
plt.ylim(-np.sum(l), np.sum(l))  # Limiti dell'asse y basati sulla somma delle lunghezze dei link

# Etichette degli assi
plt.xlabel("x [cm]", fontsize=20)  # Etichetta dell'asse x con dimensione font 20
plt.ylabel("y [cm]", fontsize=20)  # Etichetta dell'asse y con dimensione font 20
plt.title("Spazio di lavoro 2D del manipolatore")

# Aggiunta della griglia per migliorare la leggibilità
plt.grid()

# Mostra il grafico
plt.show()






'''SPAZIO LAVORO 3d'''


# Spazio di lavoro 3D
workspace = []

for q0 in np.linspace(np.pi/4*3, -29*np.pi/36, 10): 
    for q1 in np.linspace(-5* np.pi/12, np.pi/5*2, 10):
        for q2 in np.linspace(-np.pi/18*13, np.pi/180*79, 10):
            for q3 in np.linspace(0, np.pi*2, 10):
                
                T01 = trasf_DH(d[0], l[0], alpha[0], q0)
                T12 = trasf_DH(d[1], l[1], alpha[1], q1)
                T23 = trasf_DH(d[2], l[2], alpha[2], q2)
                T3e = trasf_DH(d[3], l[3], alpha[3], q3)

                T02 = np.matmul(T01, T12)
                T03 = np.matmul(T02, T23)
                T0e = np.matmul(T03, T3e)
                
                pee = T0e[:3, 3]  
                
                workspace.append(pee)

workspace = np.array(workspace)

# Visualizzazione 3D dello spazio di lavoro
fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')

ax.scatter(workspace[:, 0], workspace[:, 1], workspace[:, 2], c='orange', s=2, alpha=0.6)

# Etichette degli assi
ax.set_xlabel("X [cm]", fontsize=20)
ax.set_ylabel("Y [cm]", fontsize=20)
ax.set_zlabel("Z [cm]", fontsize=20)
ax.set_title("Spazio di lavoro 3D del manipolatore")

# Aggiunta della griglia
ax.grid()

plt.show()






T01 = trasf_DH(d[0], l[0], alpha[0], q[0])
T12 = trasf_DH(d[1], l[1], alpha[1], q[1])
T23 = trasf_DH(d[2], l[2], alpha[2], q[2])
T3e = trasf_DH(d[3], l[3], alpha[3], q[3])
T02 = np.matmul(T01,T12)
T03 = np.matmul(T02,T23)
T0e = np.matmul(T03,T3e)



'''
#verifica correttezza matrici 

R0e = T0e[:3, :3]  # Seleziona i primi 3x3 elementi dalla matrice T02

# Verifica della proprietà fondamentale delle matrici di rotazione: il determinante deve essere uguale a 1
det_R = np.linalg.det(R0e)  
print("Determinante di R0e:", det_R)

# Verifica della seconda proprietà delle matrici di rotazione: R*R^T = I
Re0 = np.transpose(R0e)  

I = np.matmul(R0e, Re0)  

print("Matrice identità I:", I)'''



'''grafico 2d posizione iniziale'''

# Creazione di una figura per il disegno del robot
fig = plt.figure(figsize=(3, 3))  # Imposta le dimensioni della figura in pollici (larghezza x altezza)

# Disegno dei link del robot:

# 1. Primo link: dalla base (0,0) alla posizione del primo giunto (T01[0,3], T01[1,3])
plt.plot([0., T01[0, 3]], [0., T01[1, 3]], c="red", lw=3)  # Linea rossa per il primo link

# 2. secondo link: dalla posizione del primo giunto (T01[0,3], T01[1,3]) alla posizione del secondo giunto (T02[0,3], T02[1,3])
plt.plot([T01[0, 3], T02[0, 3]], [T01[1, 3], T02[1, 3]], c="blue", lw=3)  # Linea blu per il secondo link

# 3. terzo link:dalla posizione del secondo giunto (T02[0,3], T02[1,3]) alla posizione del terzo giunto (T03[0,3], T03[1,3])
plt.plot([T02[0, 3], T03[0, 3]], [T02[1, 3], T03[1, 3]], c="green", lw=3)  # Linea blu per il terzo link


# 4. quarto link: dalla posizione del terzo giunto (T03[0,3], T03[1,3]) all'end-effector (T0e[0,3], T0e[1,3])
plt.plot([T03[0, 3], T0e[0, 3]], [T03[1, 3], T0e[1, 3]], c="violet", lw=3)  # Linea blu per il quarto link





# Disegno dei punti rappresentanti i giunti:

# 1. Punto base (0,0)
plt.plot(0., 0., '.', ms=10, c='black')  # Punto nero per la base

# 2. Punto del primo giunto
plt.plot(T01[0, 3], T01[1, 3], '.', ms=10, c='black')  # Punto nero per il primo giunto

# 3. Punto del secondo giunto
plt.plot(T02[0, 3], T02[1, 3], '.', ms=10, c='black')  # Punto nero per il secondo giunto

# 4. Punto del terzo giunto
plt.plot(T03[0, 3], T03[1, 3], '.', ms=10, c='black')  # Punto nero per il terzo giunto

# 5. Punto dell'end-effector
plt.plot(T0e[0, 3], T0e[1, 3], '.', ms=10, c='black')  # Punto nero per l'end-effector






# Imposta i limiti degli assi per il grafico
plt.xlim(-np.sum(l), np.sum(l)+3)  # Limiti dell'asse x basati sulla somma delle lunghezze dei link
plt.ylim(-np.sum(l), np.sum(l))  # Limiti dell'asse y basati sulla somma delle lunghezze dei link

# Etichette degli assi
plt.xlabel("x [cm]", fontsize=20)  # Etichetta dell'asse x con dimensione font 20
plt.ylabel("y [cm]", fontsize=20)  # Etichetta dell'asse y con dimensione font 20
plt.title("manipolatore semplificato 2D")

# Aggiunta della griglia per migliorare la leggibilità
plt.grid()

# Mostra il grafico
plt.show()



'''grafico 3d posizione iniziale'''


# Funzione per plottare il manipolatore in 3D
def plot_3d_manipolatore(T_matrici):
    fig = plt.figure(figsize=(8, 8))
    ax = fig.add_subplot(111, projection='3d')

    # Coordinate dei giunti
    x_points = [0.0]
    y_points = [0.0]
    z_points = [0.0]

    for T in T_matrici[1:]:
        x_points.append(T[0, 3])
        y_points.append(T[1, 3])
        z_points.append(T[2, 3])

    # Colori per ogni link come nel 2D
    colori_link = ["red", "blue", "green", "violet"]

    # Disegno dei link uno per uno
    for i in range(4):
        ax.plot(
            [x_points[i], x_points[i+1]],
            [y_points[i], y_points[i+1]],
            [z_points[i], z_points[i+1]],
            lw=3,
            c=colori_link[i]
        )

    # Disegno dei giunti
    for i in range(5):
        ax.plot([x_points[i]], [y_points[i]], [z_points[i]], '.', ms=10, c='black')
        ax.text(x_points[i] + 0.005, y_points[i] + 0.005, z_points[i] + 0.005, f'G{i+1}', fontsize=10, fontweight='bold')

    # Imposta i limiti centrati e scala uguale
    max_range = np.array([
        max(x_points) - min(x_points),
        max(y_points) - min(y_points),
        max(z_points) - min(z_points)
    ]).max() / 2.0

    mid_x = (max(x_points) + min(x_points)) * 0.5
    mid_y = (max(y_points) + min(y_points)) * 0.5
    mid_z = (max(z_points) + min(z_points)) * 0.5

    ax.set_xlim(mid_x - max_range, mid_x + max_range)
    ax.set_ylim(mid_y - max_range, mid_y + max_range)
    ax.set_zlim(mid_z - max_range, mid_z + max_range)

    # Etichette degli assi
    ax.set_xlabel('X [cm]', fontsize=14)
    ax.set_ylabel('Y [cm]', fontsize=14)
    ax.set_zlabel('Z [cm]', fontsize=14)
    ax.set_title('manipolatore semplificato 3D', fontsize=16)

    ax.grid()
    plt.show()


# ----- Chiamata della funzione -----

# Creo la lista delle matrici di trasformazione cumulative
T_matrici = [np.eye(4), T01, T02, T03, T0e]

# Chiamo il plot
plot_3d_manipolatore(T_matrici)





# Definisco il cubo con lato 2x2x2 centrato sull'ostacolo
ostacolo = np.array([11.5, 5.2,5])  # Coordinata fissa per l'ostacolo
lato_cubo = 0.5  # Lato del cubo

# I vertici del cubo
cubo_verts = np.array([
    [ostacolo[0] - lato_cubo/2, ostacolo[1] - lato_cubo/2, ostacolo[2] - lato_cubo/2],
    [ostacolo[0] + lato_cubo/2, ostacolo[1] - lato_cubo/2, ostacolo[2] - lato_cubo/2],
    [ostacolo[0] + lato_cubo/2, ostacolo[1] + lato_cubo/2, ostacolo[2] - lato_cubo/2],
    [ostacolo[0] - lato_cubo/2, ostacolo[1] + lato_cubo/2, ostacolo[2] - lato_cubo/2],
    [ostacolo[0] - lato_cubo/2, ostacolo[1] - lato_cubo/2, ostacolo[2] + lato_cubo/2],
    [ostacolo[0] + lato_cubo/2, ostacolo[1] - lato_cubo/2, ostacolo[2] + lato_cubo/2],
    [ostacolo[0] + lato_cubo/2, ostacolo[1] + lato_cubo/2, ostacolo[2] + lato_cubo/2],
    [ostacolo[0] - lato_cubo/2, ostacolo[1] + lato_cubo/2, ostacolo[2] + lato_cubo/2],
])



# Visualizzazione 3D dello spazio di lavoro
fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')

# Traccia i punti dello spazio di lavoro
ax.scatter(workspace[:, 0], workspace[:, 1], workspace[:, 2], c='g', s=2, alpha=0.6, label="Spazio di lavoro")

# Traccia il cubo dell'ostacolo (vertici del cubo)
for vertice in cubo_verts:
    ax.scatter(vertice[0], vertice[1], vertice[2], c='black', s=20)

# Aggiungi le linee che collegano i vertici del cubo per formare il cubo
# Definiamo le connessioni tra i vertici per formare il cubo
connessioni = [
    [0, 1], [1, 2], [2, 3], [3, 0],  # Parte inferiore del cubo
    [4, 5], [5, 6], [6, 7], [7, 4],  # Parte superiore del cubo
    [0, 4], [1, 5], [2, 6], [3, 7]   # Le 4 linee verticali
]

# Traccia le linee del cubo con spessore maggiore (linewidth=3)
for conn in connessioni:
    ax.plot([cubo_verts[conn[0]][0], cubo_verts[conn[1]][0]],
             [cubo_verts[conn[0]][1], cubo_verts[conn[1]][1]],
             [cubo_verts[conn[0]][2], cubo_verts[conn[1]][2]], c='r', linewidth=1)

# Etichette degli assi
ax.set_xlabel("X [cm]", fontsize=20)
ax.set_ylabel("Y [cm]", fontsize=20)
ax.set_zlabel("Z [cm]", fontsize=20)
ax.set_title("Spazio di lavoro 3D del manipolatore con Ostacolo")

# Aggiunta della griglia e legende
ax.grid()
ax.legend()

plt.show()


# Spazio di lavoro 2D
workspace1 = []

for q0 in np.linspace(np.pi/4*3, -29*np.pi/36, 10): 
    for q1 in np.linspace(-5* np.pi/12, np.pi/5*2, 10):
        for q2 in np.linspace(-np.pi/18*13, np.pi/180*79, 10):
            for q3 in np.linspace(0, np.pi*2, 10):
                
                T01 = trasf_DH(d[0], l[0], alpha[0], q0)
                T12 = trasf_DH(d[1], l[1], alpha[1], q1)
                T23 = trasf_DH(d[2], l[2], alpha[2], q2)
                T3e = trasf_DH(d[3], l[3], alpha[3], q3)

                T02 = np.matmul(T01, T12)
                T03 = np.matmul(T02, T23)
                T0e = np.matmul(T03, T3e)
                
                pee = T0e[:3, 3]
                workspace1.append(pee[:2])  # Solo x e y per la proiezione 2D

workspace1 = np.array(workspace1)

# Definisco il cubo con lato 2x2 centrato sull'ostacolo
ostacolo = np.array([10, 5])  # Coordinata fissa per l'ostacolo
lato_cubo = 0.5  # Lato del cubo

# I vertici del cubo (proiettato 2D)
cubo_verts = np.array([
    [ostacolo[0] - lato_cubo/2, ostacolo[1] - lato_cubo/2],
    [ostacolo[0] + lato_cubo/2, ostacolo[1] - lato_cubo/2],
    [ostacolo[0] + lato_cubo/2, ostacolo[1] + lato_cubo/2],
    [ostacolo[0] - lato_cubo/2, ostacolo[1] + lato_cubo/2]
])

# Visualizzazione 2D dello spazio di lavoro
plt.figure(figsize=(10, 8))

# Traccia i punti dello spazio di lavoro
plt.plot(workspace1[:, 0], workspace1[:, 1], '.', ms=5, c='k', label="Spazio di lavoro")

# Traccia il cubo dell'ostacolo (vertici del cubo)
for vertice in cubo_verts:
    plt.plot(vertice[0], vertice[1], 'black', markersize=3)  # vertici in rosso

# Aggiungi le linee che collegano i vertici del cubo per formare il cubo con spessore maggiore (linewidth=3)
for i in range(len(cubo_verts)):
    plt.plot([cubo_verts[i][0], cubo_verts[(i+1)%4][0]],  # connessione tra i vertici
             [cubo_verts[i][1], cubo_verts[(i+1)%4][1]], c='r', linewidth=1)

# Imposta i limiti degli assi per il grafico
plt.xlim(-np.sum(l), np.sum(l))  # Limiti dell'asse x basati sulla somma delle lunghezze dei link
plt.ylim(-np.sum(l), np.sum(l))  # Limiti dell'asse y basati sulla somma delle lunghezze dei link

# Etichette degli assi
plt.xlabel("x [cm]", fontsize=20)  # Etichetta dell'asse x con dimensione font 20
plt.ylabel("y [cm]", fontsize=20)  # Etichetta dell'asse y con dimensione font 20
plt.title("Spazio di lavoro 2D del manipolatore con Ostacolo")

# Aggiunta della griglia per migliorare la leggibilità
plt.grid()

# Mostra il grafico
plt.legend()
plt.show()