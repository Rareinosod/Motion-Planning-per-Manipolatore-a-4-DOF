import numpy as np
import matplotlib.pyplot as plt
import dill


# Caricamento delle funzioni da un file utilizzando dill
with open('derivata_q2_function.pkl', 'rb') as file:
    dw_dq = dill.load(file)


# Verifica se dw_dq è una lista
if isinstance(dw_dq, list):
    print('dw_dq è una lista di funzioni.')
    # Se è una lista, seleziona la funzione desiderata, ad esempio la prima funzione nella lista
    dw_dq = dw_dq[0]
    print(f'La funzione selezionata è: {dw_dq}')
    
else:
    print('dw_dq non è una lista, è di tipo:', type(dw_dq))


#----------------------------------    parametri   DH  -----------------------------------------------------------------------------------------------------------------------

d = np.array([5.0, -3.5, 2.0, 3.2])  # Traslazione lungo z per i giunti
l = np.array([9.5, 1.8, 3.5, 3.5]) # Lunghezza dei link
alpha = np.array([np.pi/2, -np.pi/2, np.pi/2, 0.0])  # Angoli di rotazione dei giunti


#----------------------------------    funzioni    -----------------------------------------------------------------------------------------------------------------------

# Creazione della matrice di trasformazione omogenea
def trasf_DH(d, a, alpha, theta):
 
    T = np.array([
        [np.cos(theta), -np.sin(theta)*np.cos(alpha), np.sin(theta)*np.sin(alpha), a*np.cos(theta)],
        [np.sin(theta), np.cos(theta)*np.cos(alpha), -np.cos(theta)*np.sin(alpha), a*np.sin(theta)],
        [0.0,           np.sin(alpha),               np.cos(alpha),               d],
        [0.0,           0.0,                         0.0,                         1.0]
    ])
    return T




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

    pa = pe  # Punto inziale
    pb = np.array([pa[0], pa[1]-5, pa[2]])  # Punto medio
    pc = np.array([pb[0], pb[1], pb[2]+2])  # Punto finale


    C = np.array([(pb[0] + pc[0]) / 2, (pb[1] + pc[1]) / 2, (pb[2] + pc[2]) / 2]) #centro circonferenza
    z = np.array([-1, 0, 0])  # Versore dell'asse di rotazione

    #ostacolo 3D (cubo) che collide con giunto2 

    ostacolo = np.array([11.5,2.5,5]) 
    lato_cubo = 0.5  
    raggio_sicurezza = lato_cubo / 2  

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

   
 # inizialliazione variabili per traiettoria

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
        Pd1[counter, :], Pdot1[counter, :] = cartesianPlanner(pa, pb, ti, tf1, t)  
        counter += 1


# CIRCONFERENZA (pb -> pc)
    counter = 0
    for t in time2:
        Pd2[counter, :], Pdot2[counter, :] = CircumferencePlanner(pb, pc, C, z, tf1, tf2, t)  
        counter += 1


    Pd = np.vstack((Pd1, Pd2)) 
    Pdot = np.vstack((Pdot1, Pdot2))  





#----------------------------------    no ridondanza    -----------------------------------------------------------------------------------------------------------


    # Inizializzazione delle variabili
    Qd = np.zeros((len(time), 4))
    Qdot = np.zeros((len(time), 4)) 
    Qd[0, :] = q0
     
   

    

    p_0 = np.zeros((len(time),3))
    p_0[0,:] = p0

    p_1 = np.zeros((len(time), 3))
    p_1[0, :] = p1

    p_2 = np.zeros((len(time), 3))
    p_2[0, :] = p2

    p_3 = np.zeros((len(time), 3))
    p_3[0, :] = p3

    pee = np.zeros((len(time), 3))
    pee[0, :] = pa

    errore = np.zeros((len(time), 1))
    errore[0] = 0




 #distanze che usero alla fine per plottare differenza tra codice con funzionale e senza funzionale

    distanza_giunto1_A = np.zeros(len(time))
    distanza_giunto1_A[0] = np.linalg.norm(p1-ostacolo)- raggio_sicurezza

    distanza_giunto2_A = np.zeros(len(time))
    distanza_giunto2_A[0] = np.linalg.norm(p2-ostacolo)- raggio_sicurezza

    distanza_giunto3_A = np.zeros(len(time))
    distanza_giunto3_A[0] = np.linalg.norm(p3-ostacolo)- raggio_sicurezza

    distanza_end_effector_A= np.zeros(len(time))
    distanza_end_effector_A[0] = np.linalg.norm(pa-ostacolo- raggio_sicurezza)


    # k ottimali trovati includendo penalizzazione

    kgain = 1

    ka0 = 0  # 0 per l'inversione senza funzionale




    for i in range(1, len(time)):
        
        # no funzionale
        qdot = inverseKinematics(Qd[i-1, :], Pd[i, :], Pdot[i, :], kgain, 'inverse', ka0)
        Qd[i, :] = Qd[i-1, :] + dt*qdot  #q(tk+1)=q(tk)+qdot(tk)*dt

        Qdot[i, :] = qdot

        # Ottieni le posizioni aggiornate dei giunti e dell'end effector
        p = calculateJointPositions(Qd[i, :])  
        p_0[i, :] = p[0]
        p_1[i, :] = p[1]
        p_2[i, :] = p[2]
        p_3[i, :] = p[3]
        pee[i, :] = p[4]
     

        errore[i] = np.linalg.norm(Pd[i,:] - pee[i,:])

        distanza_giunto1_A[i] = np.linalg.norm(p_1[i, :] - ostacolo)- raggio_sicurezza
        distanza_giunto2_A[i] = np.linalg.norm(p_2[i, :] - ostacolo)- raggio_sicurezza
        distanza_giunto3_A[i] = np.linalg.norm(p_3[i, :] - ostacolo)- raggio_sicurezza
        distanza_end_effector_A[i] = np.linalg.norm(pee[i, :] - ostacolo)- raggio_sicurezza
        

        





    #----------------------------------    si ridondanza    -----------------------------------------------------------------------------------------------------------


    # Inizializzazione delle variabili
    Qd_r = np.zeros((len(time), 4))
    Qdot_r = np.zeros((len(time), 4)) 
    Qd_r[0, :] = q0
     
   

    # Giunto 1, 2, 3 e end-effector

    p_0_r = np.zeros((len(time),3))
    p_0_r[0,:] = p0

    p_1_r = np.zeros((len(time), 3))
    p_1_r[0, :] = p1

    p_2_r = np.zeros((len(time), 3))
    p_2_r[0, :] = p2

    p_3_r = np.zeros((len(time), 3))
    p_3_r[0, :] = p3

    pee_r = np.zeros((len(time), 3))
    pee_r[0, :] = pa

    errore_r = np.zeros((len(time), 1))
    errore_r[0] = 0



   

    distanza_giunto1_B = np.zeros(len(time))
    distanza_giunto1_B[0] = np.linalg.norm(p1-ostacolo)- raggio_sicurezza

    distanza_giunto2_B = np.zeros(len(time))
    distanza_giunto2_B[0] = np.linalg.norm(p2-ostacolo)- raggio_sicurezza

    distanza_giunto3_B = np.zeros(len(time))
    distanza_giunto3_B[0] = np.linalg.norm(p3-ostacolo)- raggio_sicurezza

    distanza_end_effector_B= np.zeros(len(time))
    distanza_end_effector_B[0] = np.linalg.norm(pa-ostacolo)- raggio_sicurezza



    kgain = 0.1

    ka1 = 3



    for i in range(1, len(time)):
        
        # no funzionale
        qdot_r = inverseKinematics(Qd_r[i-1, :], Pd[i, :], Pdot[i, :], kgain, 'inverse_redundant', ka1)
        Qd_r[i, :] = Qd_r[i-1, :] + dt*qdot_r  #q(tk+1)=q(tk)+qdot(tk)*dt

        Qdot_r[i, :] = qdot_r


        # Ottieni le posizioni aggiornate dei giunti e dell'end effector
        p = calculateJointPositions(Qd_r[i, :])  # Passa Qd_r[i, :] come il vettore aggiornato dei giunti
        p_0_r[i, :] = p[0]
        p_1_r[i, :] = p[1]
        p_2_r[i, :] = p[2]
        p_3_r[i, :] = p[3]
        pee_r[i, :] = p[4]
     

        errore_r[i] = np.linalg.norm(Pd[i,:] - pee_r[i,:])

        distanza_giunto1_B[i] = np.linalg.norm(p_1_r[i, :] - ostacolo)- raggio_sicurezza
        distanza_giunto2_B[i] = np.linalg.norm(p_2_r[i, :] - ostacolo)- raggio_sicurezza
        distanza_giunto3_B[i] = np.linalg.norm(p_3_r[i, :] - ostacolo)- raggio_sicurezza
        distanza_end_effector_B[i] = np.linalg.norm(pee_r[i, :] - ostacolo)- raggio_sicurezza
        

      

#----------------------------------    grafici    -----------------------------------------------------------------------------------------------

# PLOT ANDAMENTO DESIDERATO E SIMULATO [no ridodanza]
    fig = plt.figure('desiderata vs simulata')
    fig.subplots_adjust(hspace=0.5, wspace=0.5)

    ax0=plt.subplot(2,3,1)
    ax0.set_title("posizione lungo X")


    ax0.plot(time, pee[0:len(time),0], lw = 4, label = ' simulazione',color='b')
    ax0.plot(time1, Pd1[0:len(time1),0], lw = 2, label = ' segmento desiderato', color='r')
    ax0.plot(time2, Pd2[0:len(time2),0], lw = 2, label = 'circoferenza desiderata',linestyle= '--',  color='r')
    

   
    ax0.set_xlabel('Tempo [s]',fontsize=10)
    ax0.set_ylabel('X [cm]',fontsize=10)
    ax0.legend()

    ax1=plt.subplot(2,3,2)
    ax1.set_title("posizione lungo Y")

    ax1.plot(time, pee[0:len(time),1], lw = 4, label = ' simulazione',color='b')
    ax1.plot(time1, Pd1[0:len(time1),1], lw = 2, label = ' segmento desiderato', color='r')
    ax1.plot(time2, Pd2[0:len(time2),1], lw = 2, label = 'circoferenza desiderata',linestyle= '--',  color='r')
 
    ax1.set_xlabel('Tempo [s]',fontsize=10)
    ax1.set_ylabel('Y [cm]',fontsize=10)
    ax1.legend()

    ax2=plt.subplot(2,3,3)
    ax2.set_title("posizione lungo Z")

    
    ax2.plot(time, pee[0:len(time),2], lw = 4, label = ' simulazione',color='b')
    ax2.plot(time1, Pd1[0:len(time1),2], lw = 2, label = ' segmento desiderato', color='r')
    ax2.plot(time2, Pd2[0:len(time2),2], lw = 2, label = 'circoferenza desiderata',linestyle= '--',  color='r')
    ax2.set_xlabel('Tempo [s]',fontsize=10)
    ax2.set_ylabel('Z [m]',fontsize=10)
    ax2.legend()



    ax3=plt.subplot(2,3,5)
    ax3.set_title("Andamento dell'errore")
    ax3.plot(time, errore, lw = 3, color='g', label='errore')
    ax3.set_xlim([ti, tf2])
    ax3.set_xlabel('Tempo [s]',fontsize=10)
    ax3.set_ylabel('Errore [cm]',fontsize=10, loc= 'center')
    ax3.legend()



    plt.show() 

    
 # ----------------------------------------------------------------------------------------------------------------------------------------------------------
    # PLOT ANDAMENTO velocità DESIDERATO E SIMULATO [no ridodanza]

    fig = plt.figure('velocità desiderata vs simulata')
    fig.subplots_adjust(hspace=0.5, wspace=0.5)

    ax0=plt.subplot(1,3,1)
    ax0.set_title("velocità lungo X")



    ax0.plot(time1, Pdot1[0:len(time1),0], lw = 2, label = ' segmento desiderato', color='b')
    ax0.plot(time2, Pdot2[0:len(time2),0], lw = 2, label = 'circoferenza desiderata',linestyle= '--',  color='b')
    


   
    ax0.set_xlabel('Tempo [s]',fontsize=10)
    ax0.set_ylabel('Vx [cm/s]',fontsize=10)
    ax0.legend()

    ax1=plt.subplot(1,3,2)
    ax1.set_title("velocità lungo Y")


    ax1.plot(time1, Pdot1[0:len(time1),1], lw = 2, label = ' segmento desiderato', color='b')
    ax1.plot(time2, Pdot2[0:len(time2),1], lw = 2, label = 'circoferenza desiderata',linestyle= '--',  color='b')
 
    ax1.set_xlabel('Tempo [s]',fontsize=10)
    ax1.set_ylabel('Vy [cm/s]',fontsize=10)
    ax1.legend()

    ax2=plt.subplot(1,3,3)
    ax2.set_title("velocità lungo Z")


    ax2.plot(time1, Pdot1[0:len(time1),2], lw = 2, label = ' segmento desiderato', color='b')
    ax2.plot(time2, Pdot2[0:len(time2),2], lw = 2, label = 'circoferenza desiderata',linestyle= '--',  color='b')

    ax2.set_xlabel('Tempo [s]',fontsize=10)
    ax2.set_ylabel('Vz [cm/s]',fontsize=10)
    ax2.legend()


    plt.show() 



# ----------------------------------------------------------------------------------------------------------------------------------------------------------
    # RANGE ANGOLARI
   

    fig = plt.figure('range angolari')
    plt.title('Variazioni angolari variabili di giunto')
    ax0=plt.subplot(2,2,1)
   
    ax0.plot(time, Qd[0:len(time),0], lw = 2, label = 'q1', color='b')
    ax0.axhline(np.pi/3*4, lw = 1, label = 'limite inferiore', linestyle='--', color='r')
    ax0.axhline(-np.pi/36*29, lw = 1, label = 'limite superiore', linestyle='--', color='g')
    ax0.set_xlim([ti, tf2])
    
    ax0.set_xlabel('Tempo [s]',fontsize=10)
    ax0.set_ylabel('q1 [rad]',fontsize=10)
    ax0.legend()

    ax1=plt.subplot(2,2,2)
  
    ax1.plot(time, Qd[0:len(time),1], lw = 3, label = 'q2', color='b')
    ax1.axhline(-5*np.pi/12, lw = 1, label = 'limite inferiore', linestyle='--', color='r')
    ax1.axhline(np.pi/5*2, lw = 1, label = 'limite superiore', linestyle='--', color='g')
    ax1.set_xlim([ti, tf2])
   
    ax1.set_xlabel('Tempo [s]',fontsize=10)
    ax1.set_ylabel('q2 [rad]',fontsize=10)
    ax1.legend()

    ax2=plt.subplot(2,2,3)

    ax2.plot(time, Qd[0:len(time),2], lw = 3, label = 'q3', color='b')
    ax2.axhline(-np.pi/18*13, lw = 1, label = 'limite inferiore', linestyle='--', color='r')
    ax2.axhline(np.pi/180*79, lw = 1, label = 'limite superiore', linestyle='--', color='g')
    ax2.set_xlim([ti, tf2])
  
    ax2.set_xlabel('Tempo [s]',fontsize=10)
    ax2.set_ylabel('q3 [rad]',fontsize=10)
    ax2.legend()

    ax3=plt.subplot(2,2,4)
  
    ax3.plot(time, Qd[0:len(time),3], lw = 3, label = 'q4', color='b')
    ax3.axhline(-np.pi, lw = 1, label = 'limite inferiore', linestyle='--', color='r')
    ax3.axhline(np.pi, lw = 1, label = 'limite superiore', linestyle='--', color='g')
    ax3.set_xlim([ti, tf2])
    
    ax3.set_xlabel('Tempo [s]',fontsize=10)
    ax3.set_ylabel('q4 [rad]',fontsize=10)
    ax3.legend()

    plt.show() 

# ----------------------------------------------------------------------------------------------------------------------------------------------------------
    # SIMULAZIONE 3D - collisione giunto 2 vs cubo 

    raggio_cubo = lato_cubo / 2
    collisione_mostrata = False
    tempo_collisione = None

    fig = plt.figure()
    ax = fig.add_subplot(111, projection='3d')

    for i in range(len(time)):
        ax.cla()

    # Bracci del manipolatore
        ax.plot([0, p_1[i, 0]], [0, p_1[i, 1]], [0, p_1[i, 2]], lw=5, color='r')
        ax.plot([p_1[i, 0], p_2[i, 0]], [p_1[i, 1], p_2[i, 1]], [p_1[i, 2], p_2[i, 2]], lw=5, color='y')
        ax.plot([p_2[i, 0], p_3[i, 0]], [p_2[i, 1], p_3[i, 1]], [p_2[i, 2], p_3[i, 2]], lw=5, color='b')
        ax.plot([p_3[i, 0], pee[i, 0]], [p_3[i, 1], pee[i, 1]], [p_3[i, 2], pee[i, 2]], lw=5, color='g')

    # Giunti
        ax.plot([0], [0], [0], marker='.', markersize=15, color='black')
        ax.plot(p_1[i, 0], p_1[i, 1], p_1[i, 2], marker='.', markersize=15, color='black')
        ax.plot(p_2[i, 0], p_2[i, 1], p_2[i, 2], marker='.', markersize=15, color='black')
        ax.plot(p_3[i, 0], p_3[i, 1], p_3[i, 2], marker='.', markersize=15, color='black')
        ax.plot(pee[i, 0], pee[i, 1], pee[i, 2], marker='.', markersize=15, color='black')

    # Traiettorie
        ax.plot(Pd[:, 0], Pd[:, 1], Pd[:, 2], lw=2, c='red', label='Traiettoria desiderata')
        ax.plot(pee[0:i, 0], pee[0:i, 1], pee[0:i, 2], lw=1.0, c='blue', label='End Effector')
        ax.plot(p_2[0:i, 0], p_2[0:i, 1], p_2[0:i, 2], lw=1.5, c='orange', label='Giunto 2')

    # Collisione giunto 1 con cubo
        distanza_j1 = np.linalg.norm(p_2[i, :] - ostacolo)
        if distanza_j1 < raggio_cubo and not collisione_mostrata:
            ax.scatter(p_2[i, 0], p_2[i, 1], p_2[i, 2], c='red', s=800, label='Collisione Giunto 2')
            collisione_mostrata = True
            tempo_collisione = i * dt

    # Punti target
        ax.plot(pa[0], pa[1], pa[2], c='k', marker='X', markersize=7)
        ax.text(pa[0], pa[1], pa[2] + 0.01, "pI")
        ax.plot(pb[0], pb[1], pb[2], c='k', marker='X', markersize=7)
        ax.plot(pc[0], pc[1], pc[2], c='k', marker='X', markersize=7)
        ax.text(pc[0], pc[1], pc[2] + 0.01, "pF")

    # Cubo ostacolo
        for vertice in cubo_verts:
            ax.scatter(vertice[0], vertice[1], vertice[2], c='black', s=5)

        connessioni = [
        [0, 1], [1, 2], [2, 3], [3, 0],
        [4, 5], [5, 6], [6, 7], [7, 4],
        [0, 4], [1, 5], [2, 6], [3, 7]
        ]
        for conn in connessioni:
            ax.plot([cubo_verts[conn[0]][0], cubo_verts[conn[1]][0]],
                    [cubo_verts[conn[0]][1], cubo_verts[conn[1]][1]],
                    [cubo_verts[conn[0]][2], cubo_verts[conn[1]][2]], c='r', linewidth=1)

    # Plot settings
        ax.set_xlim([-5, 15])
        ax.set_ylim([-10, 10])
        ax.set_zlim([0, 15])
        ax.set_xlabel("x [cm]", fontsize=12)
        ax.set_ylabel("y [cm]", fontsize=12)
        ax.set_zlabel("z [cm]", fontsize=12)
        ax.set_title(f"Simulazione 3D - senza funzionale\nTempo: {i*dt:.2f} s", fontsize=13)
        ax.legend(loc='upper left')
        ax.grid()
        plt.pause(0.05)

    plt.show()

# Stampa il tempo della collisione (se avvenuta)
    if tempo_collisione is not None:
        print(f"\n💥 Collisione del Giunto 2 con il cubo avvenuta a t = {tempo_collisione:.2f} secondi.")
    else:
        print("\n✅ Nessuna collisione tra Giunto 2 e il cubo durante la simulazione.")



  # ----------------------------------------------------------------------------------------------------------------------------------------------------------
    # PLOT ANDAMENTO DESIDERATO E SIMULATO [si ridodanza]
    fig = plt.figure('desiderata  vs simulata_funzionale')
    fig.subplots_adjust(hspace=0.5, wspace=0.5)

    ax0=plt.subplot(2,3,1)
    ax0.set_title("posizione lungo X")


    ax0.plot(time, pee_r[0:len(time),0], lw = 4, label = ' simulazione_funzionale',color='b')
    ax0.plot(time1, Pd1[0:len(time1),0], lw = 2, label = ' segmento desiderato', color='r')
    ax0.plot(time2, Pd2[0:len(time2),0], lw = 2, label = 'circoferenza desiderata',linestyle= '--',  color='r')
    

   
    ax0.set_xlabel('Tempo [s]',fontsize=10)
    ax0.set_ylabel('X [cm]',fontsize=10)
    ax0.legend()

    ax1=plt.subplot(2,3,2)
    ax1.set_title("posizione lungo Y")

    ax1.plot(time, pee_r[0:len(time),1], lw = 4, label = ' simulazione_funzionale',color='b')
    ax1.plot(time1, Pd1[0:len(time1),1], lw = 2, label = ' segmento desiderato', color='r')
    ax1.plot(time2, Pd2[0:len(time2),1], lw = 2, label = 'circoferenza desiderata',linestyle= '--',  color='r')
 
    ax1.set_xlabel('Tempo [s]',fontsize=10)
    ax1.set_ylabel('Y [cm]',fontsize=10)
    ax1.legend()

    ax2=plt.subplot(2,3,3)
    ax2.set_title("posizione lungo Z")

    
    ax2.plot(time, pee_r[0:len(time),2], lw = 4, label = ' simulazione_funzionale',color='b')
    ax2.plot(time1, Pd1[0:len(time1),2], lw = 2, label = ' segmento desiderato', color='r')
    ax2.plot(time2, Pd2[0:len(time2),2], lw = 2, label = 'circoferenza desiderata',linestyle= '--',  color='r')
    ax2.set_xlabel('Tempo [s]',fontsize=10)
    ax2.set_ylabel('Z [m]',fontsize=10)
    ax2.legend()



    ax3=plt.subplot(2,3,5)
    ax3.set_title("Andamento dell'errore_funzionale")
    ax3.plot(time, errore_r, lw = 3, color='g', label='errore')
    ax3.set_xlim([ti, tf2])
    ax3.set_xlabel('Tempo [s]',fontsize=10)
    ax3.set_ylabel('Errore [cm]',fontsize=10, loc= 'center')
    ax3.legend()



    plt.show() 


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
 
    # RANGE ANGOLARI

    fig = plt.figure('range angolari')
    plt.title('Variazioni angolari variabili di giunto')
    ax0=plt.subplot(2,2,1)
   
    ax0.plot(time, Qd_r[0:len(time),0], lw = 2, label = 'q1', color='b')
    ax0.axhline(np.pi/4*3, lw = 1, label = 'limite inferiore', linestyle='--', color='r')
    ax0.axhline(-np.pi/36*29, lw = 1, label = 'limite superiore', linestyle='--', color='g')
    ax0.set_xlim([ti, tf2])
    
    ax0.set_xlabel('Tempo [s]',fontsize=10)
    ax0.set_ylabel('q1 [rad]',fontsize=10)
    ax0.legend()

    ax1=plt.subplot(2,2,2)
    
    ax1.plot(time, Qd_r[0:len(time),1], lw = 3, label = 'q2', color='b')
    ax1.axhline(-np.pi/12*5, lw = 1, label = 'limite inferiore', linestyle='--', color='r')
    ax1.axhline(np.pi/5*2, lw = 1, label = 'limite superiore', linestyle='--', color='g')
    ax1.set_xlim([ti, tf2])
   
    ax1.set_xlabel('Tempo [s]',fontsize=10)
    ax1.set_ylabel('q2 [rad]',fontsize=10)
    ax1.legend()

    ax2=plt.subplot(2,2,3)
   
    ax2.plot(time, Qd_r[0:len(time),2], lw = 3, label = 'q3', color='b')
    ax2.axhline(-np.pi/18*13, lw = 1, label = 'limite inferiore', linestyle='--', color='r')
    ax2.axhline(np.pi/180*120, lw = 1, label = 'limite superiore', linestyle='--', color='g')
    ax2.set_xlim([ti, tf2])
  
    ax2.set_xlabel('Tempo [s]',fontsize=10)
    ax2.set_ylabel('q3 [rad]',fontsize=10)
    ax2.legend()

    ax3=plt.subplot(2,2,4)
   
    ax3.plot(time, Qd_r[0:len(time),3], lw = 3, label = 'q4', color='b')
    ax3.axhline(-np.pi, lw = 1, label = 'limite inferiore', linestyle='--', color='r')
    ax3.axhline(np.pi, lw = 1, label = 'limite superiore', linestyle='--', color='g')
    ax3.set_xlim([ti, tf2])
    
    ax3.set_xlabel('Tempo [s]',fontsize=10)
    ax3.set_ylabel('q4 [rad]',fontsize=10)
    ax3.legend()

    plt.show()
    


# ----------------------------------------------------------------------------------------------------------------------------------------------------------

# SIMULAZIONE 3D con funzionale - Giunto 2 vs ostacolo



raggio_cubo = lato_cubo / 2
collisione_mostrata_r = False
tempo_collisione_r = None

fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')

for i in range(len(time)):
    ax.cla()

    # Bracci del manipolatore
    ax.plot([0, p_1_r[i, 0]], [0, p_1_r[i, 1]], [0, p_1_r[i, 2]], lw=5, color='r')
    ax.plot([p_1_r[i, 0], p_2_r[i, 0]], [p_1_r[i, 1], p_2_r[i, 1]], [p_1_r[i, 2], p_2_r[i, 2]], lw=5, color='y')
    ax.plot([p_2_r[i, 0], p_3_r[i, 0]], [p_2_r[i, 1], p_3_r[i, 1]], [p_2_r[i, 2], p_3_r[i, 2]], lw=5, color='b')
    ax.plot([p_3_r[i, 0], pee_r[i, 0]], [p_3_r[i, 1], pee_r[i, 1]], [p_3_r[i, 2], pee_r[i, 2]], lw=5, color='g')

    # Giunti
    ax.plot([0], [0], [0], marker='.', markersize=15, color='black')
    ax.plot(p_1_r[i, 0], p_1_r[i, 1], p_1_r[i, 2], marker='.', markersize=15, color='black')
    ax.plot(p_2_r[i, 0], p_2_r[i, 1], p_2_r[i, 2], marker='.', markersize=15, color='black')
    ax.plot(p_3_r[i, 0], p_3_r[i, 1], p_3_r[i, 2], marker='.', markersize=15, color='black')
    ax.plot(pee_r[i, 0], pee_r[i, 1], pee_r[i, 2], marker='.', markersize=15, color='black')

    # Traiettorie
    ax.plot(Pd[:, 0], Pd[:, 1], Pd[:, 2], lw=2, c='red', label='Traiettoria desiderata')
    ax.plot(pee_r[0:i, 0], pee_r[0:i, 1], pee_r[0:i, 2], lw=1.0, c='blue', label='End Effector')
    ax.plot(p_2_r[0:i, 0], p_2_r[0:i, 1], p_2_r[0:i, 2], lw=1.5, c='orange', label='Giunto 2')

    # Collisione giunto 1 con cubo
    distanza_j2_r = np.linalg.norm(p_2_r[i, :] - ostacolo)
    if distanza_j2_r < raggio_cubo and not collisione_mostrata_r:
        ax.scatter(p_2_r[i, 0], p_2_r[i, 1], p_2_r[i, 2], c='red', s=50, label='Collisione Giunto 2')
        collisione_mostrata_r = True
        tempo_collisione_r = i * dt

    # Punti target
    ax.plot(pa[0], pa[1], pa[2], c='k', marker='X', markersize=7)
    ax.text(pa[0], pa[1], pa[2] + 0.01, "pI")
    ax.plot(pb[0], pb[1], pb[2], c='k', marker='X', markersize=7)
    ax.plot(pc[0], pc[1], pc[2], c='k', marker='X', markersize=7)
    ax.text(pc[0], pc[1], pc[2] + 0.01, "pF")

    # Cubo ostacolo
    for vertice in cubo_verts:
        ax.scatter(vertice[0], vertice[1], vertice[2], c='black', s=10)

    connessioni = [
        [0, 1], [1, 2], [2, 3], [3, 0],
        [4, 5], [5, 6], [6, 7], [7, 4],
        [0, 4], [1, 5], [2, 6], [3, 7]
    ]
    for conn in connessioni:
        ax.plot([cubo_verts[conn[0]][0], cubo_verts[conn[1]][0]],
                [cubo_verts[conn[0]][1], cubo_verts[conn[1]][1]],
                [cubo_verts[conn[0]][2], cubo_verts[conn[1]][2]], c='r', linewidth=2)

    # Plot settings
    ax.set_xlim([-5, 15])
    ax.set_ylim([-10, 10])
    ax.set_zlim([0, 15])
    ax.set_xlabel("x [cm]", fontsize=12)
    ax.set_ylabel("y [cm]", fontsize=12)
    ax.set_zlabel("z [cm]", fontsize=12)
    ax.set_title(f"Simulazione 3D con funzionale \nTempo: {i*dt:.2f} s", fontsize=13)
    ax.legend(loc='upper left')
    ax.grid()
    plt.pause(0.05)

plt.show()

# Stampa il tempo della collisione (se avvenuta)
if tempo_collisione_r is not None:
    print(f"\n⚠️ Collisione del Giunto 2 con il cubo (con funzionale) a t = {tempo_collisione_r:.2f} secondi.")
else:
    print("\n✅ Nessuna collisione tra Giunto 2 e il cubo durante la simulazione con funzionale.")

# ----------------------------------------------------------------------------------------------------------------------------------------------------------        


# Creazione della figura per il confronto
plt.figure('Confronto distanza', figsize=(10, 8))

# Distanze da tracciare
plt.subplot(2, 2, 1)
plt.plot(time, distanza_giunto1_B[0:len(time)], label='distanza con funzionale', color='r')
plt.plot(time, distanza_giunto1_A[0:len(time)], lw = 2, label = 'distanza senza funzionale', color='b')
plt.title("Confronto distanza tra 1° giunto e ostacolo")
plt.xlabel('Tempo [s]', fontsize=10)
plt.ylabel('Distanza [cm]', fontsize=10)
plt.xlim([ti, tf2])
plt.legend()

plt.subplot(2, 2, 2)
plt.plot(time, distanza_giunto2_B[0:len(time)], label='distanza con funzionale', color='r')
plt.plot(time, distanza_giunto2_A[0:len(time)], lw = 2, label = 'distanza senza funzionale', color='b')
plt.title("Confronto distanza tra 2° giunto e ostacolo")
plt.xlabel('Tempo [s]', fontsize=10)
plt.ylabel('Distanza [cm]', fontsize=10)
plt.xlim([ti, tf2])
plt.legend()

plt.subplot(2, 2, 3)
plt.plot(time, distanza_giunto3_B[0:len(time)], label='distanza con funzionale', color='r')
plt.plot(time, distanza_giunto3_A[0:len(time)], lw = 2, label = 'distanza senza funzionale', color='b')
plt.title("Confronto distanza tra 3° giunto e ostacolo")
plt.xlabel('Tempo [s]', fontsize=10)
plt.ylabel('Distanza [cm]', fontsize=10)
plt.xlim([ti, tf2])
plt.legend()

plt.subplot(2, 2, 4)
plt.plot(time, distanza_end_effector_B[0:len(time)], label='distanza con funzionale', color='r')
plt.plot(time, distanza_end_effector_A[0:len(time)], lw = 2, label = 'distanza senza funzionale', color='b')
plt.title("Confronto distanza tra 4° giunto e ostacolo")
plt.xlabel('Tempo [s]', fontsize=10)
plt.ylabel('Distanza [cm]', fontsize=10)
plt.xlim([ti, tf2])
plt.legend()
plt.tight_layout()
plt.show()

# ----------------------------------------------------------------------------------------------------------------------------------------------------------        
#grafico  distanza tra il giunto 1 e l’ostacolo, con e senza funzionale, per mostrare che senza funzionale c'è collisione


plt.figure("Distanza Giunto 2 vs Ostacolo", figsize=(10, 5))
plt.plot(time, distanza_giunto2_B, label='Con funzionale (ridondanza)', color='green', linewidth=2)
plt.plot(time, distanza_giunto2_A, label='Senza funzionale (no ridondanza)', color='red', linestyle='--', linewidth=2)

plt.axhline(y=0, color='black', linestyle=':', linewidth=1, label='Soglia di contatto (0 cm)')

plt.fill_between(time, 0, -0.5, color='red', alpha=0.1, label='Collisione')  # zona negativa = penetrazione

plt.title("Confronto distanza Giunto 2 ↔ Ostacolo ", fontsize=14)
plt.xlabel("Tempo [s]", fontsize=12)
plt.ylabel("Distanza dal cubo [cm]", fontsize=12)
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()















#CODICE DI : RONAN ALESSANDRO REINOSO DOMINGUEZ del 2025













