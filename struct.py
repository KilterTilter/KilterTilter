import numpy as np
import matplotlib.pyplot as plt
import streamlit as st

G = 9.81  # m/s^2
KILTER_MASS = 710 # kg
KILTER_WEIGHT = KILTER_MASS * G
KILTER_HEIGHT = 3.66 # metres
KICKBOARD_HEIGHT = 0.6 # metres
SHED_WALL_HEIGHT = 6.0 # metres

THETA_TEXT = "Kilter board angle, θ (degrees)"
THETA_MIN = -5.0
THETA_MAX = 75.0
THETA_START = 45.0

R_TEXT = "Position of cable attachment on Kilter, r (metres)"
R_MIN = 1.0
R_MAX = KILTER_HEIGHT
R_START =2.8

X_TEXT = "Horizontal position of cable attachment to frame, x (metres)"
X_MIN = 0.0
X_MAX = 1.0
X_START = 1.0

Y_TEXT = "Vertical position of cable attachment to frame, y (metres)"
Y_MIN = KICKBOARD_HEIGHT + KILTER_HEIGHT/4.0
Y_MAX = SHED_WALL_HEIGHT
Y_START = (Y_MIN + Y_MAX) / 2.0

def statics(theta_degrees, r, x_frame, y_frame):
    """Return cable tension T and hinge reactions Rx, Ry."""
    theta = np.radians(theta_degrees)
    phi = np.arctan((r * np.sin(theta) + x_frame)/(r * np.cos(theta) + y - KICKBOARD_HEIGHT))

    with np.errstate(divide="ignore", invalid="ignore"):
        T = KILTER_WEIGHT * (KILTER_HEIGHT/2.0) * np.sin(theta)/(r * np.sin(theta + phi))
        Rx = T * np.sin(phi)
        Ry = KILTER_WEIGHT - T * np.cos(phi)
    return T, Rx, Ry


def draw_sketch(theta_degrees, r, x_frame, y_frame):
    theta = np.radians(theta_degrees)
    phi = np.arctan((r * np.sin(theta) + x_frame)/(r * np.cos(theta) + y - KICKBOARD_HEIGHT))
    kilter = np.array([KILTER_HEIGHT * np.sin(theta),
                       KILTER_HEIGHT * np.cos(theta) + KICKBOARD_HEIGHT])

    fig, ax = plt.subplots(figsize=(4, 4))
    ax.plot([0, kilter[0]], [KICKBOARD_HEIGHT, kilter[1]], lw=6, color="saddlebrown", label="Kilter")
    ax.plot([0, 0], [0, KICKBOARD_HEIGHT], lw=3, color="saddlebrown", label="Kickboard")
    ax.plot([r*np.sin(theta), -x_frame],
            [r*np.cos(theta)+KICKBOARD_HEIGHT, y_frame],
            "--", color="gray", label="cable")
    ax.plot(0, KICKBOARD_HEIGHT, "ko", markersize=8)
    ax.plot(-x_frame, y_frame, "s", color="gray")
    ax.set_xlim(-(X_MAX+1), KILTER_HEIGHT)
    ax.set_ylim(0, SHED_WALL_HEIGHT)
    ax.set_aspect("equal")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper right", fontsize=8)
    return fig


def sync(source, target):
    st.session_state[target] = st.session_state[source]


# ---- Initial values -------------------------------------------------
for key, val in {"phi_s": 45.0, "phi_n": 45.0}.items():
    st.session_state.setdefault(key, val)

st.title("Kilter Tilter")

# ---- Inputs ---------------------------------------------------------
st.subheader("Inputs")
c1, c2 = st.columns(2)

with c1:
    st.slider(
        THETA_TEXT,
        min_value=THETA_MIN,
        max_value=THETA_MAX,
        value=THETA_START,
        step=1.0,
        key="theta_slider",
        on_change=sync,
        args=("theta_slider", "theta_number"),
    )
    st.number_input(
        THETA_TEXT,
        min_value=THETA_MIN,
        max_value=THETA_MAX,
        value=THETA_START,
        step=1.0,
        key="theta_number",
        on_change=sync,
        args=("theta_number", "theta_slider"),
    )

with c2:
    x = st.number_input(
        X_TEXT,
        min_value=X_MIN,
        max_value=X_MAX,
        value=X_START,
        step=0.01,
    )
    y = st.number_input(
        Y_TEXT,
        min_value=Y_MIN,
        max_value=Y_MAX,
        value=Y_START,
        step=0.01,
    )

r = st.number_input(
    R_TEXT,
    min_value=R_MIN,
    max_value=R_MAX,
    value=R_START,
    step=0.01,
)

theta = st.session_state.theta_slider

# ---- Results --------------------------------------------------------
T, Rx, Ry = statics(theta, r, x, y)
st.subheader("Results at current angles")
st.write(f"Cable tension T = **{T:.1f} N**")
st.write(f"Hinge reaction Rx = **{Rx:.1f} N**")
st.write(f"Hinge reaction Ry = **{Ry:.1f} N**")

# ---- Sketch ---------------------------------------------------------
st.subheader("Sketch")
st.pyplot(draw_sketch(theta, r, x, y))

# ---- Graphs ---------------------------------------------------------
st.subheader("Graphs")

st.markdown("**Cable Tension and Hinge Reactions vs Kilter angle** (cable anchor fixed)")
th_range = np.linspace(THETA_MIN, THETA_MAX, 400)
T_th, Rx_th, Ry_th = statics(th_range, r, x, y)
fig1, ax1 = plt.subplots(figsize=(6, 3.5))
ax1.plot(th_range, T_th, label="T")
ax1.plot(th_range, Rx_th, label="Rx")
ax1.plot(th_range, Ry_th, label="Ry")
ax1.set_xlabel("Kilter angle θ (deg)")
ax1.set_ylabel("Force (N)")
ax1.grid(alpha=0.3)
ax1.legend()
st.pyplot(fig1)
