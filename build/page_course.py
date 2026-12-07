"""The animation course: a hub page plus one page per group of lectures."""
from common import *
import anim_code as A
import course_mech as M
import course_num as Nm
import course_basics as B
import site_style

COURSE = [
    ("animation.html", "0", "Course map"),
    ("anim-foundations.html", "1", "Foundations"),
    ("anim-first.html", "2", "First animations"),
    ("anim-collisions.html", "3", "Collisions"),
    ("anim-vectors.html", "4", "Vectors & rotation"),
    ("anim-mechanics.html", "5", "Pendulums & friction"),
    ("anim-methods.html", "6", "Numerical methods"),
    ("anim-fields.html", "7", "Waves, quantum & Monte Carlo"),
    ("anim-labs.html", "8", "Physics in motion"),
]
CREDIT = ('<p class="credit">Based on Francisco Moura\'s lecture series <i>Introduction to Python and Matplotlib</i> '
          'and his numerical-methods tutorials. The code is adapted, re-run and commented; every '
          'GIF here was produced by the code shown above it.</p>')


def gif(path, caption):
    return fig(path, caption, caption)


def cg(name, caption):          # course gif
    return gif(f"assets/course/{name}", caption)


def course_page(filename, title, h1, lede, sections):
    idx = [c[0] for c in COURSE].index(filename)
    prev_ = COURSE[idx - 1] if idx > 0 else None
    next_ = COURSE[idx + 1] if idx + 1 < len(COURSE) else None
    pager = '<div class="pager">'
    if prev_:
        pager += f'<a href="{prev_[0]}"><span class="k">← Previous</span>{prev_[2]}</a>'
    if next_:
        pager += f'<a class="next" href="{next_[0]}"><span class="k">Next →</span>{next_[2]}</a>'
    pager += "</div>"
    n, t = COURSE[idx][1], COURSE[idx][2]
    eyebrow = "Animation course · learning matplotlib" if n == "0" else f"Animation course · Part {n} of 8"
    register(filename, "animation", title, eyebrow, h1, lede, sections,
             nav=("Course map" if n == "0" else f"{n} · {t}"), after=pager)


# ======================================================================= hub
def hub():
    S = []
    S.append(("about", "About this course", section("about", "Start here", "About this course",
        prose("Animating physics in Python with Matplotlib. The course follows the order of the original lectures: plotting foundations, first animations, collisions, vectors and rotated objects, pendulums and "
              "friction, then the numerical methods behind simulations (Euler to RK4, Verlet, Boris) and field and "
              "quantum simulations (finite differences, Crank–Nicolson, split-step Fourier, Monte Carlo). The last part "
              "applies all of it to physics from lab experiments.") + CREDIT)))

    cards = "".join(
        f'<a class="card" href="{h}"><span class="k">Part {n}</span><h3>{t}</h3><p>{d}</p><span class="go">Open →</span></a>'
        for (h, n, t), d in zip(COURSE[1:], [
            "Python essentials, NumPy, the eight basic plot types, reading data tables, subplots, saving figures. (Lectures 1, 1.5, 2)",
            "FuncAnimation, growing curves, moving markers, a two-panel motion vs graph view, Jupyter and saving. (Lectures 2–3)",
            "Elastic and inelastic collisions in 1D, a 2D billiard with impulses, a bouncing ball with restitution. (Lecture 4)",
            "quiver arrows, Affine2D rotations, projectile vectors, air resistance and terminal velocity. (Lectures 4.5–5)",
            "Pendulum forces, driven resonance, an inclined plane and a bowl with friction, all with Euler–Cromer. (Lectures 6–7)",
            "Euler, Euler–Cromer, RK4, Adams–Bashforth, Verlet; damped spring with RK4; the Boris pusher for charged particles.",
            "1D/2D wave equations (FDTD, absorbing layers), Crank–Nicolson diffusion, split-step Schrödinger, the Potts model.",
            "Standing waves, a heated rod, a diffraction sweep, a tidally locked planet and NMR precession.",
        ]))
    S.append(("map", "Course map", section("map", "Parts", "Course map", f'<div class="grid">{cards}</div>')))

    S.append(("anatomy", "Anatomy of an animation", section("anatomy", "Core idea", "The anatomy of every animation",
        prose("A matplotlib animation is a flip-book: build a figure <b>once</b>, then a function you write changes what's "
              "drawn, frame by frame. <code>FuncAnimation</code> calls that function over and over.")
        + '<div class="steps">'
          '<div class="step"><h4>Physics / data</h4><p>Arrays of what to show, ideally computed before animating.</p></div>'
          '<div class="step"><h4>Figure, built once</h4><p>Axes, limits, labels, and <i>empty</i> artists to fill in later.</p></div>'
          '<div class="step"><h4>update(frame)</h4><p>Changes those artists for frame number <code>frame</code> and returns them.</p></div>'
          '<div class="step"><h4>FuncAnimation</h4><p>Calls <code>update</code> per frame; then <code>plt.show()</code> or <code>anim.save()</code>.</p></div>'
          '</div>'
        + code(M.FREEFALL, "python", "the smallest complete example: a curve drawn over time"))))

    S.append(("two-ways", "Two ways to drive it", section("two-ways", "Design choice", "Two ways to drive an animation",
        table(["", "Live state (the lectures' style)", "Simulate first, animate second (recommended)"], [
            ["How", "Positions and velocities are <code>global</code> variables; <code>update</code> advances the physics one step and draws", "A loop fills arrays with the whole trajectory; <code>update(i)</code> only looks up step <code>i</code>"],
            ["Pros", "Short; feels like a real-time simulation", "Can plot, check energy, or re-style without re-running; frames can skip steps; no hidden state"],
            ["Cons", "<code>FuncAnimation</code> also calls <code>update</code> once to initialise, and again if you show <i>and</i> save, so the state silently advances", "Needs memory for the arrays (rarely a problem)"],
        ])
        + code("""
            # live state: the physics happens inside update
            x, v = 0.0, 2.0
            def update(frame):
                global x, v                # needed because we re-assign them
                x += v * dt
                ball.set_data([x], [0])
                return ball,

            # simulate first: update only reads
            t = np.arange(0, 10, dt)
            x = x0 + v * t                 # or a loop that fills an array
            def update(i):
                ball.set_data([x[i]], [0])
                return ball,
            """, "python", "the same animation both ways")
        + callout("tip", None, "With live state, give <code>FuncAnimation</code> an <code>init_func</code> that resets the "
                  "variables, or re-run the setup cell before saving. Otherwise the saved file starts where the on-screen "
                  "animation stopped."))))

    S.append(("saving", "Saving & sharing", section("saving", "Output", "Saving and sharing",
        code(A.SAVING, "python", "GIF, MP4 or a single frame")
        + code("""
            import matplotlib
            matplotlib.use('Agg')          # no window: render straight to files (servers, batch jobs)
            import matplotlib.pyplot as plt
            """, "python", "rendering without a screen")
        + table(["Format", "Good for", "Watch out for"], [
            ["GIF (<code>writer='pillow'</code>)", "Websites, Teams, slides; loops; no installs", "Large files; 256 colours. Keep dpi ≈ 70–100, frames &lt; 200"],
            ["MP4 (<code>writer='ffmpeg'</code>)", "PowerPoint/Keynote, long or smooth videos", "Needs ffmpeg (<code>brew install ffmpeg</code> / <code>conda install ffmpeg</code>)"],
            ["<code>HTML(anim.to_jshtml())</code>", "Viewing inside Jupyter", "Every frame is stored in the notebook"],
        ]))))

    S.append(("trouble", "Troubleshooting", section("trouble", "When it breaks", "Troubleshooting",
        table(["Symptom", "Likely cause", "Fix"], [
            ["Only the first frame shows (Jupyter)", "Inline backend draws once", "<code>HTML(anim.to_jshtml())</code> or <code>%matplotlib widget</code>"],
            ["Warning: animation was deleted", "Not stored in a variable", "<code>anim = FuncAnimation(...)</code>"],
            ["<code>set_data</code> complains it needs a sequence", "Single numbers passed", "Wrap in lists: <code>ball.set_data([x], [y])</code>"],
            ["Objects pass through each other", "Collision test fires every step while overlapping", "Only collide when approaching (<code>v1 &gt; v2</code>, or \\(\\vec v_{rel}\\cdot\\hat n &lt; 0\\))"],
            ["Energy grows in an oscillator", "Plain Euler", "Euler–Cromer, Verlet or RK4"],
            ["Arrows of very different sizes", "Each <code>quiver</code> auto-scales separately", "<code>scale_units='xy', angles='xy', scale=1</code> + your own display factor"],
            ["Saved file starts mid-motion", "Global state already advanced", "Simulate first, or reset in <code>init_func</code>"],
            ["Text/arrows don't update with <code>blit=True</code>", "Not returned from <code>update</code>", "Return every artist that changes"],
            ["3D or <code>ax.clear()</code> animations look wrong", "Blitting can't handle full redraws", "<code>blit=False</code>"],
            ["MP4 save fails", "ffmpeg missing", "Install ffmpeg, or save a GIF"],
        ]))))

    S.append(("cheats", "Cheat sheet", section("cheats", "Reference", "What to update on each artist",
        table(["Artist", "Create", "Update"], [
            ["Line", "<code>ln, = ax.plot([], [])</code>", "<code>ln.set_data(x, y)</code>, <code>ln.set_ydata(y)</code>"],
            ["Marker", "<code>pt, = ax.plot([], [], 'o')</code>", "<code>pt.set_data([x], [y])</code>"],
            ["Scatter", "<code>sc = ax.scatter(x, y)</code>", "<code>sc.set_offsets(np.column_stack([x, y]))</code>"],
            ["Text", "<code>tx = ax.text(0.02, 0.9, '', transform=ax.transAxes)</code>", "<code>tx.set_text(f'...')</code>"],
            ["Image", "<code>im = ax.imshow(A, vmin=…, vmax=…)</code>", "<code>im.set_data(A_new)</code>"],
            ["Arrow (quiver)", "<code>q = ax.quiver(0, 0, 0, 0, scale_units='xy', angles='xy', scale=1)</code>", "<code>q.set_offsets([x, y])</code>; <code>q.set_UVC(u, v)</code>"],
            ["Circle", "<code>c = ax.add_patch(Circle((0, 0), r))</code>", "<code>c.set_center((x, y))</code>"],
            ["Rotated rectangle", "<code>r = ax.add_patch(Rectangle((-w/2, -h/2), w, h))</code>", "<code>r.set_transform(Affine2D().rotate(a).translate(x, y) + ax.transData)</code>"],
            ["3D line", "<code>ln, = ax3d.plot([], [], [])</code>", "<code>ln.set_data_3d(x, y, z)</code>"],
        ]))))

    return course_page("animation.html", "Animation course · Joana's Physics Notebook",
                    "Animating physics with <em>Python</em>",
                    "A course in eight parts, from the first <code>plt.plot</code> to quantum wave packets, built "
                    "while learning from Francisco Moura's lectures. Every example is runnable, and every animation "
                    "was produced by the code beside it, drawn in the site's dark plot style (Part 1 shows how).", S)


# ================================================================ part 1
def foundations():
    S = []
    S.append(("python", "Python essentials", section("python", "Lecture 1", "Python essentials for physics",
        table(["Idea", "Example", "Note"], [
            ["Variables", "<code>g = 9.81</code>, <code>name = 'Moura'</code>, <code>on = True</code>", "No type declarations"],
            ["Powers", "<code>a**2</code>", "Not <code>a^2</code> (that's bitwise XOR)"],
            ["Loops", "<code>for t in times:</code>", "Indentation is part of the syntax"],
            ["Conditions", "<code>if E &lt; 0: ... elif E == 0: ... else: ...</code>", "Bound / limit / scattering states"],
            ["Functions", "<code>def kinetic_energy(m, v): return 0.5*m*v**2</code>", "Reuse physical models"],
            ["f-strings", "<code>f'T = {period:.4f} s'</code>", "<code>:.4f</code> = 4 decimals, <code>:.2e</code> = scientific"],
            ["Text to numbers", "<code>[float(s) for s in '25.4, 26.1'.split(',')]</code>", "Sensor data often arrives as text"],
        ])
        + "<h3>NumPy: why arrays beat lists</h3>"
        + prose("A Python list needs a loop for every calculation; a NumPy array applies the maths to every element at once "
                "(vectorisation), which is shorter and around 100× faster.")
        + code("""
            import numpy as np

            t = np.linspace(0, 10, 11)     # 11 points from 0 to 10 inclusive (for plotting)
            s = np.arange(0, 10, 0.5)      # fixed step 0.5, stops BEFORE 10
            z = np.zeros(100)              # an array to fill later

            y = 0.5 * 9.81 * t**2          # whole array at once: no loop
            print(np.sin(t[:3]), y.max(), y.mean())
            """, "python", "creating and using arrays"))))

    S.append(("gallery", "The eight basic plots", section("gallery", "Lecture 1", "The eight basic plot types",
        prose("Almost every scientific figure is one of these, or several combined.")
        + gif("assets/course/plot_gallery.png", "Generated by the code below.")
        + code(B.GALLERY, "python", "all eight in one figure")
        + callout("tip", None, "<code>projection='3d'</code> is all that's needed in modern matplotlib; the "
                  "<code>from mpl_toolkits.mplot3d import Axes3D</code> line in older examples is no longer required."))))

    S.append(("tables", "Data tables & subplots", section("tables", "Lecture 1.5", "Reading data tables and arranging subplots",
        code("""
            # a two-column file: x  y
            x, y = np.loadtxt('tabela.dat', unpack=True)

            # a file with many columns: Python counts from 0, so column 1 is index 0
            D = np.loadtxt('tab1.dat')
            x, c2, c3, c4, c5, c10 = D[:, 0], D[:, 1], D[:, 2], D[:, 3], D[:, 4], D[:, 9]

            fig, axes = plt.subplots(2, 2, figsize=(9, 7))
            axes[0, 0].plot(x, c2)                          # col1 vs col2
            axes[0, 1].plot(x, c2 * c3)                     # product of columns
            axes[1, 0].plot(x, (c2 + c3 + c4) / 3)          # arithmetic mean
            axes[1, 1].plot(x, (c2 * c5 * c10)**(1 / 3))    # geometric mean
            fig.tight_layout()
            fig.savefig('figure2x2.png', dpi=200)           # also .pdf, .svg, .eps
            """, "python", "loadtxt, column indices, a 2×2 grid")
        + table(["Style", "Looks like", "When"], [
            ["<code>plt.subplot(2, 2, 1)</code>", "MATLAB-style, one active plot at a time", "Quick scripts (the lectures use this)"],
            ["<code>fig, axes = plt.subplots(2, 2)</code>", "You hold every axes object", "Anything you'll animate or reuse (recommended)"],
        ])
        + "<h3>Random numbers and running means</h3>"
        + prose(r"The lecture asks: if \(E_m\) are uniform random numbers, are the running means \(e_n = \frac1n\sum_{m=1}^{n}E_m\) "
                "also uniform? No: they pile up around 0.5 (the law of large numbers). The lecture computes them with a "
                "double loop; <code>np.cumsum</code> does it in one line.")
        + code(B.CUMULATIVE, "python", "loop vs vectorised, with a check that they agree")
        + gif("assets/course/cumulative_mean.png", "The individual numbers are flat; their running mean converges to 0.5."))))

    S.append(("style", "A dark plot style", section("style", "Styling", "Making plots match this site",
        prose("Every figure and animation here is drawn with the same small style block, run once at the top of a "
              "notebook. It sets a dark background, light text, faint grid lines, and the site's colour-coding as "
              "the default colour cycle, so the first line is blue, then orange, green, pink and so on.")
        + code(site_style.STYLE_CODE, "python", "space_style.py")
        + callout("tip", "Going back to normal", "<code>plt.rcdefaults()</code> restores matplotlib's default light "
                  "style. For a report, keep the default white background: dark figures don't print well."))))

    S.append(("physics", "Physics plots", section("physics", "Lecture 2", "Plotting physics",
        prose("Lecture 2 turns equations into figures: kinematics, projectiles, oscillators, interference, a Maxwell-like "
              "velocity histogram, a potential map, a helix, Newton's cooling, an Ohm's-law fit, the centre of mass, "
              "Kepler's third law and relativistic energy. Three of them:")
        + gif("assets/course/physics_plots.png", "Ranges for 30°, 45°, 60° (45° goes furthest); a log-log slope of 1.5 gives T² ∝ a³; relativistic K diverges as v → c.")
        + code(B.PHYSICS_PLOTS, "python", "three physics plots")
        + callout("tip", "Log axes", "On <code>loglog</code> axes a power law \\(y \\propto x^n\\) is a straight line of "
                  "slope \\(n\\). Fitting <code>np.polyfit(np.log(a), np.log(T), 1)</code> gives the exponent directly: here 1.500."))))

    return course_page("anim-foundations.html", "Foundations · Animation course", "Foundations: Python &amp; <em>plotting</em>",
                       "Everything needed before animating: Python and NumPy basics, the eight core plot types, reading "
                       "data files into subplots, and plotting physics.", S)


# ================================================================ part 2
def first():
    S = []
    S.append(("growing", "A curve drawn over time", section("growing", "Lecture 2", "A curve drawn over time",
        prose("The simplest animation reveals a precomputed curve a bit more each frame by slicing: "
              "<code>t[:frame], y[:frame]</code>.")
        + code(M.FREEFALL, "python", "free fall, drawn as it happens")
        + table(["Line", "Why"], [
            ["<code>line, = ax.plot([], [])</code>", "An empty line to fill later; the comma unpacks the one-item list"],
            ["<code>ax.set_xlim</code>, <code>set_ylim</code>", "Axes don't rescale while animating, so fix them first"],
            ["<code>t[:frame]</code>", "Everything up to the current frame"],
            ["<code>return line,</code>", "The artists that changed (a tuple, hence the comma)"],
            ["<code>interval=50</code>", "50 ms between frames on screen (20 fps)"],
        ]))))

    S.append(("wave", "A travelling wave", section("wave", "Lesson", "A travelling wave",
        prose(r"Here x stays fixed and only y changes: \(y(x,t) = A\sin(kx - \omega t)\), each frame a later time.")
        + code(A.WAVE, "python", "travelling_wave.py")
        + gif("assets/anim/travelling_wave.gif", "2 s = 2 periods, so the GIF loops seamlessly."))))

    S.append(("urm", "Motion and its graph", section("urm", "Lecture 3", "Motion and its graph, side by side",
        prose(r"Lecture 3's best idea: show the motion and the graph of the motion together, synchronised. The blue "
              r"ball moves at constant velocity \(x = vt\); the red square accelerates, \(x = \tfrac12 at^2\). Watch the "
              "square overtake the ball at the moment the parabola crosses the line (t = 6 s).")
        + code(M.URM_UAM, "python", "urm_vs_uam.py")
        + cg("urm_vs_uam.gif", "Left: the motion. Right: the same instant on the x–t graph.")
        + callout("gotcha", "Single points need lists", "The lecture's first version, <code>ball.set_data(x[frame], 0)</code>, "
                  "fails on current matplotlib because single numbers aren't sequences. The later version, "
                  "<code>set_data([x[frame]], [0.02])</code>, works. That's the form to use."))))

    S.append(("settings", "FuncAnimation settings", section("settings", "Reference", "FuncAnimation's settings",
        table(["Argument", "Meaning", "Typical"], [
            ["<code>frames</code>", "Number of frames, or any iterable of values passed to <code>update</code>", "<code>len(t)</code>, <code>range(0, N, 2)</code>"],
            ["<code>interval</code>", "Delay between frames on screen (ms)", "<code>1000 / fps</code>"],
            ["<code>blit</code>", "Redraw only what changed (faster)", "<code>True</code> in 2D"],
            ["<code>init_func</code>", "Clean starting state; also stops <code>update(0)</code> running twice", "optional"],
            ["<code>repeat</code>", "Loop on screen", "<code>True</code>"],
        ])
        + code(A.FRAMES, "python", "what frames can be")
        + callout("tip", "Skipping steps", "<code>frames=range(0, len(t), 4)</code> shows every 4th step. Simulate with a "
                  "small, accurate <code>dt</code>, then animate fewer frames for a smaller file."))))

    S.append(("jupyter", "In Jupyter / VS Code", section("jupyter", "Viewing", "Watching it in Jupyter and VS Code",
        code(A.JUPYTER, "python", "inside a notebook") + code(A.JUPYTER_LIVE, "python", "or a live backend")
        + callout("gotcha", None, "Keep the animation in a variable. <code>FuncAnimation(...)</code> on its own is "
                  "garbage-collected immediately and you get a frozen first frame."))))

    S.append(("trace", "Tracing a measurement", section("trace", "Lesson", "Tracing a measurement with a moving point",
        prose("Static context (envelopes, theory curves) is drawn once outside <code>update</code>; only the trace and the "
              "marker change. A damped torsional oscillation, like the Modulus of Rigidity rods:")
        + code(A.DAMPED, "python", "damped_oscillation.py")
        + gif("assets/anim/damped_oscillation.gif", "The envelope is static; the trace and dot are animated."))))

    return course_page("anim-first.html", "First animations · Animation course", "First <em>animations</em>",
                       "FuncAnimation from scratch: growing curves, travelling waves, motion side by side with its graph, "
                       "the settings that matter, and viewing animations in a notebook.", S)


# ================================================================ part 3
def collisions():
    S = []
    S.append(("one-d", "1D collisions", section("one-d", "Lecture 4", "Collisions in one dimension",
        prose(r"Both kinds of collision conserve momentum. An <b>elastic</b> collision also conserves kinetic energy, which fixes both final velocities:")
        + '<div class="math">\\[v_1\' = \\frac{(m_1 - m_2)v_1 + 2m_2v_2}{m_1 + m_2}, \\qquad v_2\' = \\frac{2m_1v_1 + (m_2 - m_1)v_2}{m_1 + m_2}\\]</div>'
        + prose(r"For equal masses this reduces to swapping velocities. A <b>perfectly inelastic</b> collision sticks the "
                r"bodies together: \(v_f = (m_1v_1 + m_2v_2)/(m_1 + m_2)\), and kinetic energy is lost.")
        + code(M.COLLISIONS_1D, "python", "collisions_1d.py")
        + cg("collisions_1d.gif", "Same start for both: m₁ = 2 kg at 2 m/s meets m₂ = 1 kg at −1 m/s. p stays 3.00 in both; "
             "K stays 4.50 J (elastic) or drops to 1.50 J (inelastic). In the elastic case the heavy block stops dead.")
        + callout("gotcha", "Only collide when approaching", "Checking just <code>abs(x1 - x2) &lt;= 2*radius</code> can fire "
                  "on several consecutive steps while the blocks overlap, flipping the velocities back and forth so the "
                  "blocks stick or pass through each other. Adding <code>v1 &gt; v2</code> (they're closing in) fixes it."))))

    S.append(("billiard", "2D billiard", section("billiard", "Lecture 4", "A 2D billiard",
        prose(r"Walls flip the velocity component normal to the wall. Between balls, momentum is exchanged only along the "
              r"line joining their centres, \(\hat n = (\vec r_1 - \vec r_2)/|\vec r_1 - \vec r_2|\), through a scalar impulse:")
        + '<div class="math">\\[J = \\frac{2\\,(\\vec v_{rel}\\cdot\\hat n)\\,m_1m_2}{m_1 + m_2}, \\qquad \\vec v_1\' = \\vec v_1 - \\frac{J}{m_1}\\hat n, \\qquad \\vec v_2\' = \\vec v_2 + \\frac{J}{m_2}\\hat n\\]</div>'
        + callout("why", "Where J comes from", r"Impulse along \(\hat n\) changes the velocities by \(\mp (J/m)\hat n\). "
                  r"An elastic collision reverses the normal relative velocity: \(\vec v_{rel}'\cdot\hat n = -\vec v_{rel}\cdot\hat n\). "
                  r"Substituting gives \(-\vec v_{rel}\cdot\hat n = \vec v_{rel}\cdot\hat n - J(1/m_1 + 1/m_2)\), so J above.")
        + code(M.BILLIARD, "python", "billiard_2d.py")
        + cg("billiard_2d.gif", "Circle patches have their true radius, so contact looks right; trails show the last 40 steps.")
        + callout("tip", None, "Rather than <code>vel *= -1</code> at a wall, set the sign explicitly "
                  "(<code>np.abs</code> on the left wall, <code>-np.abs</code> on the right). A ball that overshoots "
                  "into the wall can then never get trapped flipping back and forth."))))

    S.append(("bounce", "Bouncing ball", section("bounce", "Lecture 4", "A bouncing ball with energy loss",
        prose(r"The coefficient of restitution \(e = |v'|/|v|\) removes a fraction \(1-e^2\) of the kinetic energy at each "
              r"bounce, so the heights form a geometric series \(h_n = h_0e^{2n}\). Infinitely many bounces still take a finite time:")
        + '<div class="math">\\[T = \\sqrt{\\frac{2h_0}{g}}\\;\\frac{1+e}{1-e}\\]</div>'
        + code(M.BOUNCE, "python", "bouncing_ball.py")
        + cg("bouncing_ball.gif", "For h₀ = 10 m and e = 0.8 the series predicts 12.9 s, and the simulation comes to rest there.")
        + callout("why", "The rest condition", "A real simulation can't do infinitely many bounces: with finite <code>dt</code> "
                  "the ball would jitter on the floor. Setting the velocity to zero once a bounce is slower than a "
                  "threshold is a standard fix.")
        + callout("tip", "Homework from the lecture", "Give the ball a horizontal velocity and add side walls. With "
                  "restitution only on the floor, does the horizontal kinetic energy change?"))))

    return course_page("anim-collisions.html", "Collisions · Animation course", "<em>Collisions</em>",
                       "Momentum and energy conservation made visible: elastic and inelastic collisions on a track, "
                       "impulses in a 2D billiard, and a bouncing ball that stops in finite time.", S)


# ================================================================ part 4
def vectors():
    S = []
    S.append(("quiver", "Arrows with quiver", section("quiver", "Lecture 4.5", "Arrows with quiver",
        prose("<code>ax.quiver(x, y, U, V)</code> draws an arrow starting at (x, y) with components (U, V). To animate one, "
              "create it with zeros and then move it (<code>set_offsets</code>) and resize it (<code>set_UVC</code>) each frame.")
        + code("""
            q = ax.quiver(0, 0, 0, 0, color='tab:blue',
                          scale_units='xy', angles='xy', scale=1)   # arrow length in DATA units

            def update(i):
                q.set_offsets([x[i], y[i]])          # where it starts
                q.set_UVC(vx[i] * s, vy[i] * s)      # its components (s = display scale)
                return q,
            """, "python", "the animated-arrow pattern")
        + callout("gotcha", "scale", "By default each quiver picks its own scale, so arrows can't be compared and change "
                  "length unpredictably. With <code>scale_units='xy', angles='xy', scale=1</code> an arrow of (U, V) is "
                  "exactly U by V data units. Then choose one display factor per physical quantity (one for "
                  "forces, one for velocities) so arrows of the same kind can be compared."))))

    S.append(("rotate", "Rotating shapes", section("rotate", "Lecture 4.5", "Rotating shapes with Affine2D",
        prose("Patches like <code>Rectangle</code> can't be rotated directly while animating, but you can give them a transform. "
              "Build the rectangle <b>centred on the origin</b>, then rotate it and translate it into place:")
        + code("""
            from matplotlib.patches import Rectangle
            from matplotlib.transforms import Affine2D

            block = Rectangle((-0.5, -0.3), 1.0, 0.6, color='brown')   # centred on (0, 0)
            ax.add_patch(block)

            trans = Affine2D().rotate_deg(40).translate(3, 2) + ax.transData
            block.set_transform(trans)
            """, "python", "rotate, then translate, then into data coordinates")
        + callout("why", "Order matters", "Transforms apply left to right. Rotating <i>after</i> translating would swing the "
                  "block around the origin like a pendulum. <code>+ ax.transData</code> converts data coordinates to "
                  "screen pixels and must come last.")
        + code(M.QUIVER_ROTATE, "python", "circular_motion_vectors.py")
        + cg("circular_motion_vectors.gif", "The car stays tangent to the track; velocity is tangent and the acceleration points to the centre."))))

    S.append(("projectile", "Projectile vectors", section("projectile", "Lecture 5", "Projectile with velocity vectors",
        prose(r"Drawing \(v_x\), \(v_y\), \(\vec v\) and \(\vec g\) on the projectile makes the independence of the two "
              r"motions obvious: \(v_x\) never changes, \(v_y\) shrinks, flips and grows, and \(\vec v\) is always tangent "
              "to the path.")
        + code(M.PROJECTILE_VECTORS, "python", "projectile_vectors.py")
        + cg("projectile_vectors.gif", "All four arrows share one scale, so their lengths can be compared.")
        + callout("tip", "Vectors as a debugging tool", "If the velocity arrow isn't tangent to the trail, the "
                  "equations or the update order are wrong."))))

    S.append(("drag", "Air resistance", section("drag", "Lecture 5", "Air resistance and terminal velocity",
        prose(r"Linear drag \(\vec F = -k\vec v\) makes the acceleration depend on velocity, so there's no simple formula to "
              r"animate; we step it numerically: \(a_x = -kv_x\), \(a_y = -g - kv_y\). Vertically the drag grows until it "
              r"balances gravity at the terminal velocity \(v_{term} = -g/k\).")
        + '<div class="math">\\[\\vec v_{n+1} = \\vec v_n + \\vec a(\\vec v_n)\\,\\Delta t, \\qquad \\vec r_{n+1} = \\vec r_n + \\vec v_{n+1}\\,\\Delta t\\]</div>'
        + code(M.DRAG, "python", "drag_vs_vacuum.py")
        + cg("drag_vs_vacuum.gif", "With drag the path is shorter, lower and lopsided (steeper on the way down), and v_y heads towards −g/k.")
        + callout("tip", "Validate it", "Set <code>k = 0</code>: both projectiles must overlap exactly. Always test a "
                  "simulation against a case you can solve by hand.")
        + callout("gotcha", "Update order", "Velocity-then-position (as here) is Euler–Cromer. Position-then-velocity, "
                  "as in the lecture's terminal-velocity code, is plain Euler. Both work for damped motion, but only "
                  "Euler–Cromer stays stable for oscillations (Part 6)."))))

    return course_page("anim-vectors.html", "Vectors & rotation · Animation course", "Vectors &amp; <em>rotation</em>",
                       "Animated arrows with quiver, rotated objects with Affine2D, projectiles with their velocity "
                       "and gravity vectors, and what air resistance does to a trajectory.", S)


# ================================================================ part 5
def mechanics():
    S = []
    S.append(("pendulum", "Pendulum forces", section("pendulum", "Lecture 6", "The pendulum and its forces",
        prose(r"Tangentially \(mL\ddot\theta = -mg\sin\theta\); radially the tension supplies the weight component plus the "
              r"centripetal force:")
        + '<div class="math">\\[\\ddot\\theta = -\\frac{g}{L}\\sin\\theta, \\qquad T = mg\\cos\\theta + \\frac{mv^2}{L}\\]</div>'
        + code(M.PENDULUM, "python", "pendulum_forces.py")
        + cg("pendulum_forces.gif", "Tension (red) is largest at the bottom, where the bob is fastest; the tangential weight (pale green) drives the swing.")
        + callout("mine", "Why not the small-angle formula", r"The lecture animates \(\theta = \theta_0\cos\omega t\), "
                  r"which assumes \(\sin\theta \approx \theta\). At 45° that's already off: the true period is about 4% longer. "
                  "Integrating the full equation with Euler–Cromer costs three lines and is correct at any amplitude."))))

    S.append(("resonance", "Driven resonance", section("resonance", "Lecture 6", "Driving a pendulum at resonance",
        prose(r"Add a periodic push: \(\alpha = -\frac{g}{L}\sin\theta + \frac{F_0}{mL}\cos\Omega t\). Driven at its natural "
              r"frequency \(\omega_0 = \sqrt{g/L}\), every push arrives in step and the amplitude grows steadily; driven at "
              r"\(2\omega_0\) the pushes alternate between helping and hindering, and nothing builds up.")
        + code(M.RESONANCE, "python", "driven_pendulum_resonance.py")
        + cg("driven_pendulum_resonance.gif", "Same force, same start (2°): at resonance the amplitude grows linearly to ~40° in 30 s; off resonance it stays tiny.")
        + callout("tip", "Challenges from the lecture", "Make F₀ large: can it go over the top? Add damping "
                  r"\(-\gamma\dot\theta\) to the acceleration and the resonant amplitude levels off at a finite value."))))

    S.append(("incline", "Inclined plane", section("incline", "Lecture 7", "A block on an inclined plane",
        prose(r"Resolve the weight along and across the slope: \(N = mg\cos\theta\), friction \(F = \mu_kN\), and Newton's second law along the slope gives")
        + '<div class="math">\\[a = g(\\sin\\theta - \\mu_k\\cos\\theta)\\]</div>'
        + code(M.INCLINE, "python", "inclined_plane.py")
        + cg("inclined_plane.gif", "θ = 30°, μₖ = 0.2: a = 3.20 m/s². The block is a rotated Rectangle; forces are drawn to one scale."))))

    S.append(("bowl", "Bowl with friction", section("bowl", "Lecture 7", "Sliding inside a bowl, with friction",
        prose(r"Now the slope changes along the path. The normal force has to provide both the weight component and the "
              r"centripetal force, \(N = mg\cos\theta + mR\dot\theta^2\), so friction \(\mu_kN\) is strongest at the bottom where "
              "the block is fastest. Static friction stops it when the slope is gentle enough.")
        + code(M.BOWL, "python", "bowl_friction.py")
        + cg("bowl_friction.gif", "Energy drops in steps, fastest at each pass through the bottom, until static friction holds the block."))))

    S.append(("ec", "Why Euler–Cromer", section("ec", "Method", "Why Euler–Cromer everywhere here",
        prose("All four simulations use the same three lines per step: acceleration, then velocity, then position with the "
              "<b>new</b> velocity. Swapping the last two (plain Euler) makes oscillators gain energy every cycle. "
              "Part 6 shows why.")
        + code("""
            alpha = -(g / L) * np.sin(theta)    # 1. acceleration from the current state
            omega += alpha * dt                 # 2. new velocity
            theta += omega * dt                 # 3. position from the NEW velocity
            """, "python", "Euler–Cromer"))))

    return course_page("anim-mechanics.html", "Pendulums & friction · Animation course", "Pendulums &amp; <em>friction</em>",
                       "Force diagrams that move: pendulum tension and weight, resonance, a block on a ramp, and a "
                       "block losing energy inside a bowl, all stepped with Euler–Cromer.", S)


# ================================================================ part 6
def methods():
    S = []
    S.append(("system", "ODEs as systems", section("system", "Setup", "Turning an ODE into code",
        prose(r"Every method works on first-order systems. A second-order equation becomes two first-order ones by "
              r"treating velocity as a variable. For the harmonic oscillator:")
        + '<div class="math">\\[\\ddot x = -\\omega^2x \\quad\\Longrightarrow\\quad \\frac{d}{dt}\\begin{pmatrix}x\\\\v\\end{pmatrix} = \\begin{pmatrix}v\\\\-\\omega^2x\\end{pmatrix}\\]</div>'
        + code("""
            def f(state):              # state = [x, v]  ->  its time derivative
                x, v = state
                return np.array([v, -omega**2 * x])
            """, "python"))))

    S.append(("compare", "Five methods compared", section("compare", "Methods", "Five methods, one oscillator",
        table(["Method", "Update", "Global error", "Character"], [
            ["Euler", "\\(y_{n+1} = y_n + hf(y_n)\\)", "\\(O(h)\\)", "Gains energy every step; oscillators spiral out"],
            ["Euler–Cromer", "\\(v_{n+1} = v_n + ha_n\\), \\(x_{n+1} = x_n + hv_{n+1}\\)", "\\(O(h)\\)", "Symplectic: energy wobbles but doesn't drift"],
            ["RK4", "\\(y_n + \\tfrac h6(k_1 + 2k_2 + 2k_3 + k_4)\\)", "\\(O(h^4)\\)", "Very accurate per step; tiny slow energy drift"],
            ["Adams–Bashforth 4", "\\(y_n + \\tfrac{h}{24}(55f_n - 59f_{n-1} + 37f_{n-2} - 9f_{n-3})\\)", "\\(O(h^4)\\)", "Reuses old slopes: one new f per step; needs RK4 to start"],
            ["Verlet", "\\(x_{n+1} = 2x_n - x_{n-1} + a_nh^2\\)", "\\(O(h^2)\\)", "Symplectic and time-reversible; molecular dynamics"],
        ])
        + code(Nm.METHODS, "python", "all five on the same oscillator")
        + gif("assets/course/ode_methods_comparison.png", "dt = 0.1 is deliberately coarse. Euler's energy grows by a factor of ~400 in 60 time units; the others stay put.")
        + code(Nm.PHASE, "python", "the same story in phase space")
        + cg("phase_space_methods.gif", "The exact solution is a circle in (x, v). Euler spirals outwards; Euler–Cromer and RK4 stay on it.")
        + callout("why", "Why Euler gains energy", r"One Euler step multiplies \(x^2 + v^2/\omega^2\) by exactly \(1 + \omega^2h^2\) "
                  r"(work it out), so the energy grows geometrically whatever h is. Euler–Cromer's tiny change (use the new v) "
                  "makes the step area-preserving in phase space, and the drift disappears."))))

    S.append(("spring", "Damped spring (RK4)", section("spring", "Application", "A damped mass on a spring with RK4",
        prose(r"Air resistance \(F = -bv\) gives \(m\ddot x + b\dot x + kx = 0\). The RK4 step takes any \(f(u, t)\), so the same "
              r"function solves any system of ODEs. The amplitude follows the envelope \(e^{-bt/2m}\).")
        + code(Nm.SPRING, "python", "mass_spring_rk4.py")
        + cg("mass_spring_rk4.gif", "The spring is a zig-zag line recomputed every frame.")
        + callout("tip", "In practice", "<code>scipy.integrate.solve_ivp(f, (0, t_max), u0, method='RK45', t_eval=t)</code> "
                  "is RK4's adaptive cousin: it picks the step size for you. Writing RK4 yourself is how you learn what it does."))))

    S.append(("boris", "Boris pusher", section("boris", "Plasma physics", "Charged particles: the Boris pusher",
        prose(r"For \(m\dot{\vec v} = q(\vec E + \vec v\times\vec B)\), a magnetic field should only rotate the velocity, never "
              "change its size. Euler and RK4 both slowly break this. Boris splits each step into half an electric kick, an "
              "exact rotation, and another half kick:")
        + '<div class="math">\\[\\vec v^- = \\vec v_n + \\frac{q\\vec E}{m}\\frac{\\Delta t}{2},\\quad \\vec t = \\frac{q\\vec B}{m}\\frac{\\Delta t}{2},\\quad \\vec s = \\frac{2\\vec t}{1+t^2},\\quad \\vec v\' = \\vec v^- + \\vec v^-\\times\\vec t,\\quad \\vec v^+ = \\vec v^- + \\vec v\'\\times\\vec s,\\quad \\vec v_{n+1} = \\vec v^+ + \\frac{q\\vec E}{m}\\frac{\\Delta t}{2}\\]</div>'
        + code(Nm.BORIS, "python", "boris_pusher.py")
        + cg("boris_pusher.gif", r"Left: crossed E and B give the drift \(\vec v_d = \vec E\times\vec B/B^2\) (here 0.3 along x). Right: in a pure B field Boris keeps a perfect circle at a huge step; Euler spirals out.")
        + callout("why", "Why it's the standard", "Second-order, time-reversible, exactly energy-conserving in a pure magnetic "
                  "field, and cheap. It's the particle pusher in essentially every particle-in-cell plasma code."))))

    return course_page("anim-methods.html", "Numerical methods · Animation course", "Numerical <em>methods</em>",
                       "The engines behind every simulation: Euler, Euler–Cromer, RK4, Adams–Bashforth and Verlet "
                       "compared on one oscillator, RK4 on a damped spring, and the Boris pusher for charged particles.", S)


# ================================================================ part 7
def fields():
    S = []
    S.append(("wave1d", "1D wave equation", section("wave1d", "PDEs", "The wave equation by finite differences",
        prose(r"Replace both second derivatives with centred differences. With the Courant number \(C = c\Delta t/\Delta x\):")
        + '<div class="math">\\[u_i^{n+1} = 2u_i^n - u_i^{n-1} + C^2\\left(u_{i+1}^n - 2u_i^n + u_{i-1}^n\\right), \\qquad C \\le 1\\]</div>'
        + code(Nm.WAVE1D, "python", "wave_1d_fd.py")
        + cg("wave_1d_fd.gif", "A plucked string splits into two pulses that invert when they reflect off the fixed ends.")
        + callout("tip", "Vectorise the inner loop", "The tutorial loops over every grid point in Python. The slice "
                  "<code>u[2:] - 2*u[1:-1] + u[:-2]</code> computes the whole second difference at once, typically "
                  "50–100× faster."))))

    S.append(("fdtd", "2D double slit (FDTD)", section("fdtd", "PDEs", "A 2D double slit, by FDTD",
        prose(r"The same update in 2D uses the five-point Laplacian. The slits are made by setting the wave speed to zero inside "
              r"the barrier except at two openings, and an absorbing layer near the edges stops waves reflecting back in.")
        + code(Nm.FDTD_SLIT, "python", "fdtd_double_slit.py")
        + cg("fdtd_double_slit.gif", "Two circular wavelets emerge from the slits and interfere into the familiar fan of fringes.")
        + callout("gotcha", "Hard vs soft sources", "Overwriting a line of the grid with <code>sin(ωt)</code> (a hard source) "
                  "also reflects every wave that comes back, trapping energy behind it. Adding the signal instead "
                  "(<code>+=</code>, a soft source) lets reflected waves pass through.")
        + callout("why", "2D stability", r"In 2D the Courant condition tightens to \(c\Delta t/\Delta x \le 1/\sqrt 2\). Here it's 0.5."))))

    S.append(("acoustic", "Directional pulse", section("acoustic", "PDEs", "A directional pulse with absorbing edges",
        prose(r"The wave equation needs two starting states. Making \(u(t = -\Delta t)\) the same pulse shifted back by \(c\Delta t\) "
              r"gives it an initial velocity, so most of it travels forward. A damping term \(-\gamma(y)(u^n - u^{n-1})\) that "
              "grows towards the long edges soaks up the energy there.")
        + code(Nm.ACOUSTIC, "python", "acoustic_pml.py")
        + cg("acoustic_pml.gif", "The forward lobe dominates; the shaded bands absorb what reaches them.")
        + callout("tip", None, "The tutorial redraws a 3D surface each frame (<code>ax.clear()</code> + <code>plot_surface</code>), "
                  "which looks great but is slow. <code>imshow(...).set_data()</code> shows the same field far faster."))))

    S.append(("diffusion", "Crank–Nicolson", section("diffusion", "PDEs", "Diffusion: explicit vs Crank–Nicolson",
        prose(r"The heat equation \(u_t = \alpha u_{xx}\) (the same physics as the Newton's cooling rod) is unstable with "
              r"the explicit method once \(\alpha\Delta t/\Delta x^2 > 1/2\). Crank–Nicolson averages the explicit and "
              r"implicit steps, which is unconditionally stable and second-order in time, at the cost of a tridiagonal "
              "linear solve per step.")
        + '<div class="math">\\[(I - rD)\\,u^{n+1} = (I + rD)\\,u^n, \\qquad r = \\frac{\\alpha\\Delta t}{2\\Delta x^2},\\quad D = \\text{tridiag}(1, -2, 1)\\]</div>'
        + code(Nm.DIFFUSION, "python", "explicit vs Crank–Nicolson")
        + gif("assets/course/diffusion_explicit_vs_cn.png", "Same time step for both. Explicit blows up into a sawtooth; Crank–Nicolson smooths the step as heat should.")
        + callout("gotcha", "Use a banded solver", "The tutorial imports <code>solve_banded</code> but then builds full "
                  "N × N matrices and calls <code>np.linalg.solve</code> every step, which costs \\(O(N^3)\\). "
                  "<code>solve_banded</code> uses the tridiagonal structure and costs \\(O(N)\\), thousands of "
                  "times faster for large grids."))))

    S.append(("split-step", "Split-step Schrödinger", section("split-step", "Quantum", "The Schrödinger equation: split-step Fourier",
        prose(r"\(\hat T\) is simple in momentum space and \(\hat V\) is simple in position space, but they don't commute, so "
              r"\(e^{-i(\hat T+\hat V)\Delta t} \ne e^{-i\hat T\Delta t}e^{-i\hat V\Delta t}\). Strang splitting sandwiches a "
              r"full kinetic step between two half potential steps, and the error falls from \(O(\Delta t^2)\) to "
              r"\(O(\Delta t^3)\) per step:")
        + '<div class="math">\\[\\psi(t+\\Delta t) \\approx e^{-iV\\Delta t/2\\hbar}\\;\\mathcal{F}^{-1}\\!\\left[e^{-i\\hbar k^2\\Delta t/2m}\\,\\mathcal{F}\\!\\left[e^{-iV\\Delta t/2\\hbar}\\psi(t)\\right]\\right]\\]</div>'
        + code(Nm.SSFM, "python", "split_step_harmonic.py")
        + cg("split_step_harmonic.gif", "A displaced packet oscillates in a harmonic well and breathes in width; the norm stays 1.000000 because every factor is a pure phase (unitary).")
        + callout("gotcha", "fftfreq order", "<code>np.fft.fftfreq</code> returns wavenumbers in FFT order (0, positive, "
                  "then negative), which matches what <code>np.fft.fft</code> returns. Don't sort them; multiply directly."))))

    S.append(("quantum-slit", "Quantum double slit", section("quantum-slit", "Quantum", "A quantum double slit in 2D",
        prose("The same three-factor step with 2D FFTs. A Gaussian packet with momentum \\(k_0\\) hits a tall barrier with two "
              "openings; interference appears with no extra assumptions, purely from the dynamics.")
        + code(Nm.QUANTUM_SLIT, "python", "quantum_double_slit.py")
        + cg("quantum_double_slit.gif", "Most of the packet reflects; what gets through forms interference fringes. A square-root colour scale shows the faint parts.")
        + callout("gotcha", "The harmonic term", r"The original tutorial adds \(50(x^2 + y^2)\) to the potential. At the packet's "
                  r"start (x = −7) that's 2450 in these units, far above its kinetic energy \(k_0^2/2 = 200\), so the "
                  "packet is mostly shaped by the well rather than the slits. Setting \\(\\alpha = 0\\) shows clean "
                  "double-slit physics; try small values like 0.5.")
        + callout("tip", None, "The FFT makes the box periodic: anything leaving the right edge re-enters on the left. Keep runs "
                  "short, make the box bigger, or add an absorbing mask that multiplies \\(\\psi\\) by slightly less "
                  "than 1 near the edges."))))

    S.append(("cn-split", "Crank–Nicolson + split-step", section("cn-split", "Quantum", "Crank–Nicolson for the kinetic part",
        prose(r"Instead of FFTs, the kinetic step can be done with Crank–Nicolson, \((I + \tfrac{i\Delta t}{2}\hat H_T)\psi^{n+1} = "
              r"(I - \tfrac{i\Delta t}{2}\hat H_T)\psi^n\), still sandwiched between half potential steps. It's also unitary, "
              "and it works with non-periodic boundaries. Here a packet meets a finite semicircular well:")
        + code(Nm.CN_WELL, "python", "Crank–Nicolson split-step in a semicircular well")
        + gif("assets/course/cn_split_well.png", "Part of the packet reflects off the well (a purely quantum effect), the rest passes; the norm at the end is 1.000000.")
        + callout("gotcha", "Mind the factor of 2", r"With \(\hat H_T = -\tfrac12\partial_x^2\) the off-diagonal coefficient is "
                  r"\(i\Delta t/4\Delta x^2\), not \(i\Delta t/2\Delta x^2\). Getting it wrong makes the particle behave as if "
                  "it had half its mass. Checking the speed of a free packet (k₀ in these units) catches this."))))

    S.append(("potts", "Potts model", section("potts", "Statistical physics", "Monte Carlo: the q = 5 Potts model",
        prose(r"Each site holds one of q states; neighbours in the same state lower the energy, \(H = -J\sum_{\langle ij\rangle}\delta_{\sigma_i\sigma_j}\). "
              r"Metropolis picks a random site and a random new state, and accepts with probability \(\min(1, e^{-\Delta E/T})\). "
              r"The order parameter \(m = (q\,n_{max}/N - 1)/(q-1)\) is 0 for disorder and 1 for full order.")
        + code(Nm.POTTS, "python", "potts_q5.py")
        + cg("potts_q5.gif", "Below the transition temperature (≈ 0.85 for q = 5) domains form and coarsen. Full order takes many thousands of sweeps.")
        + callout("tip", "Speed", "A Python loop over every site is the slow part (≈ 0.1 s per sweep here). The standard "
                  "speed-up is a checkerboard update: sites of one colour don't neighbour each other, so half the lattice "
                  "can be updated at once with NumPy."))))

    S.append(("summary", "Which method when", section("summary", "Summary", "Which method when",
        table(["Problem", "Method", "Why"], [
            ["Quick test, damped motion", "Euler / Euler–Cromer", "Simple; fine with dissipation"],
            ["Oscillators, orbits, long runs", "Verlet / Euler–Cromer", "Symplectic: no energy drift"],
            ["General smooth ODEs", "RK4 or <code>solve_ivp</code>", "High accuracy per step"],
            ["Charged particles in fields", "Boris", "Exact rotation in B"],
            ["Waves", "Leapfrog finite differences (FDTD)", "Explicit, simple; obey the Courant limit"],
            ["Diffusion / stiff problems", "Crank–Nicolson", "Unconditionally stable"],
            ["Schrödinger equation", "Split-step Fourier or CN-split", "Unitary: probability conserved"],
            ["Equilibrium statistics", "Metropolis Monte Carlo", "Samples the Boltzmann distribution"],
        ]) + callout("tip", "Always verify", "Compare with an analytical solution, or halve the time step and check that "
                                             "the answer barely changes (a convergence test)."))))

    return course_page("anim-fields.html", "Waves, quantum & Monte Carlo · Animation course",
                       "Waves, quantum &amp; <em>Monte Carlo</em>",
                       "Partial differential equations on a grid: waves by finite differences, a 2D double slit, "
                       "diffusion with Crank–Nicolson, wave packets with split-step Fourier, and the Potts model by Monte Carlo.", S)


# ================================================================ part 8
def labs():
    S = []
    for sid, title, intro, src, g, cap in [
        ("standing", "Standing waves", r"Two counter-propagating waves sum to \(2\sin kx\cos\omega t\): nodes that never move.",
         A.STANDING, "standing_wave.gif", "Top: the two travelling waves. Bottom: their sum."),
        ("rod", "Newton's cooling rod", r"The heat equation with lateral losses, \(\partial_tT = D\,\partial_z^2T - h(T-T_R)\), "
         r"tuned to the lab's \(\beta = 2.8\) m⁻¹, with the 16 thermocouple positions marked.", A.HEAT, "heated_rod.gif",
         "The profile settles to the exponential; it sits above it near the far end because the simulated end is insulated."),
        ("sweep", "Diffraction sweep", "The Fraunhofer double-slit pattern swept across the visible spectrum, coloured by wavelength.",
         A.DIFFRACTION, "double_slit_sweep.gif", "Longer wavelengths spread the fringes and the envelope."),
        ("planet", "Tidally locked planet", "A toy phase curve for a tidally locked planet: the lit fraction we see changes with orbital phase.",
         A.ORBIT, "tidally_locked_phase_curve.gif", "The curve peaks either side of the secondary eclipse at phase 0.5."),
        ("nmr", "NMR precession", r"After a 90° pulse the magnetisation precesses while \(T_2\) shrinks the xy part and \(T_1\) restores \(M_z\).",
         A.NMR, "nmr_precession.gif", "The spiral collapses quickly (T₂) while M_z recovers more slowly (T₁)."),
    ]:
        S.append((sid, title, section(sid, "Physics in motion", title, prose(intro) + code(src, "python", g.replace(".gif", ".py"))
                                      + gif(f"assets/anim/{g}", cap))))
    S.append(("replay", "Replaying data", section("replay", "Physics in motion", "Replaying real measurements",
        prose("A DataFrame with one row per time step animates directly, for example 16 thermocouples recorded along a heated rod.")
        + code(A.LIVE_DATA, "python", "replay_measurements.py"))))
    S.append(("practice", "Practice", section("practice", "Exercises", "Practice ideas",
        '<div class="grid">'
        '<div class="card"><span class="k">Part 3</span><h3>Newton\'s cradle</h3><p>Five equal balls in a row, elastic collisions only between neighbours.</p></div>'
        '<div class="card"><span class="k">Part 5</span><h3>Damped, driven pendulum</h3><p>Add \\(-\\gamma\\dot\\theta\\) and sweep Ω to trace out a resonance curve.</p></div>'
        '<div class="card"><span class="k">Part 6</span><h3>Kepler orbit</h3><p>Verlet vs RK4 for 100 orbits: which conserves energy and angular momentum?</p></div>'
        '<div class="card"><span class="k">Part 7</span><h3>Muon decay histogram</h3><p>Fill a histogram event by event (<code>bar.set_height</code>) and fit the exponential at the end.</p></div>'
        '<div class="card"><span class="k">Part 7</span><h3>Quantum tunnelling</h3><p>Split-step a packet onto a thin barrier and plot the transmitted probability against energy.</p></div>'
        '<div class="card"><span class="k">Part 7</span><h3>Fresnel to Fraunhofer</h3><p>FDTD a single slit and move the screen out until the pattern becomes a sinc².</p></div>'
        '</div>')))
    return course_page("anim-labs.html", "Physics in motion · Animation course", "Physics in <em>motion</em>",
                       "Putting the course to work on lab physics: waves, a heated rod, diffraction, "
                       "a tidally locked planet and NMR.", S)


def build():
    hub(); foundations(); first(); collisions(); vectors(); mechanics(); methods(); fields(); labs()


if __name__ == "__main__":
    build()
