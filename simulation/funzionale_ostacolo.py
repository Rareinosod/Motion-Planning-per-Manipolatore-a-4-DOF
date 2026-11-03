import numpy as np
from sympy import symbols, cos, sin, Matrix, sqrt, simplify, lambdify, exp, Min
import dill

# Parametri DH
d = np.array([5.0, -3.5, 2.0, 3.2])
l = np.array([9.5, 1.8, 3.5, 3.5])
alpha = np.array([np.pi/2, -np.pi/2, np.pi/2, 0.0])

# Trasformazione DH simbolica
def trasf_DH_sym(a, alpha, d, theta):
    T = Matrix([
        [cos(theta), -sin(theta)*cos(alpha),  sin(theta)*sin(alpha), a*cos(theta)],
        [sin(theta),  cos(theta)*cos(alpha), -cos(theta)*sin(alpha), a*sin(theta)],
        [0,           sin(alpha),             cos(alpha),            d],
        [0,           0,                      0,                     1]
    ])
    return T

# Variabili simboliche
q1, q2, q3, q4 = symbols('q1 q2 q3 q4', real=True)
Q = Matrix([q1, q2, q3, q4])

# Parametri ostacolo
ostacolo = Matrix([11.5,2.5,5])
lato_cubo = 0.5
raggio = (lato_cubo / 2)+0.2


# Calcolo posizione giunto 1 simbolico
T01 = trasf_DH_sym(d[0], l[0], alpha[0], q1)
T12 = trasf_DH_sym(d[1], l[1], alpha[1], q2)
T23 = trasf_DH_sym(d[2], l[2], alpha[2], q3)
T3e = trasf_DH_sym(d[3], l[3], alpha[3], q4)

T02 = T01@T12
T03 = T02@T23
T0e = T03@T3e




p2 = Matrix([T02[0, 3], T02[1, 3], T02[2, 3]])

# Distanza effettiva dal bordo ostacolo
distanza = sqrt((p2[0] - ostacolo[0])**2 + (p2[1] - ostacolo[1])**2 + (p2[2] - ostacolo[2])**2) + raggio


# Funzione di costo w
w = (distanza)

print(w)

# Calcola le derivate parziali di w rispetto a ciascun q
W_q = []
for q in Q:
    W_q.append(simplify(w.diff(q)))

# W_q contiene le derivate di w rispetto a q1, q2, q3, q4
print(W_q[0]) #derivata parziale w rispetto q1
print(W_q[1]) #derivata parziale w rispetto q2
print(W_q[2]) #derivata parziale w rispetto q3
print(W_q[3]) #derivata parziale w rispetto q4

W_q_numpy = lambdify((Q),W_q, 'numpy')  

# Salvataggio funzione
with open('/Users/alessandro/Desktop/fine/derivata_q2_function.pkl', 'wb') as file:
    dill.dump(W_q_numpy, file)

print("✅ Funzionale  salvato correttamente.")
