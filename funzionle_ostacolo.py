import numpy as np
import matplotlib.pyplot as plt
import dill


# Caricamento delle funzioni da un file utilizzando dill
with open('derivata_q2_function.pkl', 'rb') as file:
    dw_dq = dill.load(file)

# Verifica cosa contiene dw_dq
print(f'Contenuto di dw_dq: {type(dw_dq)}')  # Controlla che sia una funzione, non una lista

# Verifica se dw_dq è una lista
if isinstance(dw_dq, list):
    print('dw_dq è una lista di funzioni.')
    # Se è una lista, seleziona la funzione desiderata, ad esempio la prima funzione nella lista
    dw_dq = dw_dq[0]
    print(f'La funzione selezionata è: {dw_dq}')
    
else:
    print('dw_dq non è una lista, è di tipo:', type(dw_dq))


#----------------------------------    parametri   utili  -----------------------------------------------------------------------------------------------------------------------

#DH

d = np.array([5.0, -3.5, 2.0, 3.2])  # Traslazione lungo z per i giunti
l = np.array([9.5, 1.8, 3.5, 3.5])   # Lunghezza dei link
alpha = np.array([np.pi/2, -np.pi/2, np.pi/2, 0.0])  # Angoli di rotazione dei giunti



#----------------------------------    funzioni    -----------------------------------------------------------------------------------------------------------------------


# Funzione per calcolare le posizioni dei giunti e dell'end effector
def calculateJointPositions(q):
      
    T01 = trasf_DH(d[0], l[0], alpha[0], q[0])
    T12 = trasf_DH(d[1], l[1], alpha[1], q[1])
    T23 = trasf_DH(d[2], l[2], alpha[2], q[2])
    T3e = trasf_DH(d[3], l[3], alpha[3], q[3])

    T02 = np.matmul(T01, T12)
    T03 = np.matmul(T02, T23)
    T0e = np.matmul(T03, T3e)

    p0 = np.array([0.0, 0.0, 0.0])
    p1 = T01[:3, 3]
    p2 = T02[:3, 3]
    p3 = T03[:3, 3]
    pe = T0e[:3, 3]
      

    return np.array([p0, p1, p2, p3, pe])







 # Creazione della matrice di trasformazione omogenea
def trasf_DH(d, a, alpha, theta):
 
    T = np.array([
        [np.cos(theta), -np.sin(theta)*np.cos(alpha), np.sin(theta)*np.sin(alpha), a*np.cos(theta)],
        [np.sin(theta), np.cos(theta)*np.cos(alpha), -np.cos(theta)*np.sin(alpha), a*np.sin(theta)],
        [0.0,           np.sin(alpha),               np.cos(alpha),               d],
        [0.0,           0.0,                         0.0,                         1.0]
    ])
    return T



# Calcolo dello Jacobiano
def Jacobian(q):

    T01 = trasf_DH(d[0], l[0], alpha[0], q[0])
    T12 = trasf_DH(d[1], l[1], alpha[1], q[1])
    T23 = trasf_DH(d[2], l[2], alpha[2], q[2])
    T3e = trasf_DH(d[3], l[3], alpha[3], q[3])

    T02 = np.matmul(T01,T12)
    T03 = np.matmul(T02,T23)
    T0e = np.matmul(T03,T3e)

    z0=np.array([0,0,1])
    z1=T01[:3,2]
    z2 = T02[:3, 2]
    z3= T03[:3, 2]
  # Estrarre le posizioni

    p0=np.zeros(3)
    p1=T01[:3,3]
    p2=T02[:3,3]
    p3=T03[:3, 3]
    pe=T0e[:3, 3]

    J1=np.cross(z0,pe-p0)
    J2=np.cross(z1,pe-p1)
    J3=np.cross(z2, pe - p2)
    J4=np.cross(z3, pe - p3)


    J=np.vstack((J1,J2))
    J = np.vstack((J, J3))
    J = np.vstack((J, J4))
    J=J.T
    return J

#Algoritmi di inversione cinematica
def inverseKinematics(q, xd, xddot, k, method,ka):
    J=Jacobian(q)
    T01 = trasf_DH(d[0], l[0], alpha[0], q[0])
    T12 = trasf_DH(d[1], l[1], alpha[1], q[1])
    T23 = trasf_DH(d[2], l[2], alpha[2], q[2])
    T3e = trasf_DH(d[3], l[3], alpha[3], q[3])

    T02 = np.matmul(T01,T12)
    T03 = np.matmul(T02,T23)
    T0e = np.matmul(T03,T3e)




    x_ee=T0e[:3,3]
    e=xd-x_ee
   

    K=k*np.eye(3)

    if method=="inverse":
        Qdot=np.matmul(np.linalg.pinv(J),xddot+np.matmul(K,e))
  
    elif method=='inverse_redundant':
        P = (np.eye(4) - np.matmul(np.linalg.pinv(J), J))
        Qdot = np.matmul(np.linalg.pinv(J), xddot + np.matmul(K, e)) + ka * np.matmul(P, dw_dq(*q))
  

    return Qdot






#----------------------------------    traiettoria SO    -----------------------------------------------------------------------------------------------------------------------

#  segmento rettilineo nello spazio operativo
def cartesianPlanner(pi, pf, ti, tf, t):
    if t < ti:
        pd = pi
        pddot = np.zeros(3)  # essendo una posizione, devo mettere un vettore zero
    elif t < tf:
        A = np.array([[ti**3, ti**2, ti, 1],
                      [tf**3, tf**2, tf, 1],
                      [3*ti**2, 2*ti, 1, 0],
                      [3*tf**2, 2*tf, 1, 0]])
        b = np.array([[0], [np.linalg.norm(pf - pi)], [0], [0]])
        x = np.linalg.solve(A, b)

        s = x[0]*t**3 + x[1]*t**2 + x[2]*t + x[3]
        sdot = 3*x[0]*t**2 + 2*x[1]*t + x[2]

        pd = pi + s * (pf - pi) / np.linalg.norm(pf - pi)
        pdot = sdot * (pf - pi) / np.linalg.norm(pf - pi)
    else:
        pd = pf
        pddot = np.zeros(3)
    return pd, pdot


#  circonferenza nello spazio operativo
def CircumferencePlanner(p_i, p_f, C, z, t_i, t_f, t):
    r = np.linalg.norm(p_i - C)
    x1 = (p_i - C) / r
    y1 = np.cross(z, x1)
    R = np.column_stack((x1, y1, z))
    theta = np.arctan2(np.linalg.norm(np.cross(p_i - C, p_f - C)), np.dot(p_i - C, p_f - C))
    s_f = theta * r  # Lunghezza totale dell'arco

    A = np.array([
        [t_i**5, t_i**4, t_i**3, t_i**2, t_i, 1],
        [t_f**5, t_f**4, t_f**3, t_f**2, t_f, 1],
        [5*t_i**4, 4*t_i**3, 3*t_i**2, 2*t_i, 1, 0],
        [5*t_f**4, 4*t_f**3, 3*t_f**2, 2*t_f, 1, 0],
        [20*t_i**3, 12*t_i**2, 6*t_i, 2, 0, 0],
        [20*t_f**3, 12*t_f**2, 6*t_f, 2, 0, 0]
    ])
    b = np.array([0, s_f, 0, 0, 0, 0])
    c = np.linalg.solve(A, b)

    if t < t_i:
        pos_d = p_i
        pos_d_dot = np.zeros(len(p_i))
    elif t > t_f:
        pos_d = p_f
        pos_d_dot = np.zeros(len(p_i))
    else:
        s = c[0]*t**5 + c[1]*t**4 + c[2]*t**3 + c[3]*t**2 + c[4]*t + c[5]
        sdot = 5*c[0]*t**4 + 4*c[1]*t**3 + 3*c[2]*t**2 + 2*c[3]*t + c[4]
        p_p_s = np.array([r*np.cos(s/r), r*np.sin(s/r), 0])
        pos_d = C + np.dot(R, p_p_s)
        v = np.array([-sdot*np.sin(s/r), sdot*np.cos(s/r), 0])
        pos_d_dot = np.dot(R, v)
    
    return pos_d, pos_d_dot







#----------------------------------    main    -----------------------------------------------------------------------------------------------------------

if __name__ == '__main__':


    # Configurazione iniziale
    q0 = np.array([0, 0, 0, 0])  # Giunti iniziali


    p =calculateJointPositions(q0)

    p0=p[0]
    p1=p[1]
    p2=p[2]
    p3=p[3]
    pe=p[4] 

    # Impostiamo i punti di partenza, arrivo
    pa = pe  # Punto A (pa)
    pb = np.array([pa[0], pa[1]-5, pa[2]])  # Punto medio
    pc = np.array([pb[0], pb[1], pb[2]+2])  # Punto finale

    
    C = np.array([(pb[0] + pc[0]) / 2, (pb[1] + pc[1]) / 2, (pb[2] + pc[2]) / 2]) #centro circonferenza
    z = np.array([-1, 0, 0])  # Versore dell'asse di rotazione



    #ostacolo 3D

    ostacolo = np.array([11.5,2.5,5])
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

    print('Il pA ha coordinate :', pa)
    print('Il pB ha coordinate :', pb)
    print('Il pC ha coordinate :', pc)
    print('Il C ha coordinate :', C)
    print('coordinate del centro del ostacolo cubico :', ostacolo)
    

    #tempi
    ti = 0
    tf1 = 10
    tf2= 20
    dt = 0.1

    time1 = np.arange(ti, tf1, dt)  # Tempo per il segmento
    time2 = np.arange(tf1, tf2, dt)  # Tempo per la circonferenza
    time = np.arange(ti,tf2,dt)

   

  
    
 # Valore di posa e velocità all'istante iniziale
    Pd = np.zeros((len(time), 3))
    Pd[0, :] = pa
    Pdot = np.zeros((len(time), 3))
   

   # SEGMENTO
    Pd1 = np.zeros((len(time1) , 3))
    Pd1[0, :] = pa
    Pdot1 = np.zeros((len(time1) , 3))


    # CIRCONFERENZA
    Pd2 = np.zeros((len(time2) , 3))
    Pd2[0, :] = pb 
    Pdot2 = np.zeros((len(time2) , 3))
   

# SEGMENTO (pa -> pb)
    counter = 0   
    for t in time1:
        Pd1[counter, :], Pdot1[counter, :] = cartesianPlanner(pa, pb, ti, tf1, t)  # Segmento da pb a pc
        counter += 1


# CIRCONFERENZA (pb -> pc)
    counter = 0
    for t in time2:
        Pd2[counter, :], Pdot2[counter, :] = CircumferencePlanner(pb, pc, C, z, tf1, tf2, t)  # Circonferenza da pa a pb
        counter += 1


    Pd = np.vstack((Pd1, Pd2)) 
    Pdot = np.vstack((Pdot1, Pdot2))  



# ----------------------------------    ricerca congiunta di k e ka con vincolo su errore    -----------------------------------------------------------

error_threshold = 1  # Errore massimo ammesso in cm
best_distance = -np.inf
k_values = np.arange(0.01, 1.00, 0.01)  # k da 0.01 a 1.00 con passo 0.01
best_k = None
best_ka = None

for k in  k_values:
    for ka in range(1, 50):

        Qd_r = np.zeros((len(time), 4))
        Qdot_r = np.zeros((len(time), 4)) 
        Qd_r[0, :] = q0

        p_2_r = np.zeros((len(time), 3))
        pee_r = np.zeros((len(time), 3))
        p_2_r[0, :] = p2
        pee_r[0, :] = pa

        distanza_p2_ostacolo = np.zeros(len(time))
        distanza_p2_ostacolo[0] = 200

        errore_totale = 0
        distanza_minima = np.inf

        for i in range(1, len(time)):

            qdot_r = inverseKinematics(Qd_r[i-1,:], Pd[i,:], Pdot[i,:], k, 'inverse_redundant', ka)
            Qd_r[i,:] = Qd_r[i-1,:] + dt*qdot_r
            Qdot_r[i,:] = qdot_r

            p = calculateJointPositions(Qd_r[i, :])
            p_2_r[i, :] = p[2]    # giunto 1
            pee_r[i, :] = p[4]    # end-effector

            # ERRORE SULLA TRAIETTORIA
            err = np.linalg.norm(Pd[i, :] - pee_r[i, :])
            errore_totale += err

            # DISTANZA TRA GIUNTO 2 E OSTACOLO
            dist = np.linalg.norm(p_2_r[i, :] - ostacolo)
            distanza_p2_ostacolo[i] = dist
            if dist < distanza_minima:
                distanza_minima = dist

        errore_medio = errore_totale / len(time)

        print(f'✔️ OK: k = {k:.3f}, ka = {ka} | errore = {errore_medio:.2f} cm | distanza p2-ostacolo = {distanza_minima:.2f} cm')

  


        # Se l'errore è entro il limite, valuta la distanza
        if errore_medio <= error_threshold:
            if distanza_minima > best_distance:
                best_distance = distanza_minima
                best_k = k
                best_ka = ka
        else:
            print(f'❌ SKIP: k = {k:.3f}, ka = {ka} | errore = {errore_medio:.2f} cm (oltre soglia)')     


print("=== RISULTATI OTTIMI ===")
if best_k is not None:
    print(f'Miglior coppia trovata -> k = {best_k}, ka = {best_ka}')
    print(f'Distanza minima tra giunto 2 e ostacolo: {best_distance:.2f} cm')
else:
    print("Nessuna combinazione (k, ka) soddisfa il vincolo di errore massimo di 1 cm.")



#codice alessandro reinoso 2025