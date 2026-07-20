#!/usr/bin/env python3
#Caricamento delle librerie del Brick
from ev3dev2.motor import LargeMotor, OUTPUT_A, OUTPUT_B,OUTPUT_C, SpeedPercent, MoveTank
from ev3dev2.motor import MediumMotor, OUTPUT_D, SpeedPercent, MoveTank

import math
from time import sleep
import numpy as np
import matplotlib.pyplot as plt
import time


#----------------------------------    parametri   utili  -----------------------------------------------------------------------------------------------------------------------

#DH

d = np.array([5.0, -3.5, 2.0, 3.2])  # Traslazione lungo z per i giunti
l = np.array([9.5, 1.8, 3.5, 3.5])   # Lunghezza dei link
alpha = np.array([np.pi/2, -np.pi/2, np.pi/2, 0.0])  # Angoli di rotazione dei giunti


#---------------------------------- motori  -----------------------------------------------------------------------------------------------------------------------


m1=LargeMotor(OUTPUT_A)  
m2=LargeMotor(OUTPUT_B)
m3=MediumMotor(OUTPUT_C)
m4=MediumMotor(OUTPUT_D)

m1.reset()
m2.reset()
m3.reset()
m4.reset()

 #Cambiare la polarità per far routare il motore in senso anti-orario
m2.polarity = 'inversed'
m3.polarity = 'inversed'
m4.polarity = 'inversed'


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
  

  

    return Qdot



#  Funzione per limitare (clippare) la velocità
def clip_speed(speed, min_speed, max_speed):
    return np.clip(speed, min_speed, max_speed)







def radians_to_degrees(Qd_radians):
   
    return Qd_radians * 180 / np.pi



def rad_per_s_to_speed_percent(qdot, max_rpm):
    # Converte la velocità angolare in rad/s in percentuale della velocità massima del motore
    qdot_rpm = qdot * 60 / (2 * np.pi)  # Converte rad/s in RPM
    speed_percent = np.abs((qdot_rpm / max_rpm) * 100)  # Calcola la percentuale della velocità massima
    return speed_percent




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

    pe=p[4] 

    # Impostiamo i punti di partenza, arrivo

    pa = pe  # Punto iniziale 
    pb = np.array([pa[0], pa[1]-5, pa[2]])  # Punto  medio 
    pc = np.array([pb[0], pb[1], pb[2]+3])  # Punto finale


    C = np.array([(pb[0] + pc[0]) / 2, (pb[1] + pc[1]) / 2, (pb[2] + pc[2]) / 2]) #centro circonferenza
    z = np.array([-1, 0, 0])  # Versore dell'asse di rotazione

 
    


    

    #tempi
    ti = 0
    tf1 = 10
    tf2= 20
    dt = 0.1

    time1 = np.arange(ti, tf1, dt)  # Tempo per il segmento
    time2 = np.arange(tf1, tf2, dt)  # Tempo per la circonferenza
    tempo = np.arange(ti,tf2,dt)


    #velocità motori


    # Massime velocità da data-sheet in rad/s
    max_rpm_large_motor = 160  #16,7 rad/s
    max_rpm_medium_motor = 240 #25,13 rad/s

    #converto rpm

    max_rpm_large_motor =(max_rpm_large_motor) * 60 / (2 * np.pi)
    max_rpm_medium_motor =(max_rpm_medium_motor)* 60 / (2 * np.pi)


    #limite vecloita impostata ( in percentuale)
    limite_vel_perc= 60



    # Valore di posa e velocità all'istante iniziale
    Pd = np.zeros((len(tempo), 3))
    Pd[0, :] = pa
    Pdot = np.zeros((len(tempo), 3))
   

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


    # Creazione della matrice per memorizzare le posizioni reali dei giunti
    angles = np.zeros((len(tempo), 4))  # 4 giunti (adatta il numero se hai più giunti)
    angles[0, :] = q0  # Inizializza le posizioni dei giunti con la configurazione iniziale

    with open("fie_dati_finale_AR.txt", "w") as f:
        f.write("tempo;qd1;real1;qd2;real2;qd3;real3;qd4;real4\n")


    #----------------------------------    no ridondanza    -----------------------------------------------------------------------------------------------------------


    # Inizializzazione delle variabili
    Qd = np.zeros((len(tempo), 4))
    Qdot = np.zeros((len(tempo), 4)) 
    Qd[0, :] = q0
     
   

    kgain = 1

    ka0 = 0  # 0 per l'inversione senza funzionale



   

    iteration_times = np.zeros(len(tempo))  # Per memorizzare i tempi di iterazione

    i = 1 

    while i < len(tempo):
        start_time = time.time()
    
        # Calcola la velocità angolare dei giunti con l'inversione cinematica
        qdot = inverseKinematics(Qd[i-1, :], Pd[i, :], Pdot[i, :], kgain, 'inverse', ka0)
        Qd[i, :] = Qd[i-1, :] + dt * qdot  # Aggiorna configurazione dei giunti
    
        # Calcola la velocità percentuale per ciascun motore
        m1_speed = rad_per_s_to_speed_percent(qdot[0], max_rpm_large_motor)
        m2_speed = rad_per_s_to_speed_percent(qdot[1], max_rpm_large_motor)
        m3_speed = rad_per_s_to_speed_percent(qdot[2], max_rpm_medium_motor)
        m4_speed = rad_per_s_to_speed_percent(qdot[3], max_rpm_medium_motor)
    
        # Limita la velocità
        m1_speed = np.clip(m1_speed, -limite_vel_perc, limite_vel_perc)
        m2_speed = np.clip(m2_speed, -limite_vel_perc, limite_vel_perc)
        m3_speed = np.clip(m3_speed, -limite_vel_perc, limite_vel_perc)
        m4_speed = np.clip(m4_speed, -limite_vel_perc, limite_vel_perc)
    
        # Converte gli angoli in gradi
        qd_degrees = radians_to_degrees(Qd[i, :])
    
        # Muovi i motori
        m1.on_to_position(SpeedPercent(m1_speed), qd_degrees[0], brake=True)
        m2.on_to_position(SpeedPercent(m2_speed), qd_degrees[1], brake=True)
        m3.on_to_position(SpeedPercent(m3_speed), qd_degrees[2], brake=True)
        m4.on_to_position(SpeedPercent(m4_speed), qd_degrees[3], brake=True)
    
        # Salva posizioni reali giunti (in radianti)
        angles[i, 0] = m1.position * np.pi / 180
        angles[i, 1] = m2.position * np.pi / 180
        angles[i, 2] = m3.position * np.pi / 180
        angles[i, 3] = m4.position * np.pi / 180
    
        # Scrivi su file 
        with open("fie_dati_finale_AR.txt", "a") as f:
            data_line = (f"{tempo[i]:.3f};", f"{Qd[i,0]:.6f};{angles[i,0]:.6f};", 
                     f"{Qd[i,1]:.6f};{angles[i,1]:.6f};", 
                     f"{Qd[i,2]:.6f};{angles[i,2]:.6f};", 
                     f"{Qd[i,3]:.6f};{angles[i,3]:.6f}\n")
            f.write(''.join(data_line))  
    
        # Gestione timing
        end_time = time.time()
        iteration_time = end_time - start_time
        iteration_times[i] = iteration_time
    
        sleep_time = dt - iteration_time
        if sleep_time > 0:
            time.sleep(sleep_time)
            
    
        i += 1  # incremento indice



   


    
        #codice:ALESSANDRO_REINOSO 2025
