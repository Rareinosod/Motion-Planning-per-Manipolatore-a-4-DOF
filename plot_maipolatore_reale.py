import numpy as np
import matplotlib.pyplot as plt

# Parametri DH (questi devono essere definiti in precedenza)
d = np.array([5.0, -3.5, 2.0, 3.2])  # Traslazione lungo z per i giunti
l = np.array([9.5, 1.8, 3.5, 3.5])  # Lunghezza dei link
alpha = np.array([np.pi/2, -np.pi/2, np.pi/2, 0.0])  # Angoli di rotazione dei giunti

# Funzione di trasformazione DH
def trasf_DH(d, a, alpha, theta):
    return np.array([
        [np.cos(theta), -np.sin(theta)*np.cos(alpha), np.sin(theta)*np.sin(alpha), a*np.cos(theta)],
        [np.sin(theta), np.cos(theta)*np.cos(alpha), -np.cos(theta)*np.sin(alpha), a*np.sin(theta)],
        [0.0, np.sin(alpha), np.cos(alpha), d],
        [0.0, 0.0, 0.0, 1.0]
    ])



# Funzione per pianificare un segmento rettilineo nello spazio operativo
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

# Funzione per pianificare un arco di circonferenza nello spazio operativo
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

  



if __name__ == '__main__':
    
    # Configurazione iniziale
    q0 = np.array([0, 0, 0, 0])  # Giunti iniziali


    p =calculateJointPositions(q0)

    pe=p[4] #ottimizzo il codice per calcolare solo pe ch emi serve per definire pa

    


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
                
                    pee = T0e[:3, 3]  # Posizione finale
                    workspace.append(pee)

    workspace = np.array(workspace)






    # Impostiamo i punti di partenza, arrivo e centro della circonferenza
    pa = pe  # Punto A (pa)
    pb = np.array([pa[0], pa[1]-5, pa[2]])  # Punto B (pb)
    pc = np.array([pb[0], pb[1], pb[2]+2])  # Punto B (pb)
    
    C = np.array([(pb[0] + pc[0]) / 2, (pb[1] + pc[1]) / 2, (pb[2] + pc[2]) / 2]) # Centro della circonferenza
    z = np.array([-1, 0, 0])  # Versore dell'asse di rotazione
    ti, dt, tf1, tf2 = 0, 0.1, 10, 20 
    time1 = np.arange(ti, tf1, dt)  # Tempo per la circonferenza
    time2 = np.arange(tf1, tf2, dt)  # Tempo per il segmento
    time = np.concatenate((time1, time2), axis=0)  # Concateno entrambi i tempi

    Pd = np.zeros((len(time), 3)) 
    Pdot = np.zeros((len(time), 3))

    print('Il pA ha coordinate ', pa)
    print('Il pB ha coordinate ', pb)
    print('Il pC ha coordinate ', pc)
    print('Il pC ha coordinate ', C)
    



    #funzioni utili perchè in seguito verificherò che i punti scelti per la PT appartengano al workspace
    def calculate_workspace_limits(workspace_points):
        x_min, x_max = float('inf'), -float('inf')
        y_min, y_max = float('inf'), -float('inf')
        z_min, z_max = float('inf'), -float('inf')

        for point in workspace_points:
            x, y, z = point
            # Aggiorno limiti con i valori minimi e massimi per tutti e 3 gli assi
            x_min = min(x_min, x)
            x_max = max(x_max, x)
            y_min = min(y_min, y)
            y_max = max(y_max, y)
            z_min = min(z_min, z)
            z_max = max(z_max, z)

        return (x_min, x_max), (y_min, y_max), (z_min, z_max)

    workspace_limits = calculate_workspace_limits(workspace)
    print("Limiti dello spazio di lavoro:")
    print("X:", workspace_limits[0])
    print("Y:", workspace_limits[1])
    print("Z:", workspace_limits[2])

 #PER VALUTARE SE i punti scelti per le traiettorie appartengono al workspace
    def is_point_in_workspace(point, workspace_limits):
        # Definire i limiti dello spazio di lavoro del robot
        x_min, x_max = workspace_limits[0]  
        y_min, y_max = workspace_limits[1] 
        z_min, z_max = workspace_limits[2]  

        if (x_min <= point[0] <= x_max) and (y_min <= point[1] <= y_max) and (z_min <= point[2] <= z_max):
            return True
        else:
            return False   
    if is_point_in_workspace(pa, workspace_limits) and is_point_in_workspace(pb,workspace_limits) and is_point_in_workspace(pc,workspace_limits) : 
        print('Tutti i punti scelti per la \n pianificazione appartengono al workspace')
    else:
        print('Esiste almeno un punto scelto per la pianificazione che NON appartiene al workspace')
   






 # Valore di posa e velocità all'istante iniziale
    Pd[0, :] = pa
    Pdot[0, :] = np.array([0, 0, 0])

   # SEGMENTO
    Pd1 = np.zeros((len(time1) , 3))
    Pd1[0, :] = pa
    Pdot1 = np.zeros((len(time1) , 3))


    # CIRCONFERENZA
    Pd2 = np.zeros((len(time2) , 3))
    Pd2[0, :] = pb 
    Pdot2 = np.zeros((len(time2) , 3))
   

    counter = 0


 # SEGMENTO (pa -> pb)
    
    for t in time1:
        Pd1[counter, :], Pdot1[counter, :] = cartesianPlanner(pa, pb, ti, tf1, t)  # Segmento da pb a pc
        counter += 1


          # CIRCONFERENZA (pa -> pb)
 
    counter = 0
    for t in time2:
        Pd2[counter, :], Pdot2[counter, :] = CircumferencePlanner(pb, pc, C, z, tf1, tf2, t)  # Circonferenza da pa a pb
        counter += 1






    Pd = np.vstack((Pd1, Pd2)) 
    Pdot = np.vstack((Pdot1, Pdot2))  






    # Definisco il cubo con lato 2x2x2 centrato sull'ostacolo
    ostacolo = np.array([9,-3,5]) 
    lato_cubo = 0.4  # Lato del cubo
    print('Il cubo ha centro  nelle coordinate ', ostacolo)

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
    








    # Visualizzazione 3D
    colore = 'YELLOW'
    fig = plt.figure()
    ax0 = fig.add_subplot(111, projection='3d')

  
     # Traccia i punti dello spazio di lavoro
    ax0.scatter(workspace[:, 0], workspace[:, 1], workspace[:, 2], c=colore, s=3, alpha=0.6, label="Spazio di lavoro")   


    # Traccia il cubo dell'ostacolo (vertici del cubo)
    for vertice in cubo_verts:
        ax0.scatter(vertice[0], vertice[1], vertice[2], c='black', s=20)

    # Aggiungi le linee che collegano i vertici del cubo per formare il cubo
    connessioni = [
        [0, 1], [1, 2], [2, 3], [3, 0],  # Parte inferiore del cubo
        [4, 5], [5, 6], [6, 7], [7, 4],  # Parte superiore del cubo
        [0, 4], [1, 5], [2, 6], [3, 7]   # Le 4 linee verticali
    ]
    for conn in connessioni:
        ax0.plot([cubo_verts[conn[0]][0], cubo_verts[conn[1]][0]],
                 [cubo_verts[conn[0]][1], cubo_verts[conn[1]][1]],
                 [cubo_verts[conn[0]][2], cubo_verts[conn[1]][2]], c='r', linewidth=1)
        
   
    # Plot congigurazione iniziale
    # Configurazione iniziale
    q0 = np.array([0, 0, 0, 0])
    joint_positions = calculateJointPositions(q0)
    colors = ['r', 'b', 'g', 'violet']
    for i in range(len(joint_positions) - 1):
        ax0.plot(joint_positions[i:i+2, 0], joint_positions[i:i+2, 1], joint_positions[i:i+2, 2], color=colors[i], label=f'Link {i+1}')
        ax0.scatter(joint_positions[i:i+2, 0], joint_positions[i:i+2, 1], joint_positions[i:i+2, 2], color=colors[i],linewidth=2)
    
  











    # Plot della traiettoria (segmento rettilineo da pa a pb e arco da pb a pc)
    ax0.plot(Pd[:, 0], Pd[:, 1], Pd[:, 2], lw=3, color='red',label="Traiettoria Segmento e Circolare")

    # Plot dei punti di inizio, punto intermedio e fine
    ax0.plot(pa[0], pa[1], pa[2], '.', ms=15, c="r", label="pA ")
    ax0.plot(pb[0], pb[1], pb[2], '.', ms=15, c="g", label="pB ")
    ax0.plot(pc[0], pc[1], pc[2], '.', ms=15, c="b", label="pC ")

    ax0.text(pa[0], pa[1], pa[2], "pA", fontsize=12, color="red")
    ax0.text(pb[0]+0.4, pb[1], pb[2], "pB", fontsize=12, color="green")
    ax0.text(pc[0]-0.4, pc[1], pc[2], "pC", fontsize=12, color="blue")




    # Aggiungi la griglia e la legenda
    ax0.set_xlabel("X [cm]", fontsize=15)
    ax0.set_ylabel("Y [cm]", fontsize=15)
    ax0.set_zlabel("Z [cm]", fontsize=15)
    ax0.set_title("Spazio di lavoro 3D con Ostacolo, Traiettoria e configrazione iniziale")




    # Mostra il grafico
    ax0.grid()
    ax0.legend()
    plt.tight_layout()
    plt.show()




