import numpy as np
import matplotlib.pyplot as plt


# Lunghezze fisiche (in metri)
l1 = 5
l2 = 9.5
l3 = 3.5
l4 = 1.8
l5 = 2
l6 = 3.5
l7 = 3.2
l8 = 3.5

# Parametri DH
a = np.array([l2, l4, l6, l8])
d = np.array([l1, -l3, l5, l7])
alpha = np.array([np.pi/2, -np.pi/2, np.pi/2, 0.0])
q = np.array([0.0, 0.0, 0.0, 0.0])  # configurazione base

# Funzione trasformazione DH
def trasf_DH(d, a, alpha, theta):
    return np.array([
        [np.cos(theta), -np.sin(theta)*np.cos(alpha),  np.sin(theta)*np.sin(alpha), a*np.cos(theta)],
        [np.sin(theta),  np.cos(theta)*np.cos(alpha), -np.cos(theta)*np.sin(alpha), a*np.sin(theta)],
        [0.0,            np.sin(alpha),                np.cos(alpha),               d],
        [0.0,            0.0,                          0.0,                         1.0]
    ])

# Trasformazioni omogenee
T01 = trasf_DH(d[0], a[0], alpha[0], q[0])
T12 = trasf_DH(d[1], a[1], alpha[1], q[1])
T23 = trasf_DH(d[2], a[2], alpha[2], q[2])
T34 = trasf_DH(d[3], a[3], alpha[3], q[3])

# Composizione trasformazioni
T02 = T01 @ T12
T03 = T02 @ T23
T04 = T03 @ T34

# Origini dei frame
O0 = np.array([0, 0, 0, 1])
O1 = T01 @ np.array([0, 0, 0, 1])
O2 = T02 @ np.array([0, 0, 0, 1])
O3 = T03 @ np.array([0, 0, 0, 1])
O4 = T04 @ np.array([0, 0, 0, 1])  # end-effector

# Punti intermedi
P1 = np.array([0, 0, l1, 1])                            # lungo z0
P2 = O1 + np.array([0, l3, 0, 0])                       # lungo y0, cioè z1
P3 = T02 @ np.array([0, 0, l5, 1])                      # lungo z2
P4 = T03 @ np.array([0,0 ,l6, 1])                      # lungo z3

# Lista completa dei punti
punti = [O0, P1, O1, P2, O2, P3, O3, P4, O4]

# Colori per ogni tratto (l1-l8)
colori = ['red', 'red', 'blue', 'blue', 'green', 'green', 'violet', 'violet']

# Plot
fig = plt.figure(figsize=(8, 8))
ax = fig.add_subplot(111, projection='3d')

# Coordinate x, y, z
x = [p[0] for p in punti]
y = [p[1] for p in punti]
z = [p[2] for p in punti]

# Disegna i link con i colori associati
for i in range(len(punti) - 1):
    ax.plot([x[i], x[i+1]], [y[i], y[i+1]], [z[i], z[i+1]], lw=3, color=colori[i])

# Disegna solo i giunti (O0–O4) come punti neri
for i in [0, 2, 4, 6, 8]:
    ax.scatter(x[i], y[i], z[i], c='black', s=40)
    ax.text(x[i] + 0.002, y[i] + 0.002, z[i] + 0.002, f'O{i//2}', fontsize=10, fontweight='bold')

# Vista centrata
max_range = np.ptp([x, y, z])
mid_x = (max(x) + min(x)) / 2
mid_y = (max(y) + min(y)) / 2
mid_z = (max(z) + min(z)) / 2
ax.set_xlim(mid_x - max_range/2, mid_x + max_range/2)
ax.set_ylim(mid_y - max_range/2, mid_y + max_range/2)
ax.set_zlim(mid_z - max_range/2, mid_z + max_range/2)

# Etichette assi
ax.set_xlabel('X [cm]')
ax.set_ylabel('Y [cm]')
ax.set_zlabel('Z [cm]')
ax.set_title('Manipolatore reale')

plt.tight_layout()
plt.show()
