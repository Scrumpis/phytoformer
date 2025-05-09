import matplotlib.pyplot as plt

# Choose a TSS
example_index = 0
track_index = 42

signal = all_preds[example_index][:, track_index]  # shape: [1536]
x = np.linspace(-98_304, 98_304, num=1536)  # bin positions around TSS

plt.figure(figsize=(10, 4))
plt.plot(x, signal)
plt.axvline(0, color='red', linestyle='--')  # mark TSS
plt.title(f'Predicted Track #{track_index} at TSS {example_index}')
plt.xlabel('Position relative to TSS (bp)')
plt.ylabel('Predicted signal')
plt.grid(True)
plt.tight_layout()
plt.show()
