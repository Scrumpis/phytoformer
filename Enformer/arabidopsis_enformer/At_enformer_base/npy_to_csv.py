import numpy as np

# Load a tensor
tensor = np.load("tensors/tensor_0.npy")  # example path

# Save entire 2D array to CSV
np.savetxt("tensor_0.csv", tensor, delimiter=",")
