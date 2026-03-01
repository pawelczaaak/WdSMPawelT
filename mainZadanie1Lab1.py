import math
import matplotlib.pyplot as plot

A = 16807
B = 0
C = 2147483647

aktuSeed = 1

def ustaw_seed(seed):
    global aktuSeed
    if seed is not None:
        aktuSeed = seed
    else:
        aktuSeed = 12345

def generatorU():
    global aktuSeed
    # x_n+1 = (a * x_n + b) mod c
    aktuSeed = (A * aktuSeed + B) % C
    return aktuSeed / C


def generujPoissona(lam, iloscLiczb):
    dane = []
    q = math.exp(-lam)

    for i in range(iloscLiczb):
        X = -1
        S = 1.0
        while S > q:
            U = generatorU()
            S = S * U
            X = X + 1
        dane.append(X)
    return dane


def generujNormalny(mu, sigma, iloscLiczb):
    dane = []

    for i in range(iloscLiczb):
        U1 = generatorU()
        U2 = generatorU()

        Z0 = math.sqrt(-2.0 * math.log(U1)) * math.cos(2.0 * math.pi * U2)

        X = mu + sigma * Z0
        dane.append(X)
    return dane

WYWOLANIA = 10000

ustaw_seed(42)

danePoisson = generujPoissona(lam=5, iloscLiczb=WYWOLANIA)
daneNormalny = generujNormalny(mu=10, sigma=2, iloscLiczb=WYWOLANIA)

# wykres poissona
plot.figure(1)
plot.title("rozklad poissona lambda=5")
plot.hist(danePoisson, bins=15)
plot.xlabel("warotsc")
plot.ylabel("ilosc wystapien")

# wykres normalny
plot.figure(2)
plot.title("rozklad norm mu=10 sigma=2")
plot.hist(daneNormalny, bins=100)
plot.xlabel("wartosc")
plot.ylabel("ilosc wystapien")

plot.show()
