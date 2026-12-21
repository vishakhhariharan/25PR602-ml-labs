# 25PR602 Machine Learning Labs and M.Tech ML Lectures

Teaching material for the 25PR602 machine learning labs in power systems and the M.Tech machine learning lectures, by Vishakh K H (Department of Electrical and Electronics Engineering, Amrita Vishwa Vidyapeetham, Amritapuri).

## Contents

- **Lab sheets (top level):** K-Means clustering (Lab 3), logistic regression and SVM (Lab 4), neural networks (Lab 5), and the open-gym notebook, with their lab documents and small datasets.
- **Instructor Code/**
  - `Lab 4 Fault Detection (LogReg, SVM, OpenDSS)/`: fault-detection notebooks and OpenDSS feeder model.
  - `Lab 5 Neural Network (MNIST)/`: MNIST neural network solution notebook.
  - `Lab 6 Case Studies/`: case studies A to F (solar PV, transformer DGA, load profiles, motor failure, power quality, load forecasting), data generator, and solution notebook.
  - `Lecture - Logistic Regression/`, `Lecture - PCA, Ensembles, Naive Bayes, RL/`: lecture demo scripts.
  - `OpenDSS Guide/`: short OpenDSS beginner guide with example feeder and scripts.
  - `Lab sheet tools/`: scripts that build the lab sheets and lecture decks.
- **Lab 6/:** Lab 6 case-study document and datasets.
- **M.Tech lectures/:** machine learning lecture slides and notes (gradient descent, neural networks, SGD).

The solar PV forecasting material is in its own repository, `solar-pv-forecast`.

## Notes

- Notebook outputs have been cleared. Re-run the notebooks to reproduce results.
- Datasets are small synthetic or course-provided files. Grades and student records are not included.
- Some scripts in `Lab sheet tools/` regenerate figures and slides; they expect the sibling folders to be in place.

## Requirements

Python 3 with `numpy`, `pandas`, `matplotlib`, `scikit-learn`, `scipy`, `jupyter`. OpenDSS notebooks also need `OpenDSSDirect.py`.
