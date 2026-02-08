import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from sklearn.model_selection import train_test_split

# 1. Generate Synthetic Data
def generate_data(n_samples=1000):
    np.random.seed(42)
    X = np.random.rand(n_samples, 1) * 10  # Features: range [0, 10]
    # True relationship: y = 2x + 3 + noise
    noise = np.random.randn(n_samples, 1)
    y = 2 * X + 3 + noise
    return X, y

# 2. Split into Train/Test
X_numpy, y_numpy = generate_data()
X_train, X_test, y_train, y_test = train_test_split(X_numpy, y_numpy, test_size=0.2, random_state=42)

# Convert to PyTorch tensors
X_train_tensor = torch.tensor(X_train, dtype=torch.float32)
y_train_tensor = torch.tensor(y_train, dtype=torch.float32)
X_test_tensor = torch.tensor(X_test, dtype=torch.float32)
y_test_tensor = torch.tensor(y_test, dtype=torch.float32)

print(f"Data shapes - Train: {X_train_tensor.shape}, Test: {X_test_tensor.shape}")

# 3. Define Linear Regression Model
class LinearRegressionModel(nn.Module):
    def __init__(self):
        super(LinearRegressionModel, self).__init__()
        self.linear = nn.Linear(1, 1)  # Input dim: 1, Output dim: 1

    def forward(self, x):
        return self.linear(x)

model = LinearRegressionModel()

# 4. Define Loss and Optimizer
criterion = nn.MSELoss()
optimizer = optim.SGD(model.parameters(), lr=0.01)

# 5. Train the Model
num_epochs = 1000
for epoch in range(num_epochs):
    # Forward pass
    outputs = model(X_train_tensor)
    loss = criterion(outputs, y_train_tensor)
    
    # Backward pass and optimization
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
    
    if (epoch+1) % 100 == 0:
        print(f'Epoch [{epoch+1}/{num_epochs}], Loss: {loss.item():.4f}')

# 6. Evaluate
model.eval()
with torch.no_grad():
    predicted = model(X_test_tensor)
    test_loss = criterion(predicted, y_test_tensor)
    print(f'Test Loss: {test_loss.item():.4f}')

    # Check learned parameters
    w, b = model.linear.weight.item(), model.linear.bias.item()
    print(f'Learned parameters: w = {w:.4f}, b = {b:.4f}')
    print(f'True parameters:    w = 2.0000, b = 3.0000')
