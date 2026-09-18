import pickle
import random
import os

MODEL_PATH="static/models/chaotic_keys.pkl"

print("Generating Chaotic Parameters")

r=random.uniform(3.9,4.0)
x0=random.uniform(0.2,0.8)

iterations=10000

sequence=[]

x=x0

for i in range(iterations):

    x=r*x*(1-x)

    sequence.append(x)

keys={
    "r":r,
    "x0":x0,
    "sequence":sequence
}

with open(MODEL_PATH,"wb") as f:

    pickle.dump(keys,f)

print("Chaotic Parameters Saved:",MODEL_PATH)