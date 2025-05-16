import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import linregress

# Load CSV
df = pd.read_csv("correlations_chr4.csv")

# Remove rows with missing correlation values
df = df.dropna(subset=["correlation"])

# Create x values: just use index as a proxy for gene order
df["index"] = range(len(df))

# Linear regression
slope, intercept, r_value, p_value, std_err = linregress(df["index"], df["correlation"])
regression_line = intercept + slope * df["index"]

# Plot
plt.figure(figsize=(10, 6))
sns.scatterplot(x="index", y="correlation", data=df, s=25, alpha=0.6, label="Genes")
plt.plot(df["index"], regression_line, color="red", label=f"Linear fit (r={r_value:.2f})")
plt.axhline(0, color="gray", linestyle="--", linewidth=1)

# Labels and save
plt.title("CAGE vs Enformer Correlation (Chr4)")
plt.xlabel("Gene index")
plt.ylabel("Pearson correlation")
plt.legend()
plt.tight_layout()
plt.savefig("correlation_scatter_chr4.png", dpi=300)
