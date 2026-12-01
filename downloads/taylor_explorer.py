"""
Taylor polynomial explorer for sin(x)  (Mathematical Visualisation and Exploration).

Run:   python taylor_explorer.py
Needs: numpy and matplotlib (pip install numpy matplotlib).
Use the slider to change the degree of the Taylor polynomial about x = 0.
Predict first, then move the slider and compare with your prediction.
A picture is evidence, not proof: confirm what you see with an error bound.
"""
import math
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider


def taylor_sin(x, degree):
    """Purpose: evaluate the Taylor polynomial of sin x about 0, up to the given
    odd degree, at the points x. Terms are (-1)^k x^(2k+1) / (2k+1)!."""
    x = np.asarray(x, dtype=float)
    total = np.zeros_like(x)
    for k in range((degree + 1) // 2):           # k = 0 ... (degree-1)/2
        total += (-1) ** k * x ** (2 * k + 1) / math.factorial(2 * k + 1)
    return total


def accuracy_limit(degree, tol=0.01, x_max=7.0, points=70001):
    """Purpose: find the smallest x > 0 at which |sin x - T_n(x)| first exceeds
    tol. Below this value the polynomial is accurate to within tol."""
    x = np.linspace(0.0, x_max, points)
    err = np.abs(np.sin(x) - taylor_sin(x, degree))
    bad = np.where(err > tol)[0]                 # indices where the error is too big
    return x[bad[0]] if bad.size else x_max


def omitted_term_bound(x, degree):
    """Purpose: alternating-series bound on the error at x, namely the size of the
    first omitted term x^(degree+2)/(degree+2)!. It is valid when the omitted
    terms decrease in size, as they do at x = pi for degree 1 and above."""
    return abs(x) ** (degree + 2) / math.factorial(degree + 2)


def build_explorer(start_degree=3):
    """Purpose: build the interactive figure (curves, error plot, slider) and
    return (figure, slider, update) so that the figure can also be driven or
    saved by other code, for example in a test."""
    x = np.linspace(-2 * math.pi, 2 * math.pi, 1200)
    fig, (ax_f, ax_e) = plt.subplots(2, 1, figsize=(8, 7), sharex=True)
    plt.subplots_adjust(bottom=0.18, hspace=0.12)

    # Top panel: the function and its polynomial approximation
    ax_f.plot(x, np.sin(x), "k", lw=2, label="sin x")
    (poly_line,) = ax_f.plot(x, taylor_sin(x, start_degree), "C3", lw=1.8,
                             label="Taylor polynomial")
    ax_f.set_ylim(-2.5, 2.5)
    ax_f.set_ylabel("value")
    ax_f.legend(loc="upper right")
    info = ax_f.text(0.02, 0.05, "", transform=ax_f.transAxes, fontsize=9,
                     bbox=dict(facecolor="white", alpha=0.85))

    # Bottom panel: absolute error on a log scale, with the tolerance line
    err0 = np.abs(np.sin(x) - taylor_sin(x, start_degree)) + 1e-16   # avoid log(0)
    (err_line,) = ax_e.semilogy(x, err0, "C3")
    ax_e.axhline(0.01, color="gray", ls="--", lw=1)
    ax_e.text(-2 * math.pi + 0.1, 0.012, "tolerance 0.01", fontsize=8, color="gray")
    ax_e.set_ylim(1e-8, 1e2)
    ax_e.set_xlabel("x")
    ax_e.set_ylabel("|sin x - T_n(x)|")

    # Slider: odd degrees only, because sin x is an odd function
    slider = Slider(plt.axes([0.15, 0.06, 0.7, 0.03]), "degree n", 1, 15,
                    valinit=start_degree, valstep=2)

    def update(val):
        """Purpose: redraw both panels when the slider changes."""
        n = int(slider.val)
        poly_line.set_ydata(taylor_sin(x, n))
        err_line.set_ydata(np.abs(np.sin(x) - taylor_sin(x, n)) + 1e-16)
        t_pi = taylor_sin(np.array([math.pi]), n)[0]      # value of T_n at x = pi
        info.set_text(f"degree {n}\naccurate to 0.01 for |x| < {accuracy_limit(n):.2f}\n"
                      f"T_n(pi) = {t_pi:.4f}   (sin pi = 0)\n"
                      f"omitted-term bound at pi: {omitted_term_bound(math.pi, n):.4f}")
        fig.canvas.draw_idle()

    slider.on_changed(update)
    update(start_degree)
    return fig, slider, update


if __name__ == "__main__":
    # Example usage: open the interactive window
    fig, slider, update = build_explorer()
    plt.show()
