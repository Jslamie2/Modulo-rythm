import matplotlib.pyplot as plt
import numpy as np

def graph_modulo_results(results, title="Modulo Polynomial Results", figsize=(12, 8)):
    values = [r["value"] for r in results]
    remainders = [r["remainder"] for r in results]
    equation_results = [r["equation_result"] for r in results]
    
    fig, axes = plt.subplots(2, 2, figsize=figsize)
    fig.suptitle(title, fontsize=16, fontweight='bold')

    # Plot 1: Remainder vs Value (the "trigonometric-like" pattern)
    ax1 = axes[0, 0]
    ax1.plot(values, remainders, 'b-', linewidth=2, marker='o', markersize=4, alpha=0.7)
    ax1.fill_between(values, remainders, alpha=0.3)
    ax1.set_xlabel('Input Value')
    ax1.set_ylabel('Remainder')
    ax1.set_title('Remainder Pattern (Looks Trig-like!)')
    ax1.grid(True, alpha=0.3)
    
    # Plot 2: Scatter with color gradient
    ax2 = axes[0, 1]
    scatter = ax2.scatter(values, remainders, c=values, cmap='viridis', s=50, alpha=0.8)
    ax2.plot(values, remainders, 'r--', alpha=0.5, linewidth=1)
    plt.colorbar(scatter, ax=ax2, label='Input Value')
    ax2.set_xlabel('Input Value')
    ax2.set_ylabel('Remainder')
    ax2.set_title('Remainder Scatter (Colored by Value)')
    ax2.grid(True, alpha=0.3)
    
    # Plot 3: Equation Result growth
    ax3 = axes[1, 0]
    ax3.semilogy(values, np.abs(equation_results), 'g-', linewidth=2, marker='s', markersize=3)
    ax3.set_xlabel('Input Value')
    ax3.set_ylabel('|Equation Result| (log scale)')
    ax3.set_title('Equation Result Growth')
    ax3.grid(True, alpha=0.3, which='both')
    
    # Plot 4: Histogram of remainders
    ax4 = axes[1, 1]
    ax4.hist(remainders, bins=20, color='purple', alpha=0.7, edgecolor='black')
    ax4.set_xlabel('Remainder Value')
    ax4.set_ylabel('Frequency')
    ax4.set_title('Distribution of Remainders')
    ax4.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()
    
    return fig
