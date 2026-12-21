"""Write the Lab 5 (Neural Network, MNIST) solution notebook."""
import sys

import nbformat as nbf

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s))
code = lambda s: cells.append(nbf.v4.new_code_cell(s))

md("<h1 align='center' style='color:purple'>Experiment 5: Handwritten Digit Recognition using Neural Network</h1>\n\n"
   "Dataset: MNIST – 70,000 grayscale 28 × 28 images of handwritten digits (0 – 9), loaded with "
   "`tf.keras.datasets.mnist`.")

code("""import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow import keras
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay, classification_report

tf.random.set_seed(42)
np.random.seed(42)""")

md("<h3 style='color:purple'>Part A: Loading and Visualizing the Data</h3>")
code("""(X_train, y_train), (X_test, y_test) = keras.datasets.mnist.load_data()
print('X_train:', X_train.shape, ' y_train:', y_train.shape)
print('X_test :', X_test.shape, ' y_test :', y_test.shape)
print('Pixel range:', X_train.min(), 'to', X_train.max())""")
code("""plt.figure(figsize=(6, 6))
for i in range(9):
    plt.subplot(3, 3, i + 1)
    plt.imshow(X_train[i], cmap='gray')
    plt.title(f'Label: {y_train[i]}')
    plt.axis('off')
plt.tight_layout()
plt.show()""")
code("""# number of images of each digit in the training set
pd.Series(y_train).value_counts().sort_index()""")
md("Normalize the pixel values from 0 – 255 to 0 – 1:")
code("""X_train = X_train / 255.0
X_test = X_test / 255.0""")

md("<h3 style='color:purple'>Part B: Building and Training the Neural Network</h3>")
code("""model = keras.Sequential([
    keras.Input(shape=(28, 28)),
    keras.layers.Flatten(),                       # 28 x 28 -> 784 inputs
    keras.layers.Dense(128, activation='relu'),   # hidden layer
    keras.layers.Dense(10, activation='softmax')  # output layer: one neuron per digit
])
model.summary()""")
md("**Trainable parameters:** hidden layer = 784 × 128 + 128 = 100,480; "
   "output layer = 128 × 10 + 10 = 1,290; **total = 101,770**.")
code("""model.compile(optimizer='adam',
              loss='sparse_categorical_crossentropy',
              metrics=['accuracy'])

history = model.fit(X_train, y_train, epochs=10, validation_split=0.1, verbose=2)""")
code("""fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].plot(history.history['accuracy'], label='Training')
ax[0].plot(history.history['val_accuracy'], label='Validation')
ax[0].set_xlabel('Epoch'); ax[0].set_ylabel('Accuracy'); ax[0].set_title('Accuracy vs. Epochs'); ax[0].legend()
ax[1].plot(history.history['loss'], label='Training')
ax[1].plot(history.history['val_loss'], label='Validation')
ax[1].set_xlabel('Epoch'); ax[1].set_ylabel('Loss'); ax[1].set_title('Loss vs. Epochs'); ax[1].legend()
plt.tight_layout()
plt.show()""")
md("If the validation loss starts rising while the training loss keeps falling, the model is beginning to "
   "**overfit**. Remedies: fewer epochs (early stopping), dropout or a smaller network.")

md("<h3 style='color:purple'>Part C: Evaluation of the Model</h3>")
code("""test_loss, test_acc = model.evaluate(X_test, y_test, verbose=0)
print(f'Test accuracy: {test_acc:.4f}')
print(f'Test loss    : {test_loss:.4f}')""")
code("""y_prob = model.predict(X_test, verbose=0)
y_pred = np.argmax(y_prob, axis=1)
print(classification_report(y_test, y_pred, digits=3))""")
code("""cm = confusion_matrix(y_test, y_pred)
fig, ax = plt.subplots(figsize=(8, 7))
ConfusionMatrixDisplay(cm, display_labels=range(10)).plot(ax=ax, cmap='Blues', colorbar=False)
plt.title('Confusion Matrix – MNIST test set')
plt.show()""")
code("""# most confused pair of digits (largest off-diagonal entry)
off = cm.copy()
np.fill_diagonal(off, 0)
actual, predicted = np.unravel_index(off.argmax(), off.shape)
print(f'Most confused: actual {actual} predicted as {predicted} ({off.max()} times)')""")
code("""wrong = np.where(y_pred != y_test)[0][:5]
plt.figure(figsize=(10, 2.5))
for k, idx in enumerate(wrong):
    plt.subplot(1, 5, k + 1)
    plt.imshow(X_test[idx], cmap='gray')
    plt.title(f'Actual {y_test[idx]}\\nPred {y_pred[idx]}')
    plt.axis('off')
plt.tight_layout()
plt.show()""")

md("<h3 style='color:purple'>Part D: Effect of Hidden Neurons and Hidden Layers</h3>")
code("""def build(hidden):
    layers = [keras.Input(shape=(28, 28)), keras.layers.Flatten()]
    layers += [keras.layers.Dense(n, activation='relu') for n in hidden]
    layers += [keras.layers.Dense(10, activation='softmax')]
    m = keras.Sequential(layers)
    m.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])
    return m


rows = []
for hidden in [[32], [64], [128], [256], [128, 64]]:
    m = build(hidden)
    h = m.fit(X_train, y_train, epochs=10, validation_split=0.1, verbose=0)
    rows.append({'Hidden layers': ' -> '.join(map(str, hidden)),
                 'Trainable parameters': m.count_params(),
                 'Training accuracy': round(h.history['accuracy'][-1], 4),
                 'Test accuracy': round(m.evaluate(X_test, y_test, verbose=0)[1], 4)})
pd.DataFrame(rows)""")
md("More neurons and layers increase the number of parameters and the training time. Accuracy improves up "
   "to a point, after which the gain is small and the risk of overfitting grows.")

md("<h3 style='color:purple'>Prediction of a New Sample</h3>")
code("""sample = X_test[0]
plt.imshow(sample, cmap='gray')
plt.title(f'Actual digit: {y_test[0]}')
plt.axis('off')
plt.show()

probs = model.predict(sample.reshape(1, 28, 28), verbose=0)[0]
print('Class probabilities:')
for digit, p in enumerate(probs):
    print(f'  {digit}: {p:.4f}')
print('Predicted digit:', np.argmax(probs))""")

md("<h4 style='color:purple'>(Optional) Predict your own handwritten digit</h4>\n"
   "Draw a digit in MS Paint (white digit on black background), save it as `my_digit.png` in this folder and run the cell below.")
code("""import os
from PIL import Image

if os.path.exists('my_digit.png'):
    img = Image.open('my_digit.png').convert('L').resize((28, 28))
    x = np.array(img) / 255.0
    plt.imshow(x, cmap='gray'); plt.axis('off'); plt.show()
    print('Predicted digit:', np.argmax(model.predict(x.reshape(1, 28, 28), verbose=0)))
else:
    print('my_digit.png not found – skipping.')""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, sys.argv[1])
print("wrote", sys.argv[1])
