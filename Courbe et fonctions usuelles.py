# Créé par Eleve, le 16/10/2026 en Python 3.7
from fractions import Fraction
import numpy as np
import matplotlib.pyplot as plt

def fx(x):
    x=x
    return x

def fxmoins(x):
    x= -x
    return x

def fx2(x):
    x=x**2
    return x


def fx3(x):
    x=x**3
    return x


def fxn(x,n):
    x= x**n
    return x


def fxx(x):
    x=x**x
    return x

def f1x(x):
    x=1/x
    return x

print(f1x(8))

def fsin(x):
    return np.sin(x)

print(fsin(0))

def ftan(x):
    return np.tan(x)

def fxVA(x):
    return np.abs(x)

print(fxVA(-5))

def fxrad(x):
    x=x**0.5
    return x

def tracer():
    x = np.linspace(-1, 1, 200)
    q=int(input("Nb entre 1 et 12"))
    if q <= 6:
        x = np.linspace(-10, 10, 2000)
        plt.plot(x, fx(x), label='linéaire')
    if q==2 :
        plt.plot(x, fx2(x), label='quadratique')
    if q==3 :
        plt.plot(x, fx2(x), label='quadratique')
        plt.plot(x, fx3(x), label='cubique')
    if q==4:
        plt.plot(x, fx2(x), label='quadratique')
        plt.plot(x, fx3(x), label='cubique')
        plt.plot(x, fxx(x), label='f(x)=x^x')
    if q==5:
        plt.plot(x, fxrad(x), label='radical')
    if q==6:
        plt.plot(x, fxmoins(x), label='opposé')
    if q==7 :
        plt.plot(x, fxVA(x), label='valeur absolue')
    elif q==8:
        stop = 4*np.pi
        x = np.linspace(0, stop, 2000)
        plt.plot(x, fsin(x), label='sinusoide')
    elif q==9:
        x1 = np.linspace(-0.5, -0.001, 500)
        x2 = np.linspace(0.001, 0.5, 500)
        plt.plot(x1, f1x(x1), label='inverse')
        plt.plot(x2, f1x(x2))
    elif q==10:
        x1 = np.linspace(-3, 1/4, 2000)
        x2 = np.linspace(1/4, 3, 2000)
        x3 = np.linspace(-3, -3/2, 2000)
        x4 = np.linspace(-3/2, 3, 2000)
        plt.plot(x1, -4*x1+1, label='4x-1')
        plt.plot(x2, 4*x2-1)
        plt.plot(x3, -2*x3-3, label='2x+3')
        plt.plot(x4, 2*x4+3)
    elif q==11 :
        x1 = np.linspace(-5, 5, 20000)
        plt.plot(x1, 3*x1**2, label='quadratique')
    elif q==12 :
        v = 50
        g = 9.81
        k = g / v**2
        a = np.pi/4
        stop = np.sin(2*a)/k
        x = np.linspace( 0, stop, 2000)
        plt.plot(x, -(k/2)*x**2 + 1/(2*k), label='p')
        plt.plot(x, -(k/(2*np.cos(a)**2))*x**2 + np.tan(a)*x, label='P')
    elif q==13 :
        x = np.linspace( 0, 3, 2000)
        plt.plot(x, np.exp(x), label='exp')
        plt.plot(x, fx(x), label='linéaire')
    plt.title('Mon graphique')
    plt.xlabel('X')
    plt.ylabel('Y')
    plt.legend()
    plt.show()

tracer()
