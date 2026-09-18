import os
import torch
import torch.nn as nn
import torch.optim as optim
from PIL import Image
import numpy as np
from torchvision import transforms

DATASET_PATH="../../../Dataset"

MODEL_PATH="static/models/dcnn_model.pth"

device=torch.device("cuda" if torch.cuda.is_available() else "cpu")

transform=transforms.Compose([
    transforms.Resize((128,128)),
    transforms.ToTensor()
])

class DCNN(nn.Module):

    def __init__(self):
        super(DCNN,self).__init__()

        self.conv=nn.Sequential(
            nn.Conv2d(1,16,3,padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),

            nn.Conv2d(16,32,3,padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),

            nn.Conv2d(32,64,3,padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2)
        )

        self.fc=nn.Sequential(
            nn.Flatten(),
            nn.Linear(64*16*16,128),
            nn.ReLU(),
            nn.Linear(128,32)
        )

    def forward(self,x):

        x=self.conv(x)
        x=self.fc(x)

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

model=DCNN().to(device)

optimizer=optim.Adam(model.parameters(),lr=0.001)

loss_fn=nn.MSELoss()

print("Training DCNN")

for epoch in range(10):

    optimizer.zero_grad()

    output=model(data)

    target=torch.zeros_like(output)

    loss=loss_fn(output,target)

    loss.backward()

    optimizer.step()

    print("Epoch:",epoch,"Loss:",loss.item())

torch.save(model.state_dict(),MODEL_PATH)

print("DCNN Model Saved:",MODEL_PATH)