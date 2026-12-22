''''
Source : http://sciences-physiques.ac-besancon.fr/2019/05/19/1ere-pc-etudier-le-mouvement-dun-systeme-avec-python/

Etudier la relation approchée entre la variation du vecteur vitesse d’un système modélisé par un point matériel 
entre deux instants voisins et la somme des forces appliquées sur celui-ci

Point de vue quantitatif

La relation relation entre la variation du vecteur vitesse entre deux instants proches peut être approchée 
d’un point de vue quantitatif en créant un programme incluant une fonction de calcul de cette variation 
à partir des listes v_x, v_y et temps_v calculées. On utilise une nouvelle fonction qui renvoie deux listes : 
l’une contenant les valeurs de la norme du vecteur variation de vitesse nommée a et l’autre, t, 
contenant les dates correspondantes.
'''
import matplotlib.pyplot as plt
import numpy as np
from math import *

#Les fonctions------------------------------------------------------

def calcul_vitesses(abscisses,ordonnees,temps):
    v_x=[]
    v_y=[]
    for n in range(len(abscisses)-1):
        v_x.append((abscisses[n+1]-abscisses[n])/(temps[n+1]-temps[n]))
        v_y.append((ordonnees[n+1]-ordonnees[n])/(temps[n+1]-temps[n]))
    temps=temps[:-1]
    return v_x,v_y,temps

def calcul_deltaV_deltat(v_x, v_y,temps_v):
    a_x=[]
    a_y=[]
    a=[]
    for i in range(1,len(v_x)):
        a_x.append((v_x[i]-v_x[i-1])/(temps_v[i]-temps_v[i-1]))
        a_y.append((v_y[i]-v_y[i-1])/(temps_v[i]-temps_v[i-1]))
    for i in range(len(a_x)):
        a.append(sqrt(a_x[i]**2+a_y[i]**2))
    t=temps_v[1:]
    return a, t

def representation_graphique(a,t):
    t=np.array(t)
    a=np.array(a)
    moy=np.mean(a)
    plt.scatter(t,a,marker='+')
    plt.plot(t,0*t+9.8,color='red',label='F/m')
    plt.plot(t,0*t+moy,color='green', label='moyenne')
    plt.title('Delta_V/Delta_t en fonction du temps')
    plt.xlabel('temps (s)')
    plt.ylabel('en (m.s-2)')
    plt.xlim(0,1.2*max(t))
    plt.ylim(0,15)
    plt.grid()
    plt.legend()
    plt.show()

#Le programme principal--------------------------------------------

x=[...,...,...]
z=[...,...,...]
t=[...,...,...]

v_x,v_y,temps_v=calcul_vitesses(x,z,t)
a, t =calcul_deltaV_deltat(v_x,v_y,temps_v)
representation_graphique(a,t)
