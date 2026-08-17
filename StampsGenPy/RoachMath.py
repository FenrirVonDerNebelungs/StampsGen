import math
import numpy as np
import random

#constants
rand_seed_0=571942
rand_seed_1=9563274
rand_seed_2=2493458
rand_seed_3=760385

def powerXseries(x,n):# 1 + x+x^2 + x^3 +...x^n
    # multiply by x the series S
    # ends up with x*S - S = x^(n+1)-1
    X_N1=x**(n+1)
    X_N1_1=X_N1 - 1.0
    X_1=x-1.0
    if X_1==0.0:
        return 1 + n
    return X_N1_1/X_1

def angTo2Pi(angIn):
    ang=angIn
    twoPi=2.0*math.pi
    while ang>=twoPi:
        ang-=twoPi
    while ang<0.0:
        ang+=twoPi
    return ang
    

class gaussianInt:
    def __init__(self,
                 sigma,
                 x0=0.0,
                 max_in_sigmas=3,
                 N=1000):
        self.sigma=abs(sigma)
        if(self.sigma==0):
            return
        self.x0=x0
        self.max=max_in_sigmas*sigma
        if(self.max<0):
            return
        self.N=N
        self.gauss_mult_fact=1.0/sigma*math.sqrt(2*math.pi)#set to 1/sigma*sqrt(2pi)
        self.I=[] #half side of CDF normalized somewhat incorrectly so that at the end of the computed range the CDF is 1 this avoids a bump on the end when computing gauss rand point loc
        self.I2D=[] #integral setup such that as rings get larger the prob is scaled up roughly by the ring area
        self.X=[] #used for tracking the points at the end of each bar of CDF
        # calculate the gaussian half integral
        self.deltaX=self.max/self.N
        X_mid=0.0
        total_int=0.0
        total_int2D=0.0 #ring gauss
        unitArea=self.deltaX**2 #ring gauss, ignore the 2pi since it cancels out
        X_lo=0.0 #ring gauss
        deltaHalf=self.deltaX/2.0
        #calculate the cumulative distribution function, this is in coords one high for X
        for i_int in range(self.N):
            X_hi=i_int*self.deltaX+self.deltaX
            self.X.append(X_hi)
            X_mid=X_hi-deltaHalf
            gvalue=self.gauss(X_mid+self.x0)
            total_int+=gvalue #really gvalue*deltaX but this is going to be normalized anyway
            self.I.append(total_int)
            #scale the 2D gaussian by its ring area
            ringArea=(X_hi**2-X_lo**2) #ignore the 2pi again
            normFac=ringArea/unitArea
            gvalue2D=gvalue*normFac
            total_int2D+=gvalue2D
            self.I2D.append(total_int2D)
            X_lo=X_hi
        #normalize the cumulative distribution function
        for i_int in range(self.N):
            self.I[i_int]/=total_int
            self.I2D[i_int]/=total_int2D
        return 

    def gauss(self,x):
        expfac= np.exp(-(x-self.x0)**2/(2* self.sigma**2))
        return self.gauss_mult_fact*expfac

    def randPt(self,seed=1246): #actually semi-random since is renormalized so that it stayes in the computed gaussian
        rand01=random.random()#random float in range 0.0 to 1.0
        signpos=False
        integratedProb=rand01-0.5 #random number from -1/2 to +1/2
        integratedProb*=2.0 #random float number from -1 to +1
        if  integratedProb >= 0.0:
            signpos=True
        else:
            integratedProb=abs(integratedProb)
        retPt=0.0
        for i_int in range(self.N):
            if(self.I[i_int]>integratedProb):
                retPt=self.X[i_int]
                break
        if not signpos:
            retPt*=-1
        retPt+=self.x0
        return retPt

    def randPt2D(self,seed=35024): #actually semi-random since is renormalized so that it stayes in the computed gaussian
        rand01=random.random()#random float in range 0.0 to 1.0
        signpos=False
        integratedProb=rand01-0.5 #random number from -1/2 to +1/2
        integratedProb*=2.0 #random float number from -1 to +1
        if  integratedProb >= 0.0:
            signpos=True
        else:
            integratedProb=abs(integratedProb)
        retPt=0.0
        for i_int in range(self.N):
            if(self.I2D[i_int]>integratedProb):
                retPt=self.X[i_int]
                break
        if not signpos:
            retPt*=-1
        retPt+=self.x0
        return retPt

    def randAng(self,seed=54234):
        rand01=random.random()
        return 2.0*math.pi*rand01

    def rand2D(self,center=[0.0, 0.0],seed=9278):
        dr=self.randPt2D(seed)
        ang=self.randAng()
        X=[dr*math.sin(ang), dr*math.cos(ang)]
        offset=[0.0,0.0]
        for i in range(2):
            offset[i]=X[i]+center[i]
        return offset

class A_gaussianInt:
    def __init__(self,
                 sigma_hi,
                 sigma_lo,
                 x0=0.0,
                 max_in_sigmas=3,
                 N=1000):
        self.gaussInt_hi=gaussianInt(sigma_hi,x0,max_in_sigmas,N)
        self.gaussInt_lo=gaussianInt(sigma_lo,x0,max_in_sigmas,N)
        return
    
    def randPt(self,seed=419624):
        hi_pt = self.gaussInt_hi.randPt(seed)
        lo_pt = self.gaussInt_lo.randPt(seed)
        ret_pt = hi_pt
        if ret_pt<0.0:
            ret_pt=-abs(lo_pt)
        return ret_pt