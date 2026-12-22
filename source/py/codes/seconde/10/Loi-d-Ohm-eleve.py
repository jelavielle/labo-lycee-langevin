import numpy as np
import matplotlib.pyplot as plt

# U et I sont à compléter
# Tableau entre crochets, nombres séparés d'une virgule
U = np.array([...,...,...])
I = np.array([...,...,...])

#Tracé de la courbe
plt.grid()
plt.title('Caractéristique tension-intensité')
plt.xlabel('I(en A)')
plt.ylabel('U(en V)')
plt.plot(I,U,'+',label= 'Points issus de la mesure')
plt.legend()

'''
# Effectuer une regression linéaire et la tracer (afficher le graphique)
Umod = np.polyfit(I,U,1)
print('Um =', Umod[0],'x','I','+',Umod[1])

Reg = np.poly1d(Umod)
x = np.linspace(1.2*min(I), 1.2*max(I))
y = Reg(x)
plt.plot(x, Reg(x))

plt.show()
'''
#Remarque : la deuxième étape est mise en standby (en commentaire), à l'aide du triple quote '''
