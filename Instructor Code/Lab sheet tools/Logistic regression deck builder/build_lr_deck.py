"""Build 'Logistic Regression.pptx' (Andrew Ng's Week 3 + Exercise 2, worked in Python) in the Open Defense design."""
import sys
from pathlib import Path

import numpy as np
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

import deck_kit
from deck_kit import ACCENT, MUTED, PRIMARY, SIDEBAR, SUBTLE, TEXT, TINT, Deck
from helpers import H

deck_kit.SECTIONS = ["Overview", "1  Classification", "2  Hypothesis", "3  Decision Boundary", "4  Cost Function",
                     "5  Optimisation", "6  Multiclass", "7  Regularisation", "8  Exercise 2", "9  Evaluation", "Summary"]
deck_kit.FOOTER = "Machine Learning: Logistic Regression  |  Vishakh K H"

D = Path(sys.argv[1])
OUT = Path(sys.argv[2])
deck = Deck(D / "template_open_defense.pptx", D / "assets")
h = H(deck, D / "figs", D / "demos")
P1, P2 = "ex2_part1_admission.py", "ex2_part2_microchips.py"

theta = np.load(D / "demos" / "theta_part1.npy")
z45 = theta @ [1, 45, 85]
sig = lambda v: 1 / (1 + np.exp(-v))  # noqa: E731

# ===================================================================================================== OVERVIEW
SEC = "Overview"
s = deck.title_slide("TEACHING LECTURE  ·  MACHINE LEARNING", "Logistic Regression",
                     ["Vishakh K H, Assistant Professor",
                      ("Department of Electrical and Electronics Engineering", 16, MUTED, False),
                      ("October 2026", 16, MUTED, False)])
deck.text(s, 4.9, 2.45, 7.9, 1.2, "From the sigmoid to regularisation, following Andrew Ng's Machine Learning course, "
          "with Exercise 2 worked in Python", 20, MUTED)
deck.notes(s, "This lecture follows the order of Andrew Ng's Machine Learning course (Coursera, Week 3: classification, "
              "logistic regression, regularisation) and then works through Programming Exercise 2 in Python instead of "
              "MATLAB. Every number on the slides comes from the two scripts in this folder.")

s = deck.frame("Outline of the Lecture", SEC)
parts = [("1–2", "Classification and the hypothesis", "Why linear regression fails, the sigmoid, output as a probability"),
         ("3", "Decision boundary", "Where the model switches from 0 to 1: lines, circles and curves"),
         ("4–5", "Cost function and optimisation", "Log-loss, why it is convex, gradient descent, BFGS"),
         ("6–7", "Multiclass and regularisation", "One-vs-all, overfitting, the λ penalty"),
         ("8–9", "Exercise 2 and evaluation", "Admissions and microchips in Python; confusion matrix, ROC")]
for i, (n, head, sub) in enumerate(parts):
    y = 1.3 + i * 0.93
    deck.rect(s, 2.04, y, 10.81, 0.8, TINT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12, name=f"Part {n}")
    deck.text(s, 2.3, y, 1.0, 0.8, n, 24, PRIMARY, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    deck.text(s, 3.4, y + 0.07, 9.2, 0.38, head, 17, TEXT, bold=True)
    deck.text(s, 3.4, y + 0.42, 9.2, 0.33, sub, 13.5, MUTED)
deck.band(s, "Theory in Andrew Ng's order, then the same ideas in running Python code")
deck.notes(s, "About three hours of teaching: sections 1–5 in the first session, 6–9 in the second, with the lab "
              "scripts run live.")

s = deck.frame("Learning Objectives", SEC)
h.grid(s, [("Model", "Write the logistic hypothesis and read its output as a probability", "1"),
           ("Decide", "Find and draw the decision boundary for given parameters θ", "2"),
           ("Train", "Write the cost function and its gradient, and run gradient descent", "3"),
           ("Control", "Use one-vs-all for many classes and λ to stop overfitting", "4"),
           ("Code", "Implement Exercise 2 from scratch in NumPy and check it with scikit-learn", "5"),
           ("Judge", "Evaluate a classifier with a confusion matrix, precision, recall and ROC", "6")], cols=3, size=15)
deck.band(s, "By the end, students can do each of these by hand and in Python")
deck.notes(s, "Ask students to rate themselves 1–5 on each objective now, and again at the end.")

h.table_slide("Where Logistic Regression Fits", SEC,
              [["", "Linear regression", "Logistic regression"], ["Task", "Regression", "Classification"],
               ["Output y", "Any real number", "0 or 1"], ["Hypothesis", "θᵀx", "g(θᵀx) = 1 / (1 + e^−θᵀx)"],
               ["Prediction means", "The value itself", "Probability that y = 1"], ["Cost", "Squared error", "Log-loss (cross-entropy)"],
               ["Training", "Gradient descent or normal equation", "Gradient descent or BFGS (no closed form)"]],
              [2.6, 4.0, 4.21], size=15, row_h=0.56,
              band="Despite its name, logistic regression is a classification algorithm",
              notes="Students already know linear regression from Week 1–2 (and Lab 1). Logistic regression keeps the "
                    "linear combination θᵀx but squashes it through the sigmoid and changes the cost.")

# ===================================================================================================== 1 CLASSIFICATION
SEC = "1  Classification"
s = deck.divider("Classification", "Predicting a category instead of a number", "art_class.png", SEC)
deck.notes(s, "Section 1, about 20 minutes.")

s = deck.frame("Classification Problems Are Everywhere", SEC)
h.grid(s, [("Email", "Spam or not spam?"), ("Medicine", "Tumour malignant or benign?"),
           ("Banking", "Transaction fraudulent or genuine?"), ("Power systems", "Feeder healthy or faulted? (Lab 4)"),
           ("Manufacturing", "Microchip accept or reject? (Exercise 2)"), ("Admissions", "Student admitted or not? (Exercise 2)")],
       cols=3, size=15)
deck.band(s, "Binary classification: y ∈ {0, 1}.  0 = negative class, 1 = positive class")
deck.notes(s, "The positive class is usually the thing we are looking for (fraud, fault, malignant). Which class gets 1 is "
              "a convention, but it matters later when we talk about precision and recall.")

h.fig_slide("Why Not Use Linear Regression?", SEC, "linear_fails.png", fig_w=10.81,
            band="One far-away example tilts the line, moves the threshold and misclassifies real cases",
            notes="Left: fit a straight line to 0/1 labels and predict 1 when the line is above 0.5; it separates the "
                  "classes. Right: add one very large malignant tumour. The line flattens, the 0.5 point moves right and "
                  "the smallest malignant tumour is now predicted benign. The extra example was easy, yet it made the "
                  "model worse. Also, a line gives outputs below 0 and above 1, which make no sense for a class.")

s = deck.frame("What We Want from the Hypothesis", SEC)
h.card(s, 2.04, 1.3, 5.25, 2.2, "Linear regression", ["h_θ(x) = θᵀx can be > 1 or < 0", "Sensitive to far-away points"], size=15)
h.card(s, 7.6, 1.3, 5.25, 2.2, "Logistic regression", ["0 ≤ h_θ(x) ≤ 1 always", "Output = probability that y = 1"], size=15)
h.formula(s, 2.04, 3.85, 10.81, 0.9, "h_θ(x) = g(θᵀx)      g = a function that squashes any number into (0, 1)", size=21)
deck.text(s, 2.04, 5.0, 10.81, 0.9, "Keep the linear part θᵀx = θ₀ + θ₁x₁ + … + θₙxₙ from linear regression, and put it "
          "through a squashing function g.", 15, TEXT)
deck.band(s, "The right squashing function is the sigmoid")
deck.notes(s, "x₀ = 1 always, so θ₀ is the intercept, exactly as in linear regression.")

# ===================================================================================================== 2 HYPOTHESIS
SEC = "2  Hypothesis"
s = deck.divider("The Hypothesis", "The sigmoid function and what its output means", "art_sigmoid.png", SEC)
deck.notes(s, "Section 2, about 20 minutes.")

h.fig_slide("The Sigmoid (Logistic) Function", SEC, "sigmoid.png", fig_w=6.2, head="g(z) = 1 / (1 + e^−z)",
            bullets=["z very negative → g(z) ≈ **0**", "z = 0 → g(z) = **0.5** exactly", "z very positive → g(z) ≈ **1**",
                     "Smooth and increasing: a larger θᵀx always means a higher probability",
                     "Also called the **logistic function**, which gives the method its name"],
            band="h_θ(x) = g(θᵀx) = 1 / (1 + e^−θᵀx)",
            notes="Work two values on the board: g(2) = 1/(1 + e^−2) = 1/1.135 = 0.881 and g(−2) = 0.119. Note the "
                  "symmetry g(−z) = 1 − g(z).")

s = deck.frame("Two Properties We Will Use Later", SEC)
h.card(s, 2.04, 1.3, 5.25, 2.5, "Symmetry", ["g(−z) = 1 − g(z)", "So P(y = 0) = g(−θᵀx)"], size=15)
h.card(s, 7.6, 1.3, 5.25, 2.5, "A neat derivative", ["g′(z) = g(z) · (1 − g(z))", "Largest at z = 0, where g′ = 0.25"], size=15)
deck.table(s, [["z", "−4", "−2", "0", "2", "4"], ["g(z)", "0.018", "0.119", "0.500", "0.881", "0.982"],
               ["g′(z)", "0.018", "0.105", "0.250", "0.105", "0.018"]], 2.04, 4.1, [1.5, 1.86, 1.86, 1.86, 1.86, 1.87],
           size=15, row_h=0.5)
deck.band(s, "The derivative g′ = g(1 − g) makes the gradient of the cost come out very simple")
deck.notes(s, "Derivation for the class: g = (1 + e^−z)^−1, so g′ = e^−z / (1 + e^−z)² = g · e^−z/(1 + e^−z) = g(1 − g).")

s = deck.frame("Reading the Output as a Probability", SEC)
h.formula(s, 2.04, 1.25, 10.81, 0.8, "h_θ(x) = P(y = 1 | x; θ)      'probability that y = 1, given x, parameterised by θ'", size=19)
h.card(s, 2.04, 2.3, 5.25, 3.55, "Tumour example", ["x = [1, tumour size]", "h_θ(x) = 0.7",
                                                     "Tell the patient: **70% chance** the tumour is malignant"], size=15)
h.card(s, 7.6, 2.3, 5.25, 3.55, "The other class", ["P(y = 0 | x; θ) + P(y = 1 | x; θ) = 1",
                                                     "P(y = 0 | x; θ) = 1 − h_θ(x) = **0.3**"], size=15)
deck.band(s, "One number h_θ(x) gives both class probabilities")
deck.notes(s, "This interpretation is what separates logistic regression from methods that only give a yes/no answer: "
              "we can rank cases by risk and choose our own threshold later (section 9).")

s = deck.frame("Worked Example: One Student, Two Exams", SEC)
deck.text(s, 2.04, 1.25, 10.81, 0.45, f"Trained on Exercise 2's data: θ = [{theta[0]:.3f}, {theta[1]:.3f}, {theta[2]:.3f}]. "
          "A new student scores 45 and 85.", 16, TEXT)
steps = [f"x = [1, 45, 85]   (x₀ = 1 for the intercept)",
         f"z = θᵀx = {theta[0]:.3f} + {theta[1]:.4f} × 45 + {theta[2]:.4f} × 85 = **{z45:.3f}**",
         f"h = g({z45:.3f}) = 1 / (1 + e^−{z45:.3f}) = **{sig(z45):.3f}**",
         "h ≥ 0.5, so predict **admitted**"]
for i, t in enumerate(steps):
    y = 1.95 + i * 0.9
    h.disc(s, 2.04, y + 0.06, 0.5, str(i + 1), size=15)
    deck.text(s, 2.75, y, 6.0, 0.7, t, 16, TEXT, anchor=MSO_ANCHOR.MIDDLE)
h.stat(s, 9.2, 1.95, 3.65, 3.3, f"{sig(z45) * 100:.1f}%", "chance of admission", size=46)
deck.band(s, "Andrew Ng's exercise expects 0.776 for this student: our Python result matches")
deck.notes(s, "Use full-precision θ for the arithmetic; rounding θ₁ and θ₂ to three decimals changes z noticeably because "
              "the scores are large. This is one reason to scale features.")

# ===================================================================================================== 3 DECISION BOUNDARY
SEC = "3  Decision Boundary"
s = deck.divider("Decision Boundary", "Where the model switches from predicting 0 to predicting 1", "art_class.png", SEC)
deck.notes(s, "Section 3, about 20 minutes.")

s = deck.frame("From Probability to a Decision", SEC)
h.formula(s, 2.04, 1.25, 10.81, 0.8, "Predict y = 1 if h_θ(x) ≥ 0.5      Predict y = 0 if h_θ(x) < 0.5", size=21)
for i, (a, b) in enumerate([("h_θ(x) ≥ 0.5", "g(θᵀx) ≥ 0.5"), ("g(z) ≥ 0.5", "z ≥ 0"), ("so", "θᵀx ≥ 0")]):
    x = 2.04 + i * 3.65
    h.node(s, x, 2.5, 3.2, 1.0, f"{a}\n⇔ {b}", fill=TINT, color=TEXT, size=17)
    if i < 2:
        h.arrow(s, x + 3.25, 2.82, 0.35, 0.35)
h.card(s, 2.04, 3.95, 10.81, 1.9, "The decision boundary", ["The set of points where **θᵀx = 0** exactly (h = 0.5)",
       "On one side the model predicts 1, on the other side 0"], size=15)
deck.band(s, "We never need the sigmoid to make a decision: just check the sign of θᵀx")
deck.notes(s, "This is why the boundary of plain logistic regression is linear in the features: θᵀx = 0 is a line (2 "
              "features), a plane (3) or a hyperplane.")

h.wide_fig("Linear and Non-linear Boundaries", SEC, "boundaries.png",
           below="**Left**: predict 1 when −3 + x₁ + x₂ ≥ 0, that is x₁ + x₂ ≥ 3.   **Right**: add x₁² and x₂² as features; "
                 "predict 1 when x₁² + x₂² ≥ 1, outside the unit circle.",
           band="The boundary is a property of θ, not of the training set",
           notes="These are the two examples from Andrew Ng's lecture, redrawn. The training set is used to fit θ; once "
                 "θ is fixed, the boundary is fixed. Higher-order polynomial features give ellipses and far more complex "
                 "shapes, as Exercise 2 part 2 shows.")

h.fig_slide("Exercise 2: the Boundary Found from Data", SEC, "ex2_boundary.png", fig_w=5.6, head="Admission data, 100 students",
            bullets=[f"θᵀx = 0 gives the line  {theta[0]:.2f} + {theta[1]:.3f} x₁ + {theta[2]:.3f} x₂ = 0",
                     "Students above the line: predicted admitted", "89 of 100 students fall on the correct side",
                     "The star is the student with scores 45 and 85: P = 0.776"],
            band="Two exam scores, one straight line, 89% training accuracy",
            notes="Rearranged: x₂ = −(θ₀ + θ₁x₁)/θ₂. That is exactly what plotDecisionBoundary.m draws in the MATLAB "
                  "version of the exercise.")

# ===================================================================================================== 4 COST FUNCTION
SEC = "4  Cost Function"
s = deck.divider("Cost Function", "How to measure a bad fit so that we can find the best θ", "art_cost.png", SEC)
deck.notes(s, "Section 4, about 30 minutes.")

s = deck.frame("The Training Set and the Question", SEC)
h.formula(s, 2.04, 1.25, 10.81, 0.8, "{ (x⁽¹⁾, y⁽¹⁾), (x⁽²⁾, y⁽²⁾), …, (x⁽ᵐ⁾, y⁽ᵐ⁾) }      m examples", size=21)
deck.bullets(s, 2.04, 2.3, 6.3, 3.6, ["Each x = [x₀, x₁, …, xₙ] with **x₀ = 1**", "Each y ∈ {0, 1}",
                                      "Hypothesis h_θ(x) = 1 / (1 + e^−θᵀx)", "**How do we choose θ?**",
                                      "Answer: pick the θ that makes a cost J(θ) as small as possible"], size=16, gap=10)
h.stat(s, 8.7, 2.3, 4.15, 3.55, "m = 100", "students in ex2data1.txt, each with 2 scores and a 0/1 label", size=40)
deck.band(s, "Same recipe as linear regression: define J(θ), then minimise it")
deck.notes(s, "Notation as in Andrew Ng's course: superscript (i) is the example number, subscript j is the feature "
              "number.")

h.fig_slide("Why Not Reuse Squared Error?", SEC, "convexity.png", fig_w=10.81,
            band="Squared error + sigmoid is non-convex; log-loss is convex, so gradient descent finds the global minimum",
            notes="Computed on the real admission data: vary θ₁ with the other two parameters fixed at their best values. "
                  "Left: ½(h − y)² through the sigmoid has flat tails and changes curvature, so gradient descent can stall "
                  "and, in more dimensions, get stuck. Right: the log-loss is a single smooth bowl.")

s = deck.frame("The Logistic Regression Cost", SEC)
h.formula(s, 2.04, 1.25, 6.0, 1.3, "Cost(h, y) =  −log(h)        if y = 1\n                      −log(1 − h)   if y = 0", size=19)
deck.fit_picture(s, h.FIG / "cost_curves.png", 8.3, 1.2, 4.55, 3.4)
deck.table(s, [["True y", "Prediction h", "Cost", "Meaning"], ["1", "0.99", "0.01", "Confident and right: almost free"],
               ["1", "0.5", "0.69", "Unsure: moderate cost"], ["1", "0.01", "4.61", "Confident and wrong: huge cost"],
               ["0", "0.01", "0.01", "Confident and right"], ["0", "0.99", "4.61", "Confident and wrong"]],
           2.04, 2.8, [1.2, 1.6, 1.0, 2.2], size=13.5, row_h=0.47)
deck.text(s, 8.3, 4.75, 4.55, 1.2, "As h → 0 for a true y = 1, the cost → ∞", 15, PRIMARY, bold=True)
deck.band(s, "Being confidently wrong is punished hardest")
deck.notes(s, "−log(0.99) = 0.01, −log(0.5) = 0.693, −log(0.01) = 4.605 (natural logs). Ask: what would the cost be if "
              "the model said exactly 0 for a malignant tumour? Infinite, which is why real code clips h away from 0 and 1.")

s = deck.frame("One Line for Both Cases", SEC)
h.formula(s, 2.04, 1.25, 10.81, 0.8, "Cost(h_θ(x), y) = − y log(h_θ(x)) − (1 − y) log(1 − h_θ(x))", size=21)
h.card(s, 2.04, 2.25, 5.25, 1.6, "If y = 1", "The second term vanishes: cost = −log(h)", size=15)
h.card(s, 7.6, 2.25, 5.25, 1.6, "If y = 0", "The first term vanishes: cost = −log(1 − h)", size=15)
h.formula(s, 2.04, 4.1, 10.81, 1.0, "J(θ) = −(1/m) Σᵢ [ y⁽ⁱ⁾ log h_θ(x⁽ⁱ⁾) + (1 − y⁽ⁱ⁾) log(1 − h_θ(x⁽ⁱ⁾)) ]", size=21)
deck.text(s, 2.04, 5.25, 10.81, 0.7, "Vectorised:  h = g(Xθ),   J(θ) = −(1/m) [ yᵀ log(h) + (1 − y)ᵀ log(1 − h) ]", 15, MUTED)
deck.band(s, "Also called log-loss or binary cross-entropy")
deck.notes(s, "Because y is always exactly 0 or 1, this one-line form is identical to the two-case form. It is the form "
              "costFunction.m asks for in Exercise 2.")

s = deck.frame("Where the Cost Comes From: Maximum Likelihood", SEC)
deck.bullets(s, 2.04, 1.3, 6.4, 4.6, ["The model says P(y = 1 | x) = h and P(y = 0 | x) = 1 − h",
                                      "Both in one formula: P(y | x) = hʸ (1 − h)¹⁻ʸ",
                                      "Likelihood of the whole training set (examples independent): the product over i",
                                      "Take the log: products become sums",
                                      "**Maximising** the log-likelihood = **minimising** its negative = J(θ)"], size=16, gap=10)
h.formula(s, 8.7, 1.3, 4.15, 1.25, "L(θ) = Πᵢ hᵢ^yᵢ (1 − hᵢ)^(1−yᵢ)", size=17)
h.formula(s, 8.7, 2.8, 4.15, 1.25, "−(1/m) log L(θ) = J(θ)", size=19)
h.card(s, 8.7, 4.3, 4.15, 1.55, "Why it matters", "J(θ) is not arbitrary: it picks the θ under which the observed labels are most probable", size=13.5)
deck.band(s, "The cost function is the statistics principle of maximum likelihood, written as a loss")
deck.notes(s, "Andrew Ng mentions this in passing. For M.Tech students it is worth one slide: the same principle gives the "
              "squared-error cost for linear regression when the noise is Gaussian.")

s = deck.frame("Worked Example: the Cost at θ = 0", SEC)
deck.bullets(s, 2.04, 1.3, 6.5, 4.6, ["With θ = [0, 0, 0], θᵀx = 0 for every student", "So h = g(0) = 0.5 for everyone",
                                      "Each example costs −log(0.5) = log 2 = 0.693, whatever its label",
                                      "Average over 100 students: **J(0) = 0.693**",
                                      "Any useful θ must do better than this 'coin-toss' cost"], size=16, gap=10)
h.stat(s, 8.9, 1.3, 3.95, 2.1, "0.693", "J(θ = 0): cost of guessing 50/50")
h.stat(s, 8.9, 3.65, 3.95, 2.2, "0.203", "J at the best θ found for the admission data")
deck.band(s, "Exercise 2 says 'expected cost (approx): 0.693'. A quick check that your cost function is right")
deck.notes(s, "Good debugging habit: before optimising anything, evaluate J at θ = 0 and compare with log 2.")

# ===================================================================================================== 5 OPTIMISATION
SEC = "5  Optimisation"
s = deck.divider("Gradient Descent and Optimisation", "Finding the θ that minimises J(θ)", "art_cost.png", SEC)
deck.notes(s, "Section 5, about 30 minutes.")

s = deck.frame("Gradient Descent for Logistic Regression", SEC)
h.formula(s, 2.04, 1.25, 10.81, 0.8, "Repeat {  θⱼ := θⱼ − α ∂J(θ)/∂θⱼ  }      (update all θⱼ simultaneously)", size=21)
h.formula(s, 2.04, 2.3, 10.81, 0.85, "∂J(θ)/∂θⱼ = (1/m) Σᵢ ( h_θ(x⁽ⁱ⁾) − y⁽ⁱ⁾ ) xⱼ⁽ⁱ⁾", size=23)
h.card(s, 2.04, 3.45, 5.25, 2.4, "Looks identical to linear regression …", "The update rule has exactly the same form as in Week 2", size=15)
h.card(s, 7.6, 3.45, 5.25, 2.4, "… but it is not the same algorithm", "Here h_θ(x) = g(θᵀx), not θᵀx, so the predictions and the gradient are different", size=15)
deck.band(s, "Vectorised: θ := θ − (α/m) Xᵀ( g(Xθ) − y )")
deck.notes(s, "Stress 'simultaneously': compute all the partial derivatives with the old θ, then update. In NumPy the "
              "vectorised line does this automatically.")

s = deck.frame("Deriving the Gradient in Four Lines", SEC)
der = ["For one example: Cost = −y log h − (1 − y) log(1 − h),  with h = g(z), z = θᵀx",
       "∂Cost/∂h = −y/h + (1 − y)/(1 − h) = (h − y) / (h(1 − h))",
       "∂h/∂z = g′(z) = h(1 − h)      and      ∂z/∂θⱼ = xⱼ",
       "Chain rule: ∂Cost/∂θⱼ = (h − y)/(h(1 − h)) · h(1 − h) · xⱼ = **(h − y) xⱼ**"]
for i, t in enumerate(der):
    y = 1.35 + i * 1.05
    h.disc(s, 2.04, y + 0.1, 0.5, str(i + 1), size=15)
    deck.text(s, 2.75, y, 10.1, 0.8, t, 17, TEXT, anchor=MSO_ANCHOR.MIDDLE, font="Cambria")
deck.band(s, "The h(1 − h) terms cancel: the sigmoid's derivative is what makes the gradient so clean")
deck.notes(s, "Average over the m examples to get ∂J/∂θⱼ. This is the payoff of the g′ = g(1 − g) property from section 2.")

s = deck.frame("Worked Example: the Gradient at θ = 0", SEC)
deck.bullets(s, 2.04, 1.3, 6.4, 4.6, ["h = 0.5 for all 100 students; 60 admitted, 40 not",
                                      "θ₀: (1/100) Σ (0.5 − y) = 0.5 − 0.6 = **−0.100**",
                                      "θ₁: (1/100) Σ (0.5 − y) × exam1 = **−12.009**",
                                      "θ₂: (1/100) Σ (0.5 − y) × exam2 = **−11.263**",
                                      "Negative gradient → increasing every θ lowers the cost"], size=16, gap=10)
deck.table(s, [["Gradient", "Python", "Exercise 2 expects"], ["∂J/∂θ₀", "−0.1000", "−0.1000"],
               ["∂J/∂θ₁", "−12.0092", "−12.0092"], ["∂J/∂θ₂", "−11.2628", "−11.2628"]], 8.7, 1.3, [1.3, 1.4, 1.45], size=14, row_h=0.5)
deck.band(s, "θ₁, θ₂ gradients are 100× larger than θ₀'s because exam scores are around 60: scale your features")
deck.notes(s, "The first line can be done by hand: 0.5 − mean(y) = 0.5 − 0.6. The other two need the data, which is what "
              "the code does.")

h.fig_slide("Choosing the Learning Rate α", SEC, "alpha_compare.png", fig_w=6.2, head="Standardised exam scores, 100 iterations",
            bullets=["**α = 0.01**: safe but very slow", "**α = 0.1**: steady", "**α = 1**: fast, reaches 0.204 quickly",
                     "**α = 8**: still converges here, but large α can overshoot and diverge",
                     "Plot J(θ) against iterations: it must go **down every step**"],
            band="Standardise features (mean 0, std 1) first, then try α = 0.01, 0.03, 0.1, 0.3, 1 …",
            notes="Convexity of the log-loss is why even a large α behaves reasonably here. On raw exam scores (≈ 30–100) "
                  "the same α values would oscillate badly; standardising makes all directions similar in scale.")

h.fig_slide("Gradient Descent on the Admission Data", SEC, "gd_curve.png", fig_w=6.2, head="α = 1, standardised scores",
            table=([["Iterations", "J(θ)"], ["1", "0.559"], ["10", "0.306"], ["100", "0.210"], ["400", "0.2036"]], [2.0, 2.0], 14),
            bullets=["Reaches the same minimum (0.2035) as BFGS"],
            band="Most of the progress happens in the first 10–20 steps",
            notes="Log scale on the x axis. The θ found on standardised features differs from θ on raw scores, but the "
                  "predictions are identical; convert back with θ_raw,j = θ_j / σ_j and adjust θ₀.")

s = deck.frame("Advanced Optimisation: Let a Library Do It", SEC)
h.grid(s, [("Conjugate gradient", "Uses past directions to avoid zig-zagging"), ("BFGS", "Builds up curvature information: what MATLAB's fminunc does"),
           ("L-BFGS", "Memory-light BFGS for many features; scikit-learn's default")], cols=3, bottom=3.9, size=14.5)
h.card(s, 2.04, 4.15, 5.25, 1.7, "Advantages", ["No α to pick", "Usually much faster than plain gradient descent"], size=14)
h.card(s, 7.6, 4.15, 5.25, 1.7, "You still supply", ["A function for J(θ)", "A function for its gradient"], size=14)
deck.band(s, "MATLAB fminunc(@costFunction, …)  ↔  Python scipy.optimize.minimize(cost, θ, jac=gradient)")
deck.notes(s, "Andrew Ng's advice applies: you don't need to know how these work inside to use them well, as long as "
              "your cost and gradient are correct. Check the gradient numerically if in doubt.")

# ===================================================================================================== 6 MULTICLASS
SEC = "6  Multiclass"
s = deck.divider("Multiclass Classification", "One-vs-all: K binary classifiers for K classes", "art_multi.png", SEC)
deck.notes(s, "Section 6, about 15 minutes.")

s = deck.frame("More than Two Classes", SEC)
h.grid(s, [("Email folders", "Work, friends, family, hobby: y ∈ {1, 2, 3, 4}"), ("Weather", "Sunny, cloudy, rain, snow"),
           ("Power quality", "Normal, sag, swell, harmonic (Lab 6 case E)"), ("Handwritten digits", "0–9: ten classes (Exercise 3)")],
       cols=2, size=15)
deck.band(s, "Logistic regression is binary. How do we handle K classes?")
deck.notes(s, "Exercise 3 of the same course uses one-vs-all logistic regression on handwritten digits.")

h.wide_fig("One-vs-All (One-vs-Rest)", SEC, "one_vs_all.png",
           below="Train one classifier per class: h⁽ⁱ⁾(x) = P(y = i | x; θ⁽ⁱ⁾), treating class i as 1 and all others as 0. "
                 "For a new x, pick the class whose classifier is most confident: **ŷ = argmaxᵢ h⁽ⁱ⁾(x)**.",
           band="K classes → K logistic regressions → choose the largest probability",
           notes="Each panel is a real logistic regression fitted on the same 75 points. The last panel shows the regions "
                 "where each classifier wins.")

s = deck.frame("One-vs-All vs Softmax", SEC)
h.card(s, 2.04, 1.3, 5.25, 4.55, "One-vs-all", ["K separate binary models", "Probabilities need not add up to 1",
       "Simple, parallel, easy to explain", "scikit-learn: `OneVsRestClassifier(LogisticRegression())`"], size=15)
h.card(s, 7.6, 1.3, 5.25, 4.55, "Softmax (multinomial)", ["One model with K outputs: P(y = k) = e^(θₖᵀx) / Σⱼ e^(θⱼᵀx)",
       "Probabilities add up to 1", "The output layer of most neural networks",
       "scikit-learn: `LogisticRegression()` does this by default for K > 2"], size=15)
deck.band(s, "Both give a linear boundary between each pair of classes")
deck.notes(s, "Softmax is the natural generalisation of the sigmoid; with K = 2 it reduces exactly to logistic regression.")

# ===================================================================================================== 7 REGULARISATION
SEC = "7  Regularisation"
s = deck.divider("Overfitting and Regularisation", "When the model learns the noise, and the λ penalty that stops it",
                 "art_overfit.png", SEC)
deck.notes(s, "Section 7, about 30 minutes.")

h.wide_fig("Underfitting, Just Right, Overfitting", SEC, "fit_types.png",
           below="**Underfit**: too simple to follow the data (a line for a round cluster).   **Overfit**: polynomial degree 8 "
                 "with no penalty bends round every noisy point, including 5 deliberately flipped labels.",
           band="An overfit model fits the training set very well but fails on new examples",
           notes="Same 60 points in all three panels; only the model changes: degree 1, degree 2, degree 8 with almost no "
                 "regularisation.")

s = deck.frame("Two Ways to Fight Overfitting", SEC)
h.card(s, 2.04, 1.3, 5.25, 4.55, "1. Reduce the number of features", ["Select by hand which features to keep",
       "Or use a feature-selection method", "Risk: throws away information that might help"], num="1", size=15)
h.card(s, 7.6, 1.3, 5.25, 4.55, "2. Regularisation", ["Keep all the features", "But shrink the parameters θⱼ towards 0",
       "Works well when many features each help a little"], num="2", size=15)
deck.band(s, "Regularisation is the usual choice: keep the features, limit how much each one can do")
deck.notes(s, "Getting more training data is a third remedy, when it is possible.")

s = deck.frame("The Intuition: Make Large θ Expensive", SEC)
h.formula(s, 2.04, 1.25, 10.81, 0.8, "minimise  J(θ) + 1000 θ₃² + 1000 θ₄²", size=23)
deck.bullets(s, 2.04, 2.35, 10.81, 2.2, ["Suppose the model uses x₁, x₂, x₁², x₁²x₂ … and θ₃, θ₄ belong to the wiggly high-order terms",
                                         "With a huge price on θ₃² and θ₄², the minimiser sets **θ₃ ≈ 0, θ₄ ≈ 0**",
                                         "The high-order terms drop out and the boundary becomes simpler and smoother"], size=16, gap=10)
h.card(s, 2.04, 4.6, 10.81, 1.25, "We don't know in advance which θ to shrink",
       "So penalise all of them (except θ₀) with one shared weight λ", size=15)
deck.band(s, "Small parameter values → simpler hypothesis → less prone to overfitting")
deck.notes(s, "This is Andrew Ng's housing-price example transferred to classification.")

s = deck.frame("Regularised Cost Function", SEC)
h.formula(s, 2.04, 1.25, 10.81, 1.1, "J(θ) = −(1/m) Σᵢ [ y⁽ⁱ⁾ log h_θ(x⁽ⁱ⁾) + (1 − y⁽ⁱ⁾) log(1 − h_θ(x⁽ⁱ⁾)) ]  +  (λ / 2m) Σⱼ₌₁ⁿ θⱼ²", size=19)
h.grid(s, [("Fit term", "The usual log-loss: how well θ explains the labels"),
           ("Penalty term", "(λ/2m) × sum of squared θⱼ: how complex the model is"),
           ("θ₀ is not penalised", "The sum starts at j = 1: the intercept may be as large as it likes")], cols=3, top=2.6, size=14.5)
deck.band(s, "λ sets the balance between fitting the data and keeping θ small")
deck.notes(s, "This is costFunctionReg.m in Exercise 2. Students often forget to leave θ₀ out of the penalty; the "
              "expected-cost check at the end of section 8 catches that mistake.")

s = deck.frame("Regularised Gradient Descent", SEC)
h.formula(s, 2.04, 1.25, 10.81, 0.75, "θ₀ := θ₀ − α (1/m) Σᵢ ( h_θ(x⁽ⁱ⁾) − y⁽ⁱ⁾ ) x₀⁽ⁱ⁾", size=20)
h.formula(s, 2.04, 2.15, 10.81, 0.85, "θⱼ := θⱼ − α [ (1/m) Σᵢ ( h_θ(x⁽ⁱ⁾) − y⁽ⁱ⁾ ) xⱼ⁽ⁱ⁾ + (λ/m) θⱼ ]      j = 1 … n", size=20)
h.formula(s, 2.04, 3.2, 10.81, 0.85, "⇔   θⱼ := θⱼ (1 − α λ/m) − α (1/m) Σᵢ ( h_θ(x⁽ⁱ⁾) − y⁽ⁱ⁾ ) xⱼ⁽ⁱ⁾", size=20)
deck.bullets(s, 2.04, 4.3, 10.81, 1.6, ["(1 − αλ/m) is a little less than 1: every step first **shrinks** θⱼ slightly, then "
                                        "takes the usual step (often called **weight decay**)",
                                        "For BFGS / fminunc just add (λ/m) θⱼ to the gradient for j ≥ 1"], size=15)
deck.band(s, "Same form as regularised linear regression, but again with h_θ(x) = g(θᵀx)")
deck.notes(s, "Example: α = 1, λ = 1, m = 118 gives a shrink factor of 0.9915 per step.")

s = deck.frame("Choosing λ", SEC)
h.grid(s, [("λ = 0", "No regularisation: may overfit", "1"), ("λ just right", "Smooth boundary that generalises", "2"),
           ("λ too large", "All θⱼ ≈ 0: boundary too simple, underfits", "3")], cols=3, bottom=3.9, size=15)
deck.bullets(s, 2.04, 4.15, 10.81, 1.7, ["Pick λ with a **validation set** or **cross-validation**, never on the test set",
                                         "Try λ = 0, 0.01, 0.03, 0.1, 0.3, 1, 3, 10 … and keep the best validation score",
                                         "scikit-learn uses **C = 1/λ**: a small C means strong regularisation"], size=15)
deck.band(s, "Section 8 shows all three cases on the microchip data")
deck.notes(s, "Common confusion: in LogisticRegression(C=…) larger C means LESS regularisation. Its default C = 1.0 "
              "regularises a little, which is why we used C = 1e6 to reproduce the unregularised Exercise 2 answer.")

# ===================================================================================================== 8 EXERCISE 2
SEC = "8  Exercise 2"
s = deck.divider("Exercise 2 in Python", "Andrew Ng's programming exercise: admissions (part 1) and microchips (part 2)",
                 "art_code.png", SEC)
deck.notes(s, "Section 8, about 45 minutes with the scripts run live.")

h.table_slide("From MATLAB Files to Python Functions", SEC,
              [["Exercise 2 file", "What it does", "In our Python scripts"],
               ["ex2data1.txt", "100 students: exam 1, exam 2, admitted?", "loaded with np.loadtxt"],
               ["ex2data2.txt", "118 microchips: test 1, test 2, accepted?", "loaded with np.loadtxt"],
               ["sigmoid.m", "g(z)", "sigmoid(z)"], ["costFunction.m", "J(θ) and its gradient", "cost(), gradient()"],
               ["fminunc", "Finds the best θ", "scipy.optimize.minimize(..., method='BFGS')"],
               ["predict.m", "Threshold at 0.5", "(sigmoid(X @ theta) >= 0.5)"],
               ["mapFeature.m", "2 features → 28 polynomial terms", "map_feature()"],
               ["costFunctionReg.m", "Regularised J(θ) and gradient", "cost_reg(), grad_reg()"]],
              [2.6, 4.0, 4.21], size=14, row_h=0.5,
              band="Two scripts: ex2_part1_admission.py and ex2_part2_microchips.py, in the same folder as this deck",
              notes="The data files come from the original ex1-ex8-matlab.zip. Keep them next to the scripts.")

h.fig_slide("Part 1: the Admission Data", SEC, "ex2_scatter.png", fig_w=5.6, head="Can we predict admission from two exams?",
            bullets=["100 past applicants, 60 admitted", "x₁ = exam 1 score, x₂ = exam 2 score (≈ 30–100)",
                     "High on both → mostly admitted", "The two groups look separable by a straight line"],
            band="Always plot the data first: it tells you a linear boundary should work",
            notes="This plot is what plotData.m produces in the MATLAB exercise.")

h.code_side("Code: Sigmoid, Cost and Gradient", SEC, P1, [(8, 25)],
            [("L8–9", "Load the 100 rows; first two columns are the scores, the last is the label"),
             ("L11", "Add the column of ones (x₀ = 1) so θ₀ acts as the intercept"),
             ("L14–15", "g(z) = 1 / (1 + e^−z), applied element by element"),
             ("L19", "h = g(Xθ) for all students at once; clip keeps log() finite"),
             ("L20", "**Log-loss**: −mean[ y log h + (1 − y) log(1 − h) ]"),
             ("L23–25", "**Gradient**: Xᵀ(h − y) / m, all θⱼ in one line")],
            width=60, pw=6.8,
            notes="Lines 28–31 print the checks: cost 0.6931 and gradient [−0.1, −12.0092, −11.2628] at θ = 0, exactly "
                  "as the exercise expects.")

h.code_side("Code: Optimise, Predict, Check", SEC, P1, [(34, 43), (57, 59)],
            [("L34", "BFGS minimises the cost using our gradient: Python's fminunc"),
             ("L35–37", f"θ = [{theta[0]:.3f}, {theta[1]:.3f}, {theta[2]:.3f}], cost 0.2035"),
             ("L39–40", "Probability for a student with 45 and 85: **0.776**"),
             ("L42–43", "Predict 1 when h ≥ 0.5: **89%** of training students correct"),
             ("L57–59", "scikit-learn with C = 10⁶ (almost no penalty) gives the **same θ and 0.776**")],
            width=60, pw=6.8, band="From-scratch NumPy and scikit-learn agree to three decimals",
            notes="Lines 46–54 (not shown) run plain gradient descent on standardised scores; its learning curve is on "
                  "the optimisation slides.")

h.table_slide("Part 1 Results Against the Exercise's Expected Values", SEC,
              [["Check", "Exercise 2 expects", "Our Python result"], ["Cost at θ = 0", "0.693", "0.6931"],
               ["Gradient at θ = 0", "−0.1000, −12.0092, −11.2628", "−0.1000, −12.0092, −11.2628"],
               ["Cost at best θ", "0.203", "0.2035"], ["Best θ", "−25.161, 0.206, 0.201", "−25.161, 0.206, 0.201"],
               ["P(admit | 45, 85)", "0.775 ± 0.002", "0.776"], ["Training accuracy", "89.0%", "89.0%"]],
              [3.0, 3.9, 3.91], size=15, row_h=0.56,
              band="Every check passes: the Python version is a faithful translation",
              notes="The expected values are the ones printed in the exercise's own script (ex2.mlx).")

h.fig_slide("Part 2: the Microchip Data", SEC, "ex2_chips.png", fig_w=5.6, head="Accept or reject from two QA tests?",
            bullets=["118 microchips, two test results each", "Accepted chips sit in the middle, rejected ones around them",
                     "**No straight line** can separate them", "Idea: add polynomial features so the boundary can curve"],
            band="Non-linear data needs non-linear features, and then regularisation to keep them in check",
            notes="This is where the circle example from section 3 becomes real.")

h.code_side("Code: Feature Mapping and Regularised Cost", SEC, P2, [(10, 32)],
            [("L10–16", "**map_feature**: all x₁ᵃx₂ᵇ with a + b ≤ 6, so 2 features become **28**"),
             ("L23–24", "Predictions h = g(Xθ), clipped for safe logs"),
             ("L25", "Penalty (λ/2m) Σθⱼ², starting from **θ₁**: θ₀ is left out"),
             ("L26", "Log-loss plus penalty"),
             ("L29–32", "Gradient plus (λ/m)θⱼ for j ≥ 1")],
            width=62, pw=7.0,
            notes="Lines 35–45 build the 118 × 28 matrix, check the cost at θ = 0 (0.693) and fit for λ = 0, 1 and 100.")

h.wide_fig("Part 2 Results: the Effect of λ", SEC, "ex2_lambdas.png",
           below="Training accuracy falls as λ rises, yet λ = 1 gives the boundary we would trust on new chips. The largest "
                 "|θⱼ| is about 3,500 with λ = 0, 2.0 with λ = 1 and 0.1 with λ = 100.",
           band="Highest training accuracy is not the goal: λ = 1 matches the exercise's expected 83.1%",
           notes="λ = 0: wiggly boundary with islands (overfit). λ = 1: smooth closed curve. λ = 100: too small and too "
                 "round (underfit). The huge θ values at λ = 0 are the classic sign of overfitting.")

# ===================================================================================================== 9 EVALUATION
SEC = "9  Evaluation"
s = deck.divider("Evaluating a Classifier", "Beyond accuracy: confusion matrix, precision, recall and ROC", "art_class.png", SEC)
deck.notes(s, "Section 9, about 20 minutes. Not in Andrew Ng's Week 3, but students need it for every lab.")

s = deck.frame("Confusion Matrix: Admission Model", SEC)
cells = [("TN = 34", "rejected, predicted rejected", "F7E1E7"), ("FP = 6", "rejected, predicted admitted", "FFFFFF"),
         ("FN = 5", "admitted, predicted rejected", "FFFFFF"), ("TP = 55", "admitted, predicted admitted", "F7E1E7")]
deck.text(s, 3.5, 1.3, 5.0, 0.4, "Predicted 0                      Predicted 1", 15, PRIMARY, bold=True)
for i, (big, lab, fill) in enumerate(cells):
    x, y = 3.2 + (i % 2) * 2.75, 1.8 + (i // 2) * 2.0
    deck.rect(s, x, y, 2.6, 1.85, fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06, line=PRIMARY, name=f"Cell {big}")
    deck.text(s, x, y + 0.15, 2.6, 0.8, big, 26, PRIMARY, bold=True, align=PP_ALIGN.CENTER)
    deck.text(s, x + 0.1, y + 0.95, 2.4, 0.8, lab, 12.5, TEXT, align=PP_ALIGN.CENTER)
deck.text(s, 2.04, 2.4, 1.1, 0.6, "Actual 0", 14, PRIMARY, bold=True)
deck.text(s, 2.04, 4.4, 1.1, 0.6, "Actual 1", 14, PRIMARY, bold=True)
deck.table(s, [["Measure", "Formula", "Value"], ["Accuracy", "(TP + TN) / all", "0.890"], ["Precision", "TP / (TP + FP)", "0.902"],
               ["Recall", "TP / (TP + FN)", "0.917"], ["F1", "2PR / (P + R)", "0.909"]], 9.1, 1.8, [1.25, 1.65, 0.85], size=13.5, row_h=0.5)
deck.band(s, "Precision: when it says 'admit', how often is it right?  Recall: of those admitted, how many did it find?")
deck.notes(s, "Output of ex2_part1_admission.py, lines 62–63, on the training set. Accuracy alone hides which mistakes "
              "are made; with rare classes (faults, fraud) it can be very misleading.")

h.table_slide("Moving the Threshold", SEC,
              [["Threshold", "TP", "FP", "FN", "Precision", "Recall", "Use when"],
               ["0.3", "59", "7", "1", "0.894", "0.983", "Missing a positive is costly (faults, cancer)"],
               ["0.5", "55", "6", "5", "0.902", "0.917", "Balanced default"],
               ["0.7", "52", "3", "8", "0.945", "0.867", "False alarms are costly (spam to junk)"]],
              [1.3, 0.7, 0.7, 0.7, 1.25, 1.1, 5.06], size=14, row_h=0.6,
              intro="h_θ(x) is a probability, so 0.5 is a choice, not a rule. Admission model:",
              band="Lower threshold → higher recall, lower precision. Higher threshold → the reverse",
              notes="Computed in make_figures.py from the fitted θ. For a protection relay, missing a fault (FN) is far "
                    "worse than a false trip (FP), so a low threshold is sensible.")

h.fig_slide("ROC Curve: All Thresholds at Once", SEC, "roc.png", fig_w=5.4, head="Admission model",
            bullets=["Each point = one threshold: true-positive rate against false-positive rate",
                     "Top-left corner = perfect classifier", "Diagonal = random guessing",
                     "**AUC = 0.973**: a randomly chosen admitted student gets a higher h than a rejected one 97% of the time"],
            band="AUC compares models without choosing a threshold first",
            notes="scikit-learn: roc_curve(y, probabilities) and roc_auc_score(y, probabilities). These are training-set "
                  "numbers; in practice report them on a held-out test set.")

# ===================================================================================================== SUMMARY
SEC = "Summary"
s = deck.divider("Summary", "The formulas on one page, takeaways and practice questions", "art_summary.png", SEC)
deck.notes(s, "About 15 minutes.")

h.table_slide("All the Formulas on One Page", SEC,
              [["Item", "Formula"], ["Hypothesis", "h_θ(x) = g(θᵀx) = 1 / (1 + e^−θᵀx)"],
               ["Meaning", "h_θ(x) = P(y = 1 | x; θ)"], ["Decision", "predict 1 if θᵀx ≥ 0"],
               ["Cost", "J(θ) = −(1/m) Σ [ y log h + (1 − y) log(1 − h) ] + (λ/2m) Σⱼ≥₁ θⱼ²"],
               ["Gradient", "∂J/∂θⱼ = (1/m) Σ (h − y) xⱼ + (λ/m) θⱼ   (no λ term for j = 0)"],
               ["Update", "θⱼ := θⱼ − α ∂J/∂θⱼ, all j simultaneously"], ["Multiclass", "ŷ = argmaxᵢ h⁽ⁱ⁾(x)  (one-vs-all)"]],
              [2.2, 8.61], size=15, row_h=0.56, band="Print this slide as the revision sheet",
              notes="Ask students to derive each line from the previous ones without looking.")

h.takeaways("Logistic Regression in Five Sentences", SEC,
            ["The **sigmoid** turns θᵀx into a probability between 0 and 1.",
             "The **decision boundary** is θᵀx = 0: linear in the features, curved with polynomial features.",
             "The **log-loss** is convex and comes from maximum likelihood; squared error is not used.",
             "**Gradient descent** has the same form as linear regression, with h = g(θᵀx).",
             "**Regularisation** (λ) keeps θ small and stops overfitting; θ₀ is not penalised."],
            "Next: neural networks, which stack many logistic units",
            "Point out that a neural network unit with a sigmoid activation is exactly a logistic regression.")

h.practice("Practice Questions", SEC,
           ["θ = [−6, 0.05, 1]. Predict for x₁ = 40, x₂ = 3. What is h_θ(x)?",
            "With θ = [5, −1, 0], sketch the decision boundary. Which side predicts y = 1?",
            "For one example y = 1, h = 0.2. What is its cost? And if y = 0?",
            "Show that g′(z) = g(z)(1 − g(z)).",
            "Why is θ₀ left out of the regularisation term?",
            "A fault detector must miss almost no faults. Raise or lower the threshold? What happens to precision?"],
           ["z = −6 + 2 + 3 = −1, h = g(−1) = 0.269, predict 0.",
            "θᵀx ≥ 0 ⇔ 5 − x₁ ≥ 0 ⇔ x₁ ≤ 5: a vertical line at x₁ = 5; y = 1 on the left.",
            "y = 1: −ln 0.2 = 1.609. y = 0: −ln 0.8 = 0.223.",
            "g = (1 + e^−z)^−1; g′ = e^−z/(1 + e^−z)² = g · (1 − g).",
            "θ₀ only shifts the boundary; shrinking it does not reduce model complexity and would bias predictions.",
            "Lower the threshold: recall rises, precision falls (more false alarms)."])

s = deck.frame("References and Further Reading", SEC)
deck.bullets(s, 2.04, 1.3, 10.81, 4.6, [
    "Ng, A. Machine Learning (Coursera / Stanford). Week 3: Logistic Regression, Regularisation. Programming Exercise 2.",
    "Ng, A. CS229 Lecture Notes, Part II: Classification and logistic regression. Stanford University.",
    "Bishop, C. M. (2006). Pattern Recognition and Machine Learning, §4.3. Springer.",
    "Hastie, T., Tibshirani, R. & Friedman, J. (2009). The Elements of Statistical Learning, §4.4. Springer.",
    "Géron, A. (2022). Hands-On Machine Learning with Scikit-Learn, Keras and TensorFlow, 3rd ed., ch. 4. O'Reilly.",
    "scikit-learn documentation: LogisticRegression, roc_curve, confusion_matrix."], size=15, gap=10)
deck.band(s, "Andrew Ng's videos for Week 3 are the best companion to this deck")
deck.notes(s, "Students can watch the Week 3 videos before the lecture and then run the two scripts in the lab.")

s = deck.new_slide()
deck.rect(s, 0, 0, 13.333, 7.5, PRIMARY, name="Background")
deck.fit_picture(s, D / "assets" / "logo_white.png", 0.9, 0.8, 3.3, 1.1, name="Amrita logo")
deck.text(s, 0.9, 2.4, 11.5, 1.2, "Thank You", 54, "FFFFFF", bold=True)
deck.rect(s, 0.9, 3.65, 1.2, 0.06, "FFFFFF", name="Rule")
deck.text(s, 0.9, 3.9, 11.5, 0.6, "Questions and discussion", 24, SUBTLE)
deck.text(s, 0.9, 4.9, 11.5, 1.2, ["Lab: run ex2_part1_admission.py and ex2_part2_microchips.py, then try λ = 0.1 and 10",
                                   "Vishakh K H · Department of Electrical and Electronics Engineering · Amrita Vishwa Vidyapeetham, Amritapuri"],
          16, "FFFFFF", spacing=8)
deck.notes(s, "Open the floor for questions.")

deck.save(OUT)
print("slides:", deck.n)
for w in deck.warnings:
    print("WARN", w)
