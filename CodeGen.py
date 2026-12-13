# Créé par Eleve, le 13/09/2026 en Python 3.7
#Le code génétique

def Nucleo (a):
    if a== "U":
        return 1
    if a== "C":
        return 2
    if a== "A":
        return 3
    if a== "G":
        return 4

#print(Nucleo("A"))

def CodeGen (a,b,c):
    if a==1 :
        if b==1 :
            if c==1 or c==2:
                e="phe"
            if c==3 or c==4:
                e="leu"
        if b==2 :
            e="ser"
        if b==3 :
            if c==1 or c==2:
                e="ptyr"
            if c==3 or c==4:
                return
        if b==4:
            if c==1 or c==2:
                e="cys"
            if c==3 :
                return
            if c==4 :
                e="try"
    if a==2 :
        if b==1:
            e="leu"
        elif b==2:
            e="pro"
        elif b==3:
            if c==1 or c==2:
                e="his"
            if c==3 or c==4:
                e="glu"
        else :
            e="arg"
    if a==3 :
        if b==1 :
            if c==1 or c==2 or c==3 :
                e="tiso"
            if c==4:
                e="met"
        if b==2 :
            e="thr"
        if b==3 :
            if c==1 or c==2:
                e="asp"
            if c==3 or c==4:
                e="lys"
        if b==4 :
            if c==1 or c==2:
                e="ser"
            if c==3 or c==4:
                e="arg"
    if a==4 :
        if b==1 :
            e="val"
        if b==2 :
            e="ala"
        if b==3 :
            if c==1 or c==2:
                e="aca"
            if c==3 or c==4:
                e="acg"
        if b==4 :
            e="gly"
    return e

print(CodeGen((Nucleo("A")),(Nucleo("C")),(Nucleo("G"))))

def LADN (x):
    l=len(x)
    for k in range(l//3):
        L=k*3
        a= x[L]
        b= x[L+1]
        c= x[L+2]
        print(a)
        print(b)
        print(c)
    return

print(LADN("ACGUGCAGU"))





def A2C (x):
    l=len(x)
    for k in range(l//3):
        L=k*3
        a= x[L]
        b= x[L+1]
        c= x[L+2]
        print(CodeGen((Nucleo(a)),(Nucleo(b)),(Nucleo(c))))
    return


print(A2C("AUGCAACGGUCGCCGCUGGAAAAGGCUAGCGUGGUGUCCAAACUCUUCUUCUCAUGGACCAGACCCAUGUGAGGAGGAUCAUCAAGCAAUGGUGAUU"))


