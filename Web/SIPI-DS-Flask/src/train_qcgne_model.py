import os
import torch
import torch.nn as nn
import torch.optim as optim
from PIL import Image
import numpy as np
from torchvision import transforms

DATASET_PATH="../../../Dataset"

MODEL_PATH="static/models/qcgne_model.pth"

device=torch.device("cuda" if torch.cuda.is_available() else "cpu")

transform=transforms.Compose([
    transforms.Resize((64,64)),
    transforms.ToTensor()
])

class QCGNE(nn.Module):

    def __init__(self):

        super(QCGNE,self).__init__()

        self.fc1=nn.Linear(4096,1024)
        self.fc2=nn.Linear(1024,512)
        self.fc3=nn.Linear(512,256)

        self.relu=nn.ReLU()

    def forward(self,x):

        x=x.view(x.size(0),-1)

        x=self.relu(self.fc1(x))
        x=self.relu(self.fc2(x))
        x=self.fc3(x)

        return x


def load_dataset():

    data=[]

    for f in os.listdir(DATASET_PATH):

        if f.lower().endswith(("png","jpg","jpeg","bmp","tif","tiff")):

            img=Image.open(os.path.join(DATASET_PATH,f)).convert("L")

            img=transform(img)

            data.append(img)

    return torch.stack(data)


print("Loading Dataset")

data=load_dataset().to(device)

model=QCGNE().to(device)

optimizer=optim.Adam(model.parameters(),lr=0.001)

loss_fn=nn.MSELoss()

print("Training Quantum Graph Model")

for epoch in range(10):

    optimizer.zero_grad()

    output=model(data)

    target=torch.zeros_like(output)

    loss=loss_fn(output,target)

    loss.backward()

    optimizer.step()

    print("Epoch:",epoch,"Loss:",loss.item())

torch.save(model.state_dict(),MODEL_PATH)

print("QCGNE Model Saved:",MODEL_PATH)