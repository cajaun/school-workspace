# COMP3220 Assignment 5

This project classifies handwritten `0` and `1` images from MNIST. It compares a TensorFlow dense neural network with logistic regression implemented from first principles using NumPy. The notebook also includes a convolutional neural network extension.

## Run

Install the project dependencies from this folder:

```bash
python3 -m pip install -r requirements.txt
```

Start Jupyter from the assignment folder so the notebook can import the local modules:

```bash
python3 -m jupyter notebook
```

Open `digit_classifier_assignment.ipynb` and run the cells from top to bottom. TensorFlow downloads the MNIST dataset the first time it runs.

## Project files

| File | Responsibility |
| --- | --- |
| `digit_classifier_assignment.ipynb` | Assignment workflow, plots, training, evaluation, and model comparison |
| `digit_data.py` | Binary filtering, pixel scaling, and image reshaping |
| `digit_models.py` | Dense and CNN builders plus NumPy logistic-regression mathematics |
| `test_digit_models.py` | Tests for preprocessing and manual gradient updates |
| `requirements.txt` | Python dependencies |

## Model workflow

The data pipeline keeps only labels `0` and `1`, scales pixel values from `0` through `255` into `0` through `1`, and flattens each `28x28` image into 784 features. The dense model uses ReLU hidden layers and a sigmoid output because the target has two classes.

The manual model uses the sigmoid equation, binary cross-entropy, analytical gradients, and mini-batch gradient descent. The implementation clips probabilities inside the loss calculation and validates array shapes before applying updates.

The CNN receives the image grid instead of flattened rows. Convolutional filters preserve local pixel structure, while pooling reduces the spatial size before the dense layers make the final binary prediction.

## Tests

Run the unit tests from this folder:

```bash
python3 -m unittest -v
```
