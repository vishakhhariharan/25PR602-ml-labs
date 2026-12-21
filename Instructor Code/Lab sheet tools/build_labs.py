"""Build K-Means and Neural Network lab sheets using the Linear Regression lab sheet as the formatting template."""
import copy
import sys
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

TEMPLATE = Path(sys.argv[1])
OUT_DIR = Path(sys.argv[2])
SLD_PNG = OUT_DIR / "feeder_sld.png"
FONT = "Times New Roman"


class LabSheet:
    def __init__(self, exp_no, title):
        self.doc = docx.Document(TEMPLATE)
        body = self.doc.element.body
        src = self.doc.paragraphs
        # header block = everything up to and including the centred title paragraph
        title_idx = next(i for i, p in enumerate(src) if p.text.strip() == "Linear Regression")
        self.hdr = [copy.deepcopy(p._p) for p in src[:title_idx + 1]]
        self.table_tpl = copy.deepcopy(self.doc.tables[0]._tbl)
        numbering = self.doc.part.numbering_part.element
        abstract = {n.get(qn("w:numId")): n.find(qn("w:abstractNumId")).get(qn("w:val"))
                    for n in numbering.findall(qn("w:num"))}
        self.numbering = numbering
        self.dec_abs = abstract["7"]
        self.bul_num = 3
        self.next_num = max(int(k) for k in abstract) + 1
        for el in list(body):
            if el.tag != qn("w:sectPr"):
                body.remove(el)
        self.sectPr = body.find(qn("w:sectPr"))

        exp_line = next(p for p in self.hdr if "Experiment" in "".join(t.text for t in p.iter(qn("w:t"))))
        # the "1" may sit in its own run; tabs are separate elements, so edit runs in place
        for t in exp_line.iter(qn("w:t")):
            if "1" in t.text:
                t.text = t.text.replace("1", str(exp_no), 1)
                break
        title_p = self.hdr[-1]
        ts = list(title_p.iter(qn("w:t")))
        ts[0].text = title
        for t in ts[1:]:
            t.text = ""
        for p in self.hdr:
            self._append(p)

    def _append(self, el):
        self.sectPr.addprevious(el)

    def _new_par(self):
        p = self.doc.add_paragraph()  # appended before sectPr by python-docx
        return p

    def _run(self, p, text, bold=False, size=12, italic=False, mono=False):
        r = p.add_run(text)
        r.bold = bold
        r.italic = italic
        r.font.size = Pt(size)
        r.font.name = "Consolas" if mono else FONT
        return r

    def _rich(self, p, text, size=12):
        """**bold** segments inside text."""
        parts = text.split("**")
        for i, part in enumerate(parts):
            if part:
                self._run(p, part, bold=(i % 2 == 1), size=size)

    def heading(self, text):
        p = self._new_par()
        p.paragraph_format.space_before = Pt(10)
        self._run(p, text, bold=True, size=18)

    def subheading(self, text):
        p = self._new_par()
        p.paragraph_format.space_before = Pt(6)
        self._run(p, text, bold=True, size=12)

    def para(self, text):
        p = self._new_par()
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        self._rich(p, text)

    def equation(self, text):
        p = self._new_par()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self._run(p, text, italic=True, size=12)

    def code(self, text):
        p = self._new_par()
        p.paragraph_format.left_indent = Pt(36)
        self._run(p, text, size=11, mono=True)

    def _set_num(self, p, num_id, level):
        pPr = p._p.get_or_add_pPr()
        numPr = OxmlElement("w:numPr")
        ilvl = OxmlElement("w:ilvl")
        ilvl.set(qn("w:val"), str(level))
        nid = OxmlElement("w:numId")
        nid.set(qn("w:val"), str(num_id))
        numPr.append(ilvl)
        numPr.append(nid)
        pPr.append(numPr)

    def _fresh_decimal(self):
        # a private copy of the decimal abstractNum per list, so every list restarts at 1
        abstracts = self.numbering.findall(qn("w:abstractNum"))
        src = next(a for a in abstracts if a.get(qn("w:abstractNumId")) == self.dec_abs)
        new_abs = copy.deepcopy(src)
        new_abs_id = str(max(int(a.get(qn("w:abstractNumId"))) for a in abstracts) + 1)
        new_abs.set(qn("w:abstractNumId"), new_abs_id)
        nsid = new_abs.find(qn("w:nsid"))
        if nsid is not None:
            nsid.set(qn("w:val"), "%08X" % (0x1A2B0000 + int(new_abs_id)))
        abstracts[-1].addnext(new_abs)
        num = OxmlElement("w:num")
        num.set(qn("w:numId"), str(self.next_num))
        a = OxmlElement("w:abstractNumId")
        a.set(qn("w:val"), new_abs_id)
        num.append(a)
        self.numbering.append(num)
        self.next_num += 1
        return self.next_num - 1

    def numbered(self, items):
        """items: str or (str, [sub-items])."""
        nid = self._fresh_decimal()
        for item in items:
            text, subs = (item, []) if isinstance(item, str) else item
            p = self._new_par()
            self._set_num(p, nid, 0)
            self._rich(p, text)
            for s in subs:
                sp = self._new_par()
                self._set_num(sp, nid, 1)
                self._rich(sp, s)

    def bullets(self, items):
        for item in items:
            p = self._new_par()
            self._set_num(p, self.bul_num, 0)
            self._rich(p, item)

    def table(self, rows):
        tbl = copy.deepcopy(self.table_tpl)
        trs = tbl.findall(qn("w:tr"))
        header_tpl, body_tpl = trs[0], trs[1]
        for tr in trs:
            tbl.remove(tr)
        ncols = len(rows[0])

        def fill(tr_tpl, values):
            tr = copy.deepcopy(tr_tpl)
            tcs = tr.findall(qn("w:tc"))
            while len(tcs) < ncols:
                tr.append(copy.deepcopy(tcs[-1]))
                tcs = tr.findall(qn("w:tc"))
            for tc in tcs[ncols:]:
                tr.remove(tc)
            for tc, val in zip(tr.findall(qn("w:tc")), values):
                ps = tc.findall(qn("w:p"))
                for extra in ps[1:]:
                    tc.remove(extra)
                ts = list(ps[0].iter(qn("w:t")))
                ts[0].text = str(val)
                ts[0].set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
                for t in ts[1:]:
                    t.text = ""
            return tr

        tbl.append(fill(header_tpl, rows[0]))
        for r in rows[1:]:
            tbl.append(fill(body_tpl, r))
        # make columns equal width across the text area
        grid = tbl.find(qn("w:tblGrid"))
        if grid is not None:
            for gc in list(grid):
                grid.remove(gc)
            for _ in range(ncols):
                gc = OxmlElement("w:gridCol")
                gc.set(qn("w:w"), str(9360 // ncols))
                grid.append(gc)
        for tc in tbl.iter(qn("w:tc")):
            tcPr = tc.find(qn("w:tcPr"))
            if tcPr is not None:
                w = tcPr.find(qn("w:tcW"))
                if w is not None:
                    w.set(qn("w:w"), str(9360 // ncols))
                    w.set(qn("w:type"), "dxa")
        self._append(tbl)
        self._new_par()

    def picture(self, path, caption, width_in=6.5):
        from docx.shared import Inches
        self.doc.add_picture(str(path), width=Inches(width_in))
        self.doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        p = self._new_par()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self._run(p, caption, italic=True, size=10)

    def blank_line(self, label):
        p = self._new_par()
        self._run(p, f"{label}: __________________________", bold=True)

    def save(self, name):
        path = OUT_DIR / name
        self.doc.save(path)
        return path


def kmeans_sheet():
    s = LabSheet(3, "K-Means Clustering")
    s.heading("Objectives")
    s.numbered([
        "To understand the concept of **Unsupervised Learning** and **Clustering**.",
        "To implement **K-Means Clustering** using the Scikit-learn library.",
        "To group people into income groups based on their **Age** and **Income**.",
        "To study the effect of **feature scaling (Min-Max Normalization)** on clustering.",
        "To determine the optimal number of clusters using the **Elbow Method**.",
    ])

    s.heading("Introduction")
    s.para("K-Means is one of the most widely used **unsupervised machine learning** algorithms. Unlike regression "
           "and classification, the data used in clustering has **no target/label column**. The algorithm groups "
           "similar data points together so that points in the same cluster are close to each other and far from "
           "points in other clusters.")
    s.para("Each cluster is represented by its **centroid** (the mean of all points in that cluster). The algorithm "
           "works as follows:")
    s.numbered([
        "Choose the number of clusters **K**.",
        "Randomly initialize K centroids.",
        "Assign every data point to the nearest centroid (using Euclidean distance).",
        "Recompute each centroid as the mean of the points assigned to it.",
        "Repeat steps 3 and 4 until the centroids no longer change (convergence).",
    ])
    s.para("The Euclidean distance between a point x and a centroid μ is:")
    s.equation("d(x, μ) = √[(x₁ − μ₁)² + (x₂ − μ₂)²]")
    s.para("K-Means tries to minimize the **Sum of Squared Errors (SSE)**, also called the "
           "**Within-Cluster Sum of Squares (WCSS)** or **inertia**:")
    s.equation("SSE = Σ (k = 1 to K)  Σ (x in Cₖ)  ‖x − μₖ‖²")
    s.para("where:")
    s.bullets([
        "**K** = Number of clusters",
        "**Cₖ** = Set of points belonging to cluster k",
        "**μₖ** = Centroid of cluster k",
    ])

    s.heading("Dataset Description")
    s.para("The **income.csv** dataset contains the age and annual income of **22 people**. "
           "It has no output label; the aim is to discover natural groups in the data.")
    s.table([
        ["Variable", "Description"],
        ["Name", "Name of the person (identifier – not used for clustering)"],
        ["Age", "Age of the person in years (26 – 43)"],
        ["Income($)", "Annual income in US dollars (45,000 – 162,000)"],
    ])
    s.para("In this experiment, the **features used for clustering** are **Age** and **Income($)**.")

    s.subheading("Procedure")
    s.numbered([
        "Import the required Python libraries (Pandas, Matplotlib, Scikit-learn).",
        "Load the income dataset using Pandas.",
        "Display the dataset and understand its features.",
        "Visualize the dataset using a scatter plot (Age vs. Income).",
        "Apply K-Means clustering on the raw data.",
        "Scale the features using Min-Max Normalization and apply K-Means again.",
        "Plot the clusters along with their centroids.",
        "Use the Elbow Method to find the optimal value of K.",
    ])

    s.subheading("Part A: K-Means on the Raw Data")
    s.numbered([
        "Load **income.csv** and display the first five rows using **df.head()**.",
        "Draw a scatter plot of **Age** (x-axis) vs. **Income($)** (y-axis).",
        "From the scatter plot, estimate how many groups are visible.",
        "Create a K-Means model with **n_clusters = 3**.",
        "Fit the model on the **Age** and **Income($)** columns and predict the cluster of each person using **fit_predict()**.",
        "Add the predicted cluster number as a new column **cluster** in the DataFrame.",
        "Display the cluster centroids using **km.cluster_centers_**.",
        "Plot each cluster in a different colour and mark the centroids with a ‘*’ marker.",
        "Observe whether the clusters are formed correctly. Comment on the result.",
    ])
    s.code("from sklearn.cluster import KMeans\nkm = KMeans(n_clusters=3, random_state=0)\n"
           "y_predicted = km.fit_predict(df[['Age', 'Income($)']])")

    s.subheading("Part B: Effect of Feature Scaling (Min-Max Normalization)")
    s.para("Age is in the range of tens, while Income is in the range of lakhs. Since K-Means uses distance, the "
           "feature with the larger range dominates. Min-Max scaling brings every feature to the range 0 – 1:")
    s.equation("x_scaled = (x − x_min) / (x_max − x_min)")
    s.numbered([
        "Scale the **Age** and **Income($)** columns using **MinMaxScaler** from Scikit-learn.",
        "Display the scaled data and draw the scatter plot again.",
        "Apply K-Means with **n_clusters = 3** on the scaled data.",
        "Display the new cluster centroids.",
        "Plot the new clusters along with their centroids.",
        "Compare the clusters obtained in Part A and Part B. Comment on the effect of scaling.",
    ])

    s.subheading("Part C: Elbow Method to Find the Optimal K")
    s.numbered([
        "For K = 1 to 9, fit a K-Means model on the scaled data.",
        "Record the SSE for each K using **km.inertia_**.",
        "Plot **K** (x-axis) vs. **Sum of Squared Error** (y-axis).",
        "Identify the ‘elbow’ point in the graph – the value of K after which the SSE decreases only slowly.",
        "Record the optimal value of K and justify your choice.",
    ])
    s.table([
        ["K", "SSE (inertia)"],
        ["1", ""], ["2", ""], ["3", ""], ["4", ""], ["5", ""],
        ["6", ""], ["7", ""], ["8", ""], ["9", ""],
    ])

    s.subheading("Part D: Exercise – Clustering the Iris Dataset")
    s.numbered([
        "Load the Iris flower dataset from the Scikit-learn library (**sklearn.datasets.load_iris**).",
        "Use only the **petal length** and **petal width** features. Drop the other two features for simplicity.",
        "Form clusters of flowers using K-Means.",
        "Find out whether preprocessing such as scaling helps in this case.",
        "Draw the elbow plot and find the optimal value of K.",
        "Compare the clusters obtained with the actual species labels. Comment on the result.",
    ])

    s.heading("Observations")
    s.table([
        ["Case", "Number of Clusters (K)", "Cluster Centroids", "Remarks"],
        ["Raw data", "3", "", ""],
        ["Scaled data", "3", "", ""],
        ["Iris (petal features)", "", "", ""],
    ])
    s.blank_line("Optimal K for income dataset (from Elbow plot)")
    s.blank_line("Optimal K for Iris dataset (from Elbow plot)")
    return s.save("K Means Clustering Lab 3.docx")


def lr_svm_sheet():
    s = LabSheet(4, "Fault Detection using Logistic Regression and Support Vector Machine")
    s.heading("Objectives")
    s.numbered([
        "To understand binary classification using **Logistic Regression** and **Support Vector Machine (SVM)**.",
        "To implement both classifiers using the Scikit-learn library.",
        "To detect **faults in a 400 V distribution feeder**, simulated in **OpenDSS**, from the **RMS voltage** "
        "and **RMS current** measured by a relay.",
        "To study the effect of the SVM **kernel**, the regularization parameter **C** and the kernel parameter **gamma**.",
        "To compare the models using **Accuracy, Precision, Recall, F1-Score** and **Confusion Matrix**.",
    ])

    s.heading("Introduction")
    s.subheading("Logistic Regression")
    s.para("Logistic Regression is a supervised learning algorithm used for **classification**. Although it is called "
           "‘regression’, it predicts the **probability** that a sample belongs to a class. The weighted sum of the "
           "inputs is passed through the **sigmoid function**, which converts any value into a number between 0 and 1:")
    s.equation("z = θ₀ + θ₁x₁ + θ₂x₂,        h(x) = 1 / (1 + e^(−z))")
    s.para("If h(x) ≥ 0.5 the sample is classified as **Fault (1)**, otherwise as **Normal (0)**. The model is trained "
           "by minimizing the **Log-Loss (Binary Cross-Entropy)** cost function:")
    s.equation("J(θ) = −(1/m) Σ [ y log h(x) + (1 − y) log(1 − h(x)) ]")
    s.para("The decision boundary of Logistic Regression (θ₀ + θ₁x₁ + θ₂x₂ = 0) is a **straight line**.")

    s.subheading("Support Vector Machine")
    s.para("SVM finds the boundary (**hyperplane**) that separates the two classes with the **maximum margin**. The "
           "data points closest to the boundary are called **support vectors**; only these points decide the position "
           "of the boundary.")
    s.equation("w · x + b = 0        Margin = 2 / ‖w‖")
    s.bullets([
        "**C (Regularization parameter)** – Small C gives a wide margin and allows some misclassification; large C tries "
        "to classify every training point correctly (risk of overfitting).",
        "**Kernel** – When the classes cannot be separated by a straight line, a kernel maps the data to a higher "
        "dimension where a linear boundary exists. Common kernels: **linear**, **polynomial** and **RBF (Gaussian)**.",
        "**gamma (RBF kernel)** – Controls how far the influence of a single training point reaches. Large gamma gives "
        "a very wiggly boundary.",
    ])
    s.equation("RBF kernel:  K(x, x′) = exp(−γ ‖x − x′‖²)")

    s.heading("Dataset Description")
    s.para("The dataset **line_fault_data.csv** is generated by simulating a distribution feeder in **OpenDSS** "
           "(the fault-injection procedure is demonstrated in class).")
    s.para("**Test system:** 11 kV grid → 250 kVA, 11/0.4 kV Dyn11 transformer → 400 V feeder with 6 line sections "
           "(B1 – B6) and a load at every node. A protection relay at the head of the feeder measures the "
           "**phase-A voltage (230 V phase-to-neutral)** and the **phase-A current**.")
    s.picture(SLD_PNG, "Figure 1: Single line diagram of the 400 V distribution feeder simulated in OpenDSS")
    s.para("Each of the **600** rows is one OpenDSS snapshot simulation with random loading, power factor, grid "
           "voltage and fault location. A measurement error of 0.5 % (PT) and 1 % (CT) is added to every reading.")
    s.table([
        ["Variable", "Description"],
        ["Voltage_V", "RMS phase-A voltage at the relay (V)"],
        ["Current_A", "RMS phase-A current at the relay (A)"],
        ["Condition", "Operating condition that was simulated"],
        ["Fault", "Class label: 0 = Normal, 1 = Fault"],
    ])
    s.para("The following operating conditions are present in the data:")
    s.table([
        ["Condition", "How it is simulated in OpenDSS", "Relay current", "Label"],
        ["Normal load", "Load multiplier 0.1 – 1.0", "30 – 380 A", "0 (Normal)"],
        ["Overload", "Load multiplier 1.1 – 1.6", "360 – 540 A", "0 (Normal)"],
        ["Short-circuit fault", "A-G, A-B, A-B-G or 3-phase fault at a random bus, Rf = 0.005 – 0.4 Ω",
         "0.5 – 5 kA, voltage sag", "1 (Fault)"],
        ["Open-conductor fault", "Phase A of line section L1 or L2 opened", "0 – 70 A", "1 (Fault)"],
    ])
    s.para("Note: the fault current is up to 100 times the normal current, so plot the current axis on a "
           "**log scale** (plt.yscale('log')).")
    s.para("In this experiment:")
    s.para("**Independent Variables (X):** Voltage_V, Current_A")
    s.para("**Dependent Variable (Y):** Fault")

    s.subheading("Procedure")
    s.numbered([
        "Study the single line diagram (Figure 1) and the operating conditions in the dataset.",
        "Import the required Python libraries.",
        "Load the dataset using Pandas and display it.",
        "Draw a scatter plot of Voltage vs. Current (log scale) with each operating condition in a different colour.",
        "Divide the dataset into training (80%) and testing (20%) sets using **stratify = y**.",
        "Scale the features using **StandardScaler**.",
        "Train a Logistic Regression model and an SVM model.",
        "Predict the classes of the test data.",
        "Calculate Accuracy, Precision, Recall and F1-Score and generate the confusion matrix.",
        "Plot the decision boundary of each model.",
        "Compare the models.",
    ])

    s.subheading("Part A: Logistic Regression")
    s.numbered([
        "Create a **LogisticRegression()** model and train it on the scaled training data.",
        "Record the weights (**coef_**) and the intercept (**intercept_**).",
        "Predict the test data and display the **classification report** and **confusion matrix**.",
        "Display the probability of fault, **predict_proba()**, for the first five test samples.",
        "Plot the decision boundary along with the data points.",
        "Which type of fault does Logistic Regression fail to detect? Explain why.",
    ])

    s.subheading("Part B: SVM with Linear Kernel")
    s.numbered([
        "Create an SVM model using **SVC(kernel='linear', C=1)** and train it.",
        "Record the number of support vectors in each class (**n_support_**).",
        "Evaluate the model and plot the decision boundary. Mark the support vectors on the plot.",
        "Compare the boundary with that of Logistic Regression.",
    ])

    s.subheading("Part C: SVM with Non-linear Kernels")
    s.numbered([
        "Train SVM models using the **RBF** kernel (**SVC(kernel='rbf')**) and the **polynomial** kernel (**degree = 3**).",
        "Evaluate both models and plot their decision boundaries.",
        ("For the RBF kernel, vary C and gamma and record the training and test accuracy:", [
            "C = 0.1, 1, 10, 100",
            "gamma = 0.1, 1, 10",
        ]),
        "Plot the decision boundary for (C = 1, gamma = 0.1) and (C = 100, gamma = 10). Comment on overfitting.",
        "Use **GridSearchCV** with 5-fold cross-validation to find the best values of C and gamma.",
    ])
    s.table([
        ["C", "gamma", "Training Accuracy", "Test Accuracy", "No. of Support Vectors"],
        ["0.1", "0.1", "", "", ""], ["1", "1", "", "", ""], ["10", "1", "", "", ""],
        ["100", "10", "", "", ""],
    ])

    s.heading("Comparison of Models")
    s.table([
        ["Model", "Accuracy", "Precision", "Recall", "F1-Score"],
        ["Logistic Regression", "", "", "", ""],
        ["SVM – Linear", "", "", "", ""],
        ["SVM – Polynomial", "", "", "", ""],
        ["SVM – RBF", "", "", "", ""],
        ["SVM – RBF (tuned)", "", "", "", ""],
    ])
    s.para("Which model is the most suitable for feeder fault detection? In a protection application, is "
           "**Precision** or **Recall** more important? Justify your answer.")

    s.heading("Prediction of New Measurements")
    s.para("Use the trained Logistic Regression model and the best SVM model to classify the following measurements:")
    s.table([
        ["Voltage (V)", "Current (A)", "Logistic Regression", "SVM (best)"],
        ["229", "150", "", ""],
        ["222", "470", "", ""],
        ["205", "1800", "", ""],
        ["233", "0.5", "", ""],
    ])
    s.blank_line("Best SVM parameters (C, gamma)")
    return s.save("Logistic Regression and SVM Lab 4.docx")


def nn_sheet():
    s = LabSheet(5, "Handwritten Digit Recognition using Neural Network")
    s.heading("Objectives")
    s.numbered([
        "To understand the structure and working of an **Artificial Neural Network (ANN)**.",
        "To import the **MNIST handwritten digit dataset** into Python using **TensorFlow/Keras**.",
        "To build and train a neural network using **keras.Sequential**.",
        "To classify handwritten digits (0 – 9) and evaluate the model using **Accuracy**, **Loss** and **Confusion Matrix**.",
        "To study the effect of the number of hidden neurons and hidden layers on performance.",
    ])

    s.heading("Introduction")
    s.para("An **Artificial Neural Network** is a supervised learning model inspired by the human brain. It consists "
           "of a large number of simple processing units called **neurons**, arranged in layers:")
    s.bullets([
        "**Input Layer** – Receives the input features (here, the 784 pixel values of an image).",
        "**Hidden Layer(s)** – Learn intermediate features from the input.",
        "**Output Layer** – Produces the final prediction (here, 10 neurons for digits 0 – 9).",
    ])
    s.para("Each neuron computes a weighted sum of its inputs, adds a bias and passes the result through an "
           "**activation function**:")
    s.equation("z = w₁x₁ + w₂x₂ + … + wₙxₙ + b,        a = f(z)")
    s.para("where:")
    s.bullets([
        "**x** = Inputs to the neuron",
        "**w** = Weights",
        "**b** = Bias",
        "**f** = Activation function",
    ])
    s.para("The activation functions used in this experiment are:")
    s.bullets([
        "**ReLU (hidden layer):**  f(z) = max(0, z)",
        "**Softmax (output layer):**  converts the 10 outputs into probabilities that add up to 1.",
    ])
    s.equation("softmax(zᵢ) = exp(zᵢ) / Σⱼ exp(zⱼ)")
    s.para("The network is trained by minimizing the **Categorical Cross-Entropy Loss**. The gradients of the loss "
           "with respect to the weights are computed using **Backpropagation**, and the weights are updated using an "
           "optimizer such as **Adam** (an improved form of Gradient Descent).")
    s.equation("Loss = − Σᵢ yᵢ log(ŷᵢ)")

    s.heading("Dataset Description")
    s.para("The **MNIST** (Modified National Institute of Standards and Technology) dataset contains **70,000** "
           "grayscale images of handwritten digits. It is available directly in Keras through "
           "**tf.keras.datasets.mnist**.")
    s.table([
        ["Property", "Description"],
        ["Training images", "60,000"],
        ["Test images", "10,000"],
        ["Image size", "28 × 28 pixels (grayscale)"],
        ["Pixel values", "0 (black) to 255 (white)"],
        ["Classes (Y)", "10 digits: 0, 1, 2, … , 9"],
    ])
    s.para("In this experiment:")
    s.para("**Independent Variables (X):** 28 × 28 = 784 pixel values of each image")
    s.para("**Dependent Variable (Y):** Digit label (0 – 9)")

    s.subheading("Procedure")
    s.numbered([
        "Import the required Python libraries (TensorFlow/Keras, NumPy, Matplotlib).",
        "Load the MNIST dataset and split it into training and test sets.",
        "Visualize a few sample images along with their labels.",
        "Normalize the pixel values to the range 0 – 1.",
        "Build the neural network model using keras.Sequential.",
        "Compile the model by selecting the optimizer, loss function and metric.",
        "Train the model using the training data.",
        "Plot the training and validation accuracy and loss curves.",
        "Evaluate the model on the test data.",
        "Generate the confusion matrix.",
        "Predict the digit for a new image.",
    ])

    s.subheading("Part A: Loading and Visualizing the Data")
    s.numbered([
        "Load the dataset using **(X_train, y_train), (X_test, y_test) = tf.keras.datasets.mnist.load_data()**.",
        "Print the shapes of X_train, y_train, X_test and y_test.",
        "Display the first 9 training images in a 3 × 3 grid with their labels as titles.",
        "Normalize the images by dividing the pixel values by 255.",
    ])

    s.subheading("Part B: Building and Training the Neural Network")
    s.numbered([
        ("Build the following model using **keras.Sequential**:", [
            "Flatten layer – input shape (28, 28) → 784 inputs",
            "Dense layer – 128 neurons, activation = ‘relu’",
            "Dense layer – 10 neurons, activation = ‘softmax’",
        ]),
        "Display the model summary using **model.summary()** and verify the number of trainable parameters.",
        ("Compile the model with:", [
            "optimizer = ‘adam’",
            "loss = ‘sparse_categorical_crossentropy’",
            "metrics = [‘accuracy’]",
        ]),
        "Train the model for **10 epochs** with **validation_split = 0.1**.",
        "Plot **Accuracy vs. Epochs** and **Loss vs. Epochs** for both training and validation data.",
        "Comment on whether the model is overfitting.",
    ])
    s.code("model = keras.Sequential([\n"
           "    keras.layers.Flatten(input_shape=(28, 28)),\n"
           "    keras.layers.Dense(128, activation='relu'),\n"
           "    keras.layers.Dense(10, activation='softmax')\n"
           "])")

    s.subheading("Part C: Evaluation of the Model")
    s.numbered([
        "Evaluate the model on the test set using **model.evaluate()** and record the test accuracy and test loss.",
        "Predict the classes of all test images (use **np.argmax** on the predicted probabilities).",
        "Generate the **10 × 10 confusion matrix** and display it as a heatmap.",
        "Identify the pair of digits that the model confuses the most.",
        "Display any 5 test images that were misclassified, with their actual and predicted labels.",
    ])

    s.subheading("Part D: Effect of Hidden Neurons and Hidden Layers")
    s.para("Repeat Part B and Part C for the following network architectures and record the results:")
    s.table([
        ["Architecture (Hidden Layers)", "Trainable Parameters", "Training Accuracy", "Test Accuracy"],
        ["32", "", "", ""],
        ["64", "", "", ""],
        ["128", "", "", ""],
        ["256", "", "", ""],
        ["128 → 64", "", "", ""],
    ])
    s.para("Comment on the effect of increasing the number of neurons and layers on accuracy and training time.")

    s.heading("Prediction of a New Sample")
    s.numbered([
        "Select the image **X_test[0]** and display it using Matplotlib.",
        "Use the trained model to predict the digit.",
        "Print the probability of each class and the predicted digit.",
        "(Optional) Draw a digit in MS Paint, resize it to 28 × 28, convert it to grayscale and predict it using the model.",
    ])
    s.blank_line("Actual Digit")
    s.blank_line("Predicted Digit")
    s.blank_line("Test Accuracy")
    return s.save("Neural Network Lab 5.docx")


def lab6_sheet():
    s = LabSheet(6, "Machine Learning for Electrical Engineering – Case Studies")
    s.heading("Objectives")
    s.numbered([
        "To apply the machine learning models studied in this course to **practical electrical engineering problems**.",
        "To select a suitable model for a given problem: **regression, classification or clustering**.",
        "To prepare engineering data, train the model, evaluate it with the correct metrics and interpret the results.",
        "To compare the strengths and limitations of each model.",
    ])

    s.heading("Introduction")
    s.para("Utilities and industries collect large amounts of data from smart meters, relays, power quality analyzers, "
           "condition-monitoring sensors and SCADA systems. Machine learning converts this data into decisions: "
           "predicting generation and demand, diagnosing equipment faults, grouping consumers and classifying "
           "disturbances. In this experiment you will solve **six case studies**, one for each model used in the course.")
    s.table([
        ["Case", "Application", "Dataset file", "ML model"],
        ["A", "Solar PV power prediction", "solar_pv_power.csv", "Linear Regression"],
        ["B", "Transformer fault diagnosis (DGA)", "transformer_dga.csv", "Decision Tree"],
        ["C", "Consumer load profile grouping", "consumer_load_profiles.csv", "K-Means"],
        ["D", "Induction motor failure prediction", "motor_failure.csv", "Logistic Regression"],
        ["E", "Power quality disturbance classification", "power_quality_events.csv", "SVM"],
        ["F", "Day-ahead hourly load forecasting", "substation_hourly_load.csv", "Neural Network"],
    ])
    s.para("**General procedure for every case:** load and explore the data → visualize → preprocess (split, scale) → "
           "train the model → evaluate → predict a new sample → interpret the result in engineering terms.")

    # ---------------- A ----------------
    s.heading("Case Study A: Solar PV Power Prediction – Linear Regression")
    s.para("**Background:** The output of a PV plant depends mainly on the solar irradiance, and it falls as the module "
           "temperature rises (about 0.4 % per °C above 25 °C). Grid operators need accurate PV forecasts to schedule "
           "other generators. The dataset contains 500 measurements from a **5 kW rooftop PV system**.")
    s.table([
        ["Variable", "Description"],
        ["Irradiance_Wm2", "Solar irradiance on the panel (W/m²)"],
        ["Ambient_Temp_C", "Ambient temperature (°C)"],
        ["Module_Temp_C", "PV module temperature (°C)"],
        ["AC_Power_kW", "AC output power of the inverter (kW) – target"],
    ])
    s.subheading("Tasks")
    s.numbered([
        "Plot AC power against irradiance and against module temperature. Display the correlation matrix.",
        "Split the data 80 : 20 and train a Linear Regression model using **irradiance only**.",
        "Train a second model using **all three features**.",
        "Compare both models using **R², MAE and RMSE**. Plot actual vs. predicted power.",
        "Record the coefficients. Does the sign of the module temperature coefficient agree with PV physics?",
        "Predict the power for irradiance = 800 W/m², ambient temperature = 32 °C, module temperature = 57 °C.",
    ])
    s.table([
        ["Model", "R²", "MAE (kW)", "RMSE (kW)"],
        ["Irradiance only", "", "", ""],
        ["All features", "", "", ""],
    ])
    s.blank_line("Predicted power (kW)")

    # ---------------- B ----------------
    s.heading("Case Study B: Transformer Fault Diagnosis using DGA – Decision Tree")
    s.para("**Background:** Faults inside an oil-filled transformer break down the oil and produce characteristic "
           "gases. **Dissolved Gas Analysis (DGA)** measures these gases to diagnose the fault (IEC 60599): partial "
           "discharge produces mainly hydrogen, overheating produces methane and ethylene, and arcing produces acetylene. "
           "The dataset contains DGA results of **400 transformer oil samples**.")
    s.table([
        ["Variable", "Description"],
        ["H2_ppm, CH4_ppm, C2H6_ppm, C2H4_ppm, C2H2_ppm", "Hydrogen, methane, ethane, ethylene and acetylene (ppm)"],
        ["Fault_Type", "Normal / Partial Discharge / Thermal Fault / Arcing – target"],
    ])
    s.subheading("Tasks")
    s.numbered([
        "Display the number of samples and the median gas levels for each fault type.",
        "Split the data 75 : 25 (stratified) and train a Decision Tree with **criterion = 'entropy'** and **max_depth = 4**.",
        "Calculate the accuracy, classification report and confusion matrix.",
        "Visualize the tree. Which gas is used at the root node? Compare the rules with the IEC 60599 key gases.",
        "Display the feature importances. Repeat with max_depth = 3 and with no depth limit, and comment on overfitting.",
        "Diagnose a sample with H2 = 450, CH4 = 180, C2H6 = 40, C2H4 = 220 and C2H2 = 150 ppm.",
    ])
    s.table([
        ["max_depth", "Training Accuracy", "Test Accuracy"],
        ["3", "", ""], ["4", "", ""], ["None", "", ""],
    ])
    s.blank_line("Diagnosed fault")

    # ---------------- C ----------------
    s.heading("Case Study C: Consumer Load Profile Grouping – K-Means Clustering")
    s.para("**Background:** Distribution utilities group consumers with similar consumption behaviour to design "
           "tariffs, plan demand response and forecast demand. The dataset gives the smart-meter summary of "
           "**300 consumers**. The column **Actual_Category** is given only for checking – do not use it for clustering.")
    s.table([
        ["Variable", "Description"],
        ["Daily_Energy_kWh", "Average daily energy consumption (kWh)"],
        ["Peak_Demand_kW", "Maximum demand (kW)"],
        ["Load_Factor", "Average load / peak load"],
        ["Peak_Hour", "Hour of the day at which the peak occurs (0 – 23)"],
        ["Actual_Category", "True consumer type (for verification only)"],
    ])
    s.subheading("Tasks")
    s.numbered([
        "Describe the features. Why must energy and demand be **log-transformed** and all features **scaled**?",
        "Apply log10 to energy and demand, then scale all four features using StandardScaler.",
        "Draw the elbow plot for K = 1 to 9 and select the optimal K.",
        "Apply K-Means with the selected K. Display the mean of each feature for every cluster.",
        "Plot Peak_Hour vs. Daily_Energy (log scale) coloured by cluster.",
        "Name each cluster (e.g. residential, commercial …) from its features, then verify using pd.crosstab with Actual_Category.",
        "Suggest a suitable tariff or demand-response measure for each cluster.",
    ])
    s.table([
        ["Cluster", "Mean Energy (kWh)", "Mean Load Factor", "Mean Peak Hour", "Consumer type (your name)"],
        ["0", "", "", "", ""], ["1", "", "", "", ""], ["2", "", "", "", ""], ["3", "", "", "", ""],
    ])

    # ---------------- D ----------------
    s.heading("Case Study D: Induction Motor Failure Prediction – Logistic Regression")
    s.para("**Background:** Predictive maintenance avoids unplanned shutdowns by estimating the probability that a motor "
           "will fail soon. High vibration (ISO 10816 limit ≈ 7.1 mm/s), high winding temperature, overloading and long "
           "running hours increase the risk. The dataset contains condition-monitoring records of **500 induction motors**.")
    s.table([
        ["Variable", "Description"],
        ["Vibration_mm_s", "Vibration velocity, RMS (mm/s)"],
        ["Winding_Temp_C", "Stator winding temperature (°C)"],
        ["Load_pct", "Load as % of rated load"],
        ["Running_Hours", "Running hours since last overhaul"],
        ["Failure_30d", "1 = motor failed within the next 30 days, 0 = healthy – target"],
    ])
    s.subheading("Tasks")
    s.numbered([
        "Compare the average feature values of failed and healthy motors.",
        "Split the data 80 : 20 (stratified), scale the features and train a Logistic Regression model.",
        "Display the classification report, confusion matrix, **ROC curve** and **AUC**.",
        "Interpret the coefficients: which factor increases the failure risk the most?",
        "For maintenance, is it worse to miss a failing motor or to inspect a healthy one? Which metric should be maximized?",
        "Find the probability of failure for a motor with vibration = 7.5 mm/s, temperature = 110 °C, load = 95 % and 40,000 running hours.",
    ])
    s.table([
        ["Accuracy", "Precision (Fail)", "Recall (Fail)", "ROC AUC"],
        ["", "", "", ""],
    ])
    s.blank_line("Probability of failure")

    # ---------------- E ----------------
    s.heading("Case Study E: Power Quality Disturbance Classification – SVM")
    s.para("**Background:** Power quality analyzers record voltage disturbances that can trip sensitive equipment. "
           "Each event (10 cycles of the 50 Hz voltage waveform) is summarized by features extracted from the waveform. "
           "The dataset contains **500 events**: Normal, Sag, Swell, Harmonics and Interruption (100 each). "
           "**power_quality_example_waveforms.csv** contains one example waveform of each type.")
    s.table([
        ["Variable", "Description"],
        ["RMS_Min_pu, RMS_Max_pu", "Lowest and highest one-cycle RMS voltage (per unit)"],
        ["THD_pct", "Total harmonic distortion of the voltage (%)"],
        ["Crest_Factor", "Peak value / RMS value of the waveform"],
        ["Event_Duration_cycles", "Number of cycles with RMS outside 0.9 – 1.1 pu"],
        ["Event", "Type of disturbance – target"],
    ])
    s.subheading("Tasks")
    s.numbered([
        "Plot the five example waveforms one below the other and describe each disturbance.",
        "Display the mean feature values for each event type.",
        "Split the data 75 : 25 (stratified) and scale the features.",
        "Train an SVM with the **RBF kernel**. Use **GridSearchCV** (C = 0.1, 1, 10, 100; gamma = 'scale', 0.01, 0.1, 1) to tune it.",
        "Display the accuracy, classification report and confusion matrix. Which events are confused with each other?",
        "Compare with a **linear-kernel** SVM.",
        "Classify an event with RMS_Min = 0.45 pu, RMS_Max = 1.0 pu, THD = 1.5 %, crest factor = 1.8 and duration = 5 cycles.",
    ])
    s.table([
        ["Kernel", "Best C, gamma", "Test Accuracy"],
        ["RBF (tuned)", "", ""], ["Linear", "–", ""],
    ])
    s.blank_line("Predicted event")

    # ---------------- F ----------------
    s.heading("Case Study F: Day-Ahead Hourly Load Forecasting – Neural Network")
    s.para("**Background:** A distribution utility must forecast the load of each hour of the next day to purchase power "
           "and schedule generation. The load depends on the time of day, the day of the week, holidays and the "
           "temperature (air-conditioning load). The dataset contains **one year of hourly load** (8,760 values) of a "
           "**110/11 kV substation**.")
    s.table([
        ["Variable", "Description"],
        ["Datetime", "Date and hour"],
        ["Hour, Day_of_Week, Month", "Calendar information (Day_of_Week: 0 = Monday)"],
        ["Is_Holiday", "1 = public holiday"],
        ["Temperature_C", "Temperature (°C)"],
        ["Load_MW", "Substation load (MW) – target"],
    ])
    s.subheading("Tasks")
    s.numbered([
        "Plot the load for two weeks and plot load vs. temperature. Describe the daily and weekly pattern.",
        ("Create two new features using **shift()**:", [
            "Load_lag24 – load at the same hour on the previous day",
            "Load_lag168 – load at the same hour in the previous week",
        ]),
        "Use January – October for training and November – December for testing (do **not** shuffle time-series data).",
        "Inputs: Hour, Day_of_Week, Is_Holiday, Temperature_C, Load_lag24, Load_lag168. Scale the inputs.",
        "Train a Linear Regression model as the baseline.",
        "Train a neural network (Dense 64 ReLU → Dense 32 ReLU → Dense 1) with loss = 'mse' for 60 epochs.",
        "Compare the models using **MAE, RMSE and MAPE**. Plot actual vs. forecast load for the first week of November.",
    ])
    s.table([
        ["Model", "MAE (MW)", "RMSE (MW)", "MAPE (%)"],
        ["Linear Regression", "", "", ""],
        ["Neural Network", "", "", ""],
    ])

    s.heading("Comparison and Conclusion")
    s.table([
        ["Case", "Problem type", "Model", "Metric used", "Result"],
        ["A", "", "Linear Regression", "", ""],
        ["B", "", "Decision Tree", "", ""],
        ["C", "", "K-Means", "", ""],
        ["D", "", "Logistic Regression", "", ""],
        ["E", "", "SVM", "", ""],
        ["F", "", "Neural Network", "", ""],
    ])
    s.numbered([
        "Which cases are regression, which are classification and which is clustering?",
        "Which model is the easiest to explain to a maintenance engineer? Why?",
        "Suggest one more electrical engineering problem that could be solved with each model.",
    ])
    return s.save("ML Case Studies Lab 6.docx")


if __name__ == "__main__":
    print(kmeans_sheet())
    print(lr_svm_sheet())
    print(nn_sheet())
    print(lab6_sheet())
