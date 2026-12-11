"""Train the tempo network and save it for the API."""

import numpy as np
import torch
from torch import nn

from pacedj.beat import FIRST_LAG, LAST_LAG

FIRST_BPM = 60
LAST_BPM = 200
EPOCHS = 40
BATCH_SIZE = 64


def load(name: str) -> tuple[torch.Tensor, torch.Tensor]:
    with np.load(f"data/{name}.npz") as data:
        features = torch.from_numpy(data["features"])
        classes = torch.from_numpy(data["labels"].round().astype(np.int64) - FIRST_BPM)
    return features, classes


torch.manual_seed(0)
train_x, train_y = load("train")
val_x, val_y = load("validation")

network = nn.Sequential(
    nn.Linear(LAST_LAG - FIRST_LAG, 128),
    nn.ReLU(),
    nn.Dropout(0.3),
    nn.Linear(128, 128),
    nn.ReLU(),
    nn.Dropout(0.3),
    nn.Linear(128, LAST_BPM - FIRST_BPM + 1),
)
loss_function = nn.CrossEntropyLoss()
optimizer = torch.optim.AdamW(network.parameters(), lr=1e-3)

for epoch in range(1, EPOCHS + 1):
    network.train()
    for batch in torch.randperm(len(train_x)).split(BATCH_SIZE):
        loss = loss_function(network(train_x[batch]), train_y[batch])
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

    if epoch == 1 or epoch % 5 == 0:
        network.eval()
        with torch.no_grad():
            train_loss = loss_function(network(train_x), train_y).item()
            val_loss = loss_function(network(val_x), val_y).item()
        print(f"epoch {epoch:2}   train {train_loss:.2f}   validation {val_loss:.2f}")

linear_layers = [layer for layer in network if isinstance(layer, nn.Linear)]
weights = {"first_bpm": np.array(FIRST_BPM)}
for number, layer in enumerate(linear_layers):
    weights[f"weight{number}"] = layer.weight.detach().numpy()
    weights[f"bias{number}"] = layer.bias.detach().numpy()
np.savez("src/pacedj/tempo_model.npz", **weights)
print("Saved src/pacedj/tempo_model.npz")
